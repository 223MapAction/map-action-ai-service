"""Adresse de l'assistant : la base comme l'adresse complète sont acceptées."""
import pytest

from app.services.ai_service import chat_completions_url


@pytest.mark.parametrize("reglage, attendu", [
    ("https://api.deepseek.com", "https://api.deepseek.com/v1/chat/completions"),
    ("https://api.deepseek.com/", "https://api.deepseek.com/v1/chat/completions"),
    # Ancienne valeur par défaut : elle ne doit plus doubler le chemin.
    ("https://api.deepseek.com/chat/completions", "https://api.deepseek.com/chat/completions"),
    ("https://api.deepseek.com/v1", "https://api.deepseek.com/v1/chat/completions"),
    # Modèle ouvert hébergé soi-même (Ollama, vLLM).
    ("http://host.docker.internal:11434/v1", "http://host.docker.internal:11434/v1/chat/completions"),
    ("http://vllm:8000/v1/chat/completions", "http://vllm:8000/v1/chat/completions"),
])
def test_adresse_de_l_assistant(reglage, attendu):
    assert chat_completions_url(reglage) == attendu
