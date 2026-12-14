# Satellite data source

The impact engine (`POST /analyze`, `POST /analyze/upload`) adds context about the place of an incident:

- **vegetation index (NDVI)** and **water index (NDWI)**, from Sentinel-2 imagery;
- **land cover** (built-up, cropland, water, grassland…);
- **slope** of the terrain.

The source of these data is a setting, not a dependency. It is chosen with `SATELLITE_PROVIDER`.

| `SATELLITE_PROVIDER` | Source | Account needed |
|---|---|---|
| `earthengine` (default) | Google Earth Engine | Yes: `GEE_PROJECT_ID`, `GEE_SERVICE_ACCOUNT_FILE` |
| `open` | Public open-data archives, read directly | No |
| `none` | No satellite data; neutral default values | No |

If the chosen source cannot be reached, the incident is still analysed. NDVI and NDWI are then empty, land cover
is "Inconnu" and slope is 5 %. With `earthengine`, the same happens when no Earth Engine credentials are set.

## The open source (`SATELLITE_PROVIDER=open`)

All three datasets are open data, free to use, and read from public cloud archives. No account and no key are
needed. Only the bytes around the incident's location are downloaded: the files are Cloud Optimized GeoTIFFs.

| Data | Dataset | Licence | Found through |
|---|---|---|---|
| NDVI, NDWI | Sentinel-2 Level-2A (Copernicus), least cloudy image of the last 365 days, cloud and cloud-shadow pixels skipped | Copernicus open licence | [Earth Search](https://earth-search.aws.element84.com/v1) STAC catalogue |
| Land cover | [ESA WorldCover 2021](https://esa-worldcover.org) (10 m) | CC BY 4.0 | Public archive `esa-worldcover` |
| Slope | [Copernicus DEM GLO-30](https://spacedata.copernicus.eu/collections/copernicus-digital-elevation-model) (30 m) | Copernicus open licence | Public archive `copernicus-dem-30m` |

Settings, all optional:

| Variable | Default | Role |
|---|---|---|
| `OPEN_STAC_URL` | `https://earth-search.aws.element84.com/v1` | Any STAC API serving Sentinel-2 Level-2A with `red`, `green`, `nir` and `scl` assets |
| `OPEN_S2_COLLECTION` | `sentinel-2-l2a` | Collection name in that catalogue |
| `OPEN_MAX_CLOUD_COVER` | `20` | Maximum cloud cover of the image, in % |
| `OPEN_LOOKBACK_DAYS` | `365` | How far back to look for an image |
| `OPEN_WORLDCOVER_URL` | ESA WorldCover archive | URL template with `{tile}` (for example `N12W009`) |
| `OPEN_DEM_URL` | Copernicus DEM archive | URL template with `{lat}` and `{lon}` (for example `N12_00`, `W008_00`) |

The URL templates allow pointing to a mirror, for example a copy of the tiles for one country kept on the
operator's own storage.

Tested on 13 December 2026 at four places in Mali:

| Place | NDVI | NDWI | Land cover | Slope |
|---|---|---|---|---|
| Bamako, city centre | 0.05 | -0.20 | Urbain / Bâti | 1.5 % |
| Sélingué lake | -0.41 | 0.66 | Zones humides herbacées | 0 % |
| Office du Niger rice fields, Niono | 0.65 | -0.61 | Terres agricoles / cultivées | 0.4 % |
| Mount Hombori | 0.16 | -0.35 | Végétation herbacée | 5.3 % |

Each place took about 9 seconds, mostly network time.

## Not covered by this setting

The older route `POST /image/predict` produces satellite charts (a year of NDVI/NDWI and a land-cover chart) and
still needs Earth Engine. The platform's API does not call it: it uses `POST /analyze/upload`.
