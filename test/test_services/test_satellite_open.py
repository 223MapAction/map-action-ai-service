"""Tests de la source satellite ouverte (SATELLITE_PROVIDER=open).

Aucun appel réseau : le catalogue STAC et la lecture des images sont simulés.
"""
from unittest.mock import MagicMock, patch

import pytest

from app.services import satellite_open, spatial_calculator


def test_tuile_worldcover():
    # Bamako : tuile 3° x 3° dont le coin sud-ouest est 12° N, 9° O.
    assert satellite_open.worldcover_tile_url(12.64, -8.0).endswith("_v200_N12W009_Map.tif")
    # Hémisphère sud et est : Kinshasa.
    assert satellite_open.worldcover_tile_url(-4.32, 15.31).endswith("_v200_S06E015_Map.tif")


def test_tuile_dem():
    url = satellite_open.dem_tile_url(12.64, -8.0)
    assert url.endswith("Copernicus_DSM_COG_10_N12_00_W008_00_DEM.tif")
    assert satellite_open.dem_tile_url(-4.32, 15.31).endswith("Copernicus_DSM_COG_10_S05_00_E015_00_DEM.tif")


def test_reflectance_et_indices():
    asset = {"raster:bands": [{"scale": 0.0001, "offset": -0.1}]}
    red = satellite_open._reflectance(1729, asset)
    assert red == pytest.approx(0.0729)
    assert satellite_open._reflectance(None, asset) is None
    # Décalage déjà retiré par l'archive : seule l'échelle s'applique.
    assert satellite_open._reflectance(567, asset, offset_applied=True) == pytest.approx(0.0567)
    assert satellite_open.normalized_difference(0.4, 0.1) == pytest.approx(0.6)
    assert satellite_open.normalized_difference(None, 0.1) is None
    assert satellite_open.normalized_difference(0.0, 0.0) is None
    # Jamais hors de [-1, 1], même avec une réflectance négative.
    assert satellite_open.normalized_difference(0.3, -0.04) == 1.0


def test_pente_terrain_plat_et_incline():
    plat = [[300.0] * 3] * 3
    assert satellite_open.slope_from_grid(plat, 1 / 3600, 1 / 3600, 0.0) == 0.0
    # +3 m par colonne, colonnes de ~30,9 m à l'équateur : pente ~9,7 %.
    incline = [[300.0, 303.0, 306.0]] * 3
    assert satellite_open.slope_from_grid(incline, 1 / 3600, 1 / 3600, 0.0) == pytest.approx(9.7, abs=0.1)


def _scene(offset_applied=False):
    bande = [{"scale": 0.0001, "offset": -0.1}]
    return {"id": "S2_TEST", "properties": {"earthsearch:boa_offset_applied": offset_applied}, "assets": {
        nom: {"href": f"https://exemple/{nom}.tif", "raster:bands": bande} for nom in ("red", "green", "nir", "scl")
    }}


def test_vegetation_et_eau_d_apres_l_image_la_moins_nuageuse():
    valeurs = {"red": 1500.0, "green": 1300.0, "nir": 4100.0, "scl": 4.0}
    reponse = MagicMock()
    reponse.json.return_value = {"features": [_scene()]}
    with patch.object(satellite_open.requests, "post", return_value=reponse) as post, \
         patch.object(satellite_open, "_sample", side_effect=lambda href, lon, lat: valeurs[href.split("/")[-1][:-4]]):
        resultat = satellite_open.vegetation_and_water(12.64, -8.0)

    demande = post.call_args.kwargs["json"]
    assert demande["intersects"]["coordinates"] == [-8.0, 12.64]
    assert demande["sortby"][0]["field"] == "properties.eo:cloud_cover"
    # Réflectances 0.05 / 0.03 / 0.31 : NDVI = (0.31-0.05)/(0.31+0.05).
    assert resultat["ndvi"] == pytest.approx(0.7222, abs=1e-4)
    assert resultat["ndwi"] == pytest.approx(-0.8235, abs=1e-4)


