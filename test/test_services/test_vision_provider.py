"""
Tests du choix du moteur de vision (VISION_PROVIDER).

Vérifie que l'analyse des photos fonctionne avec Gemini (défaut) comme avec
tout serveur compatible OpenAI, dont un modèle ouvert hébergé chez soi.
Aucun appel réseau : requests.post est remplacé par un faux.
"""
import json
from unittest.mock import MagicMock

import pytest

from app.services import ai_service

ANALYSE = {
    "macro_category": "Eau",
    "sub_category": "Canal bouché",
    "source_size_meters": 20.0,
    "spread_vectors": ["water_current"],
    "description": "Canal obstrué par des déchets.",
}


def _reponse(status=200, body=None):
    reponse = MagicMock()
    reponse.status_code = status
    reponse.reason = "Service Unavailable" if status == 503 else "OK"
    reponse.json.return_value = body or {}
    reponse.text = json.dumps(body or {})
    reponse.raise_for_status.return_value = None
    return reponse


def _corps_gemini(texte):
    return {"candidates": [{"content": {"parts": [{"text": texte}]}}]}


def _corps_openai(texte):
    return {"choices": [{"message": {"content": texte}}]}


@pytest.fixture
def faux_post(monkeypatch):
    post = MagicMock()
    monkeypatch.setattr(ai_service.requests, "post", post)
    monkeypatch.setattr(ai_service.time, "sleep", lambda _s: None)
    return post


@pytest.fixture
def reglages(monkeypatch):
    def regler(**valeurs):
        for nom, valeur in valeurs.items():
            monkeypatch.setattr(ai_service.settings, nom, valeur, raising=False)
    return regler


def test_gemini_reste_le_moteur_par_defaut(faux_post, reglages):
    reglages(VISION_PROVIDER="gemini", GEMINI_API_KEY="cle-test")
    faux_post.return_value = _reponse(body=_corps_gemini(json.dumps(ANALYSE)))

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image", "image/png")

    assert resultat.sub_category == "Canal bouché"
    url = faux_post.call_args.args[0]
    payload = faux_post.call_args.kwargs["json"]
    assert url.startswith("https://generativelanguage.googleapis.com/")
    assert "key=cle-test" in url
    assert payload["contents"][0]["parts"][1]["inline_data"]["mime_type"] == "image/png"


def test_moteur_ouvert_compatible_openai(faux_post, reglages):
    reglages(
        VISION_PROVIDER="openai_compatible",
        VISION_API_URL="http://localhost:11434/v1/chat/completions",
        VISION_MODEL="qwen2.5vl:7b",
        VISION_API_KEY="",
    )
    faux_post.return_value = _reponse(body=_corps_openai(json.dumps(ANALYSE)))

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image", "image/jpeg")

    assert resultat.macro_category == "Eau"
    assert faux_post.call_args.args[0] == "http://localhost:11434/v1/chat/completions"
    payload = faux_post.call_args.kwargs["json"]
    headers = faux_post.call_args.kwargs["headers"]
    assert payload["model"] == "qwen2.5vl:7b"
    image = payload["messages"][1]["content"][1]
    assert image["type"] == "image_url"
    assert image["image_url"]["url"].startswith("data:image/jpeg;base64,")
    # Pas de clé : aucun en-tête d'autorisation n'est envoyé.
    assert "Authorization" not in headers


def test_cle_envoyee_quand_elle_est_reglee(faux_post, reglages):
    reglages(
        VISION_PROVIDER="openai_compatible",
        VISION_API_URL="https://exemple.test/v1/chat/completions",
        VISION_MODEL="modele",
        VISION_API_KEY="secret-test",
    )
    faux_post.return_value = _reponse(body=_corps_openai(json.dumps(ANALYSE)))

    ai_service.analyze_image_bytes_with_gemini(b"image")

    assert faux_post.call_args.kwargs["headers"]["Authorization"] == "Bearer secret-test"


def test_json_entoure_de_texte_est_lu(faux_post, reglages):
    reglages(
        VISION_PROVIDER="openai_compatible",
        VISION_API_URL="http://localhost:11434/v1/chat/completions",
        VISION_MODEL="llava:13b",
    )
    texte = "Voici l'analyse :\n```json\n" + json.dumps(ANALYSE) + "\n```"
    faux_post.return_value = _reponse(body=_corps_openai(texte))

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image")

    assert resultat.sub_category == "Canal bouché"


def test_moteur_ouvert_incomplet_ne_fait_aucun_appel(faux_post, reglages):
    reglages(VISION_PROVIDER="openai_compatible", VISION_API_URL="", VISION_MODEL="")

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image")

    faux_post.assert_not_called()
    assert "pas configuré" in resultat.description


def test_fournisseur_inconnu(faux_post, reglages):
    reglages(VISION_PROVIDER="inconnu")

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image")

    faux_post.assert_not_called()
    assert resultat.macro_category == "Autre"


def test_nouvelle_tentative_apres_indisponibilite(faux_post, reglages):
    reglages(
        VISION_PROVIDER="openai_compatible",
        VISION_API_URL="http://localhost:8000/v1/chat/completions",
        VISION_MODEL="gemma3:12b",
    )
    faux_post.side_effect = [
        _reponse(status=503),
        _reponse(body=_corps_openai(json.dumps(ANALYSE))),
    ]

    resultat = ai_service.analyze_image_bytes_with_gemini(b"image")

    assert faux_post.call_count == 2
    assert resultat.sub_category == "Canal bouché"
