"""Source satellite ouverte : données publiques, sans compte ni clé.

Remplace Google Earth Engine quand SATELLITE_PROVIDER=open. Les trois jeux
de données sont libres et lus directement dans des archives publiques
(fichiers « Cloud Optimized GeoTIFF » : on ne télécharge que les octets du
point demandé) :

- Sentinel-2 niveau 2A (Copernicus, licence ouverte), trouvé par le
  catalogue STAC public Earth Search : NDVI (végétation) et NDWI (eau) ;
- ESA WorldCover 2021 (CC BY 4.0) : occupation du sol ;
- Copernicus DEM GLO-30 (licence ouverte Copernicus) : pente.

Les adresses sont réglables (OPEN_*), pour pointer vers un miroir ou un
autre catalogue STAC. Chaque fonction renvoie None en cas d'échec : le
moteur d'impact garde alors ses valeurs par défaut, comme sans Earth Engine.
"""
import logging
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import requests

from app.config import settings

logger = logging.getLogger(__name__)

# Classes ESA WorldCover, avec les libellés attendus par le moteur d'impact
# (il cherche « agricole », « bâti », « eau » dans le texte).
WORLDCOVER_CLASSES = {
    10: "Forêt / couvert arboré",
    20: "Arbustes",
    30: "Végétation herbacée",
    40: "Terres agricoles / cultivées",
    50: "Urbain / Bâti",
    60: "Végétation rare / Sols nus",
    70: "Neige / Glace",
    80: "Plans d'eau permanents",
    90: "Zones humides herbacées",
    95: "Mangroves",
    100: "Mousses / Lichens",
}

# Classes de la carte de scène Sentinel-2 (SCL) à écarter : ombre de nuage,
# nuages (probabilité moyenne et haute), cirrus.
SCL_CLOUD_CLASSES = {3, 8, 9, 10}

# Réglages GDAL pour lire un fichier distant sans parcourir le dossier entier.
_GDAL_ENV = {
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
    "GDAL_HTTP_TIMEOUT": "20",
    "GDAL_HTTP_MAX_RETRY": "2",
}


def _lat_tag(value: int) -> str:
    return f"{'N' if value >= 0 else 'S'}{abs(value):02d}"


def _lon_tag(value: int) -> str:
    return f"{'E' if value >= 0 else 'W'}{abs(value):03d}"


def worldcover_tile_url(lat: float, lon: float) -> str:
    """Tuile WorldCover (3° x 3°) qui contient le point."""
    lat0 = math.floor(lat / 3) * 3
    lon0 = math.floor(lon / 3) * 3
    return settings.OPEN_WORLDCOVER_URL.format(tile=f"{_lat_tag(lat0)}{_lon_tag(lon0)}")


def dem_tile_url(lat: float, lon: float) -> str:
    """Tuile Copernicus DEM (1° x 1°) qui contient le point."""
    lat_tag = f"{_lat_tag(math.floor(lat))}_00"
    lon_tag = f"{_lon_tag(math.floor(lon))}_00"
    return settings.OPEN_DEM_URL.format(lat=lat_tag, lon=lon_tag)


def _sample(href: str, lon: float, lat: float) -> Optional[float]:
    """Valeur brute du pixel qui contient le point (None si hors image ou vide)."""
    import rasterio
    from rasterio.warp import transform

    with rasterio.Env(**_GDAL_ENV), rasterio.open(href) as ds:
        if ds.crs and ds.crs.to_epsg() != 4326:
            xs, ys = transform("EPSG:4326", ds.crs, [lon], [lat])
            x, y = xs[0], ys[0]
        else:
            x, y = lon, lat
        row, col = ds.index(x, y)
        if not (0 <= row < ds.height and 0 <= col < ds.width):
            return None
        value = next(ds.sample([(x, y)]))[0]
        if ds.nodata is not None and value == ds.nodata:
            return None
        return float(value)


def _reflectance(raw: Optional[float], asset: Dict[str, Any], offset_applied: bool = False) -> Optional[float]:
    """Applique l'échelle et le décalage publiés par le catalogue (raster:bands).

    Earth Search signale par `earthsearch:boa_offset_applied` que le décalage
    est déjà retiré des valeurs : il ne faut alors pas l'appliquer une
    seconde fois (sinon les réflectances deviennent négatives).
    """
    if raw is None:
        return None
    bands = asset.get("raster:bands") or [{}]
    scale = bands[0].get("scale", 1.0)
    offset = 0.0 if offset_applied else bands[0].get("offset", 0.0)
    return raw * scale + offset