def test_decalage_deja_applique_par_l_archive():
    # Valeurs réelles relevées à Niono (rizières) le 30/12/2025.
    valeurs = {"red": 567.0, "green": 654.0, "nir": 2688.0, "scl": 4.0}
    reponse = MagicMock()
    reponse.json.return_value = {"features": [_scene(offset_applied=True)]}
    with patch.object(satellite_open.requests, "post", return_value=reponse), \
         patch.object(satellite_open, "_sample", side_effect=lambda href, lon, lat: valeurs[href.split("/")[-1][:-4]]):
        resultat = satellite_open.vegetation_and_water(14.27, -5.99)
    assert resultat["ndvi"] == pytest.approx(0.6516, abs=1e-4)


def test_point_sous_un_nuage():
    valeurs = {"red": 5000.0, "green": 5000.0, "nir": 5000.0, "scl": 9.0}
    reponse = MagicMock()
    reponse.json.return_value = {"features": [_scene()]}
    with patch.object(satellite_open.requests, "post", return_value=reponse), \
         patch.object(satellite_open, "_sample", side_effect=lambda href, lon, lat: valeurs[href.split("/")[-1][:-4]]):
        assert satellite_open.vegetation_and_water(12.64, -8.0) == {"ndvi": None, "ndwi": None}


def test_aucune_image_claire():
    reponse = MagicMock()
    reponse.json.return_value = {"features": []}
    with patch.object(satellite_open.requests, "post", return_value=reponse):
        assert satellite_open.vegetation_and_water(12.64, -8.0) == {"ndvi": None, "ndwi": None}


def test_occupation_du_sol_compatible_avec_le_moteur_d_impact():
    with patch.object(satellite_open, "_sample", return_value=50.0):
        assert "bâti" in satellite_open.land_use(12.64, -8.0).lower()
    with patch.object(satellite_open, "_sample", return_value=80.0):
        assert "eau" in satellite_open.land_use(12.64, -8.0).lower()
    with patch.object(satellite_open, "_sample", return_value=40.0):
        assert "agricole" in satellite_open.land_use(12.64, -8.0).lower()


def test_source_injoignable_valeurs_par_defaut():
    with patch.object(satellite_open, "vegetation_and_water", side_effect=OSError("réseau")), \
         patch.object(satellite_open, "land_use", side_effect=OSError("réseau")):
        assert satellite_open.analyse_point(12.64, -8.0) == {"ndvi": None, "ndwi": None, "land_use": "Inconnu"}


def test_choix_de_la_source_open(monkeypatch):
    monkeypatch.setattr(spatial_calculator, "SATELLITE_PROVIDER", "open")
    attendu = {"ndvi": 0.2, "ndwi": -0.3, "land_use": "Urbain / Bâti"}
    with patch.object(satellite_open, "analyse_point", return_value=attendu), \
         patch.object(satellite_open, "slope_percent", return_value=1.8):
        assert spatial_calculator.get_satellite_analysis(12.64, -8.0) == attendu
        assert spatial_calculator.get_slope_data(12.64, -8.0) == 1.8


def test_pente_ouverte_indisponible(monkeypatch):
    monkeypatch.setattr(spatial_calculator, "SATELLITE_PROVIDER", "open")
    with patch.object(satellite_open, "slope_percent", side_effect=OSError("réseau")):
        assert spatial_calculator.get_slope_data(12.64, -8.0) == spatial_calculator.DEFAULT_SLOPE_PERCENT


def test_choix_de_la_source_none(monkeypatch):
    monkeypatch.setattr(spatial_calculator, "SATELLITE_PROVIDER", "none")
    with patch.object(satellite_open, "analyse_point") as ouverte, \
         patch.object(spatial_calculator.requests, "get") as reseau:
        assert spatial_calculator.get_satellite_analysis(12.64, -8.0) == {"ndvi": None, "ndwi": None, "land_use": "Inconnu"}
        assert spatial_calculator.get_slope_data(12.64, -8.0) == spatial_calculator.DEFAULT_SLOPE_PERCENT
    ouverte.assert_not_called()
    reseau.assert_not_called()