def normalized_difference(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or (a + b) <= 0:
        return None
    return round(max(-1.0, min(1.0, (a - b) / (a + b))), 4)


def find_sentinel2_scene(lat: float, lon: float) -> Optional[Dict[str, Any]]:
    """Image Sentinel-2 la moins nuageuse de la période récente, ou None."""
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=settings.OPEN_LOOKBACK_DAYS)
    response = requests.post(
        f"{settings.OPEN_STAC_URL.rstrip('/')}/search",
        json={
            "collections": [settings.OPEN_S2_COLLECTION],
            "intersects": {"type": "Point", "coordinates": [lon, lat]},
            "datetime": f"{start:%Y-%m-%dT%H:%M:%SZ}/{end:%Y-%m-%dT%H:%M:%SZ}",
            "query": {"eo:cloud_cover": {"lt": settings.OPEN_MAX_CLOUD_COVER}},
            "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}],
            "limit": 1,
        },
        timeout=30,
    )
    response.raise_for_status()
    features = response.json().get("features") or []
    return features[0] if features else None


def vegetation_and_water(lat: float, lon: float) -> Dict[str, Optional[float]]:
    """NDVI et NDWI au point, d'après l'image Sentinel-2 retenue."""
    result = {"ndvi": None, "ndwi": None}
    scene = find_sentinel2_scene(lat, lon)
    if not scene:
        logger.info("Aucune image Sentinel-2 assez claire pour ce point")
        return result
    assets = scene["assets"]
    names = [name for name in ("red", "green", "nir", "scl") if name in assets]
    with ThreadPoolExecutor(max_workers=len(names)) as pool:
        raw = dict(zip(names, pool.map(lambda name: _sample(assets[name]["href"], lon, lat), names)))
    if raw.get("scl") is not None and int(raw["scl"]) in SCL_CLOUD_CLASSES:
        logger.info("Sentinel-2 %s : point sous un nuage, NDVI/NDWI ignorés", scene.get("id"))
        return result
    offset_applied = bool(scene.get("properties", {}).get("earthsearch:boa_offset_applied"))
    red, green, nir = (
        _reflectance(raw.get(name), assets[name], offset_applied) for name in ("red", "green", "nir")
    )
    result["ndvi"] = normalized_difference(nir, red)
    result["ndwi"] = normalized_difference(green, nir)
    logger.info("Sentinel-2 %s : NDVI=%s NDWI=%s", scene.get("id"), result["ndvi"], result["ndwi"])
    return result


def land_use(lat: float, lon: float) -> Optional[str]:
    """Occupation du sol (ESA WorldCover 2021) au point."""
    value = _sample(worldcover_tile_url(lat, lon), lon, lat)
    if value is None:
        return None
    return WORLDCOVER_CLASSES.get(int(value))


def slope_from_grid(grid, res_x_deg: float, res_y_deg: float, lat: float) -> float:
    """Pente en % au centre d'une grille 3 x 3 d'altitudes (méthode de Horn)."""
    (a, b, c), (d, _e, f), (g, h, i) = grid
    dx = res_x_deg * 111320.0 * math.cos(math.radians(lat))
    dy = res_y_deg * 110540.0
    dz_dx = ((c + 2 * f + i) - (a + 2 * d + g)) / (8 * dx)
    dz_dy = ((g + 2 * h + i) - (a + 2 * b + c)) / (8 * dy)
    return round(math.hypot(dz_dx, dz_dy) * 100, 2)


def slope_percent(lat: float, lon: float) -> Optional[float]:
    """Pente en % au point (Copernicus DEM, 30 m)."""
    import rasterio
    from rasterio.windows import Window

    with rasterio.Env(**_GDAL_ENV), rasterio.open(dem_tile_url(lat, lon)) as ds:
        row, col = ds.index(lon, lat)
        if not (1 <= row < ds.height - 1 and 1 <= col < ds.width - 1):
            return None  # bord de tuile : on garde la valeur par défaut
        grid = ds.read(1, window=Window(col - 1, row - 1, 3, 3)).astype(float).tolist()
        return slope_from_grid(grid, abs(ds.res[0]), abs(ds.res[1]), lat)


def analyse_point(lat: float, lon: float) -> Dict[str, Any]:
    """Même résultat que l'analyse Earth Engine : ndvi, ndwi, land_use."""
    result = {"ndvi": None, "ndwi": None, "land_use": "Inconnu"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        vegetation = pool.submit(vegetation_and_water, lat, lon)
        occupation = pool.submit(land_use, lat, lon)
        try:
            result.update(vegetation.result())
        except Exception as exc:
            logger.warning("Sentinel-2 (source ouverte) indisponible : %s", exc)
        try:
            result["land_use"] = occupation.result() or "Inconnu"
        except Exception as exc:
            logger.warning("WorldCover (source ouverte) indisponible : %s", exc)
    return result
