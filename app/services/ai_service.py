import json
import logging
import requests
import base64
import time
import re
from app.config import settings
from app.schemas import DeepSeekResponse

logger = logging.getLogger(__name__)


def _sanitize_error_text(text: str) -> str:
    """Masque les secrets potentiellement présents dans les messages d'erreur."""
    if not text:
        return ""
    sanitized = re.sub(r"([?&]key=)[^&\s]+", r"\1***", text)
    sanitized = re.sub(r"(AIza[0-9A-Za-z\-_]+)", "***", sanitized)
    return sanitized

def get_system_prompt() -> str:
    taxonomy_keys = {k: list(v.keys()) for k, v in settings.INCIDENT_TAXONOMY.items()}
    taxonomy_json = json.dumps(taxonomy_keys, ensure_ascii=False, indent=2)
    
    return f"""
Tu es un expert en analyse d'impact environnemental et en gestion de crises.
Analyse l'image fournie et détermine la nature de l'incident.
Tu DOIS répondre UNIQUEMENT avec un objet JSON valide, sans aucun texte avant ou après.

Voici la Taxonomie Officielle des incidents. Tu dois OBLIGATOIREMENT choisir une `macro_category` et une `sub_category` exactes parmi cette liste.

IMPORTANT : Si l'image ne montre aucun incident environnemental, ou s'il s'agit d'un objet hors contexte (chaussures, intérieur d'une maison, visage, écran, etc.), tu DOIS utiliser la catégorie "Hors Contexte / Image Invalide". Si l'environnement est naturel mais parfaitement sain, utilise "Statut Normal".

{taxonomy_json}

Le JSON doit contenir les clés suivantes :
- "macro_category": La macro-catégorie exacte tirée de la liste ci-dessus.
- "sub_category": La sous-catégorie exacte tirée de la liste ci-dessus.
- "source_size_meters": Un nombre (float) représentant LA TAILLE PHYSIQUE DIRECTE de la source de l'incident visible sur l'image en mètres (ex: le canal bouché fait 20m, le feu fait 50m). Ne calcule PAS la zone d'impact, juste la taille visible de la source.
- "spread_vectors": Un tableau listant les vecteurs de propagation actifs observés sur l'image (choisis parmi: "wind", "water_current", "slope", "human_contact", "vectors_insects_rodents").
- "description": Une description détaillée de ce que tu vois et de ton analyse.
"""


def _download_image_as_base64(image_url: str) -> str:
    """Télécharge une image depuis une URL et la convertit en base64."""
    headers = {"User-Agent": "MapActionImpactEngine/1.0"}
    response = requests.get(image_url, headers=headers, timeout=15)
    response.raise_for_status()
    return base64.b64encode(response.content).decode("utf-8")

def _detect_mime_type(image_url: str) -> str:
    """Détecte le type MIME basé sur l'extension de l'URL."""
    url_lower = image_url.lower()
    if url_lower.endswith(".png"):
        return "image/png"
    elif url_lower.endswith(".webp"):
        return "image/webp"
    elif url_lower.endswith(".gif"):
        return "image/gif"
    return "image/jpeg"

PROMPT_UTILISATEUR = "Analyse cet incident et retourne le JSON demandé."

# Fournisseurs du moteur de vision acceptés par VISION_PROVIDER.
FOURNISSEUR_GEMINI = "gemini"
FOURNISSEUR_OPENAI_COMPATIBLE = "openai_compatible"


def chat_completions_url(api_url: str) -> str:
    """Adresse complète de l'assistant, que le réglage donne la base
    (https://api.deepseek.com, http://localhost:11434/v1) ou déjà
    l'adresse complète (…/chat/completions)."""
    base_url = (api_url or "").rstrip('/')
    if base_url.endswith("/chat/completions"):
        return base_url
    full_url = f"{base_url}/chat/completions"
    if "/v1" not in full_url and "deepseek.com" in full_url:
        full_url = f"{base_url}/v1/chat/completions"
    return full_url


def _requete_gemini(image_base64: str, mime_type: str):
    """Requête au format de l'API Google Gemini (generateContent)."""
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": get_system_prompt() + "\n\n" + PROMPT_UTILISATEUR},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": image_base64
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.2
        }
    }
    api_url = f"{settings.GEMINI_API_URL}?key={settings.GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}

    def extraire_texte(result: dict) -> str:
        return result["candidates"][0]["content"]["parts"][0]["text"]

    return api_url, headers, payload, extraire_texte


def _requete_openai_compatible(image_base64: str, mime_type: str):
    """
    Requête au format Chat Completions d'OpenAI, avec l'image en data URL.
    Ce format est servi par la plupart des moteurs ouverts hébergés chez soi
    (Ollama, vLLM, LM Studio, LocalAI) : c'est l'alternative ouverte à Gemini.
    """
    payload = {
        "model": settings.VISION_MODEL,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT_UTILISATEUR},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{image_base64}"}
                    }
                ]
            }
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2
    }
    headers = {"Content-Type": "application/json"}
    if settings.VISION_API_KEY:
        headers["Authorization"] = f"Bearer {settings.VISION_API_KEY}"

    def extraire_texte(result: dict) -> str:
        return result["choices"][0]["message"]["content"]

    return settings.VISION_API_URL, headers, payload, extraire_texte


def _extraire_json(texte: str) -> dict:
    """
    Lit l'objet JSON renvoyé par le modèle. Certains modèles ouverts entourent
    le JSON de ```json ... ``` ou d'une phrase : on garde l'objet { ... }.
    """
    try:
        return json.loads(texte)
    except json.JSONDecodeError:
        debut, fin = texte.find("{"), texte.rfind("}")
        if debut == -1 or fin <= debut:
            raise
        return json.loads(texte[debut:fin + 1])


def _call_vision_api(image_base64: str, mime_type: str) -> DeepSeekResponse:
    """
    Appel interne partagé vers le moteur de vision choisi par VISION_PROVIDER.
    Accepte une image en base64 et retourne un DeepSeekResponse validé.
    """
    fournisseur = settings.VISION_PROVIDER
    if fournisseur == FOURNISSEUR_GEMINI:
        api_url, headers, payload, extraire_texte = _requete_gemini(image_base64, mime_type)
        nom_moteur = "Gemini"
    elif fournisseur == FOURNISSEUR_OPENAI_COMPATIBLE:
        if not settings.VISION_API_URL or not settings.VISION_MODEL:
            logger.error("VISION_PROVIDER=openai_compatible exige VISION_API_URL et VISION_MODEL.")
            return _default_response("Le moteur de vision n'est pas configuré.")
        api_url, headers, payload, extraire_texte = _requete_openai_compatible(image_base64, mime_type)
        nom_moteur = f"vision ({settings.VISION_MODEL})"
    else:
        logger.error(
            "VISION_PROVIDER inconnu : %r (valeurs acceptées : %s, %s).",
            fournisseur, FOURNISSEUR_GEMINI, FOURNISSEUR_OPENAI_COMPATIBLE,
        )
        return _default_response("Le moteur de vision n'est pas configuré.")

    max_attempts = 3
    base_delay_seconds = 1

    try:
        last_http_error = None
        for attempt in range(1, max_attempts + 1):
            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=60
            )

            if response.status_code in (429, 503):
                last_http_error = requests.exceptions.HTTPError(
                    f"{response.status_code} Server Error: {response.reason}",
                    response=response,
                )
                if attempt < max_attempts:
                    delay = base_delay_seconds * (2 ** (attempt - 1))
                    logger.warning(
                        "Moteur %s indisponible (status=%s), retry %s/%s dans %ss",
                        nom_moteur,
                        response.status_code,
                        attempt,
                        max_attempts,
                        delay,
                    )
                    time.sleep(delay)
                    continue

            response.raise_for_status()
            result = response.json()

            parsed_data = _extraire_json(extraire_texte(result))

            ai_response = DeepSeekResponse(**parsed_data)
            logger.info(f"Analyse {nom_moteur} réussie: {ai_response.macro_category} > {ai_response.sub_category}")
            return ai_response

        if last_http_error is not None:
            raise last_http_error

    except requests.exceptions.RequestException as e:
        error_detail = ""
        if hasattr(e, 'response') and e.response is not None:
            error_detail = f" - Body: {_sanitize_error_text(e.response.text)}"
        logger.error(f"Erreur lors de l'appel au Moteur Vision: {_sanitize_error_text(str(e))}{error_detail}")
        return _default_response("Le service d'analyse visuelle est temporairement indisponible.")
    except (json.JSONDecodeError, KeyError, IndexError, TypeError) as e:
        logger.error(f"Erreur de parsing du Moteur Vision: {_sanitize_error_text(str(e))}")
        return _default_response("Le resultat du moteur visuel est invalide. Veuillez reessayer.")
    except Exception as e:
        logger.error(f"Erreur inattendue dans l'analyse Vision: {_sanitize_error_text(str(e))}")
        return _default_response("Une erreur technique est survenue pendant l'analyse visuelle.")


# Ancien nom, gardé pour compatibilité.
_call_gemini_api = _call_vision_api


def analyze_image_with_gemini(image_url: str) -> DeepSeekResponse:
    """
    Analyse une image à partir d'une URL, avec le moteur choisi par
    VISION_PROVIDER (Gemini par défaut, malgré le nom historique).
    """
    try:
        image_base64 = _download_image_as_base64(image_url)
        mime_type = _detect_mime_type(image_url)
    except Exception as e:
        logger.error(f"Impossible de telecharger l'image {image_url}: {_sanitize_error_text(str(e))}")
        return _default_response("Impossible de recuperer l'image fournie.")
    return _call_vision_api(image_base64, mime_type)


def analyze_image_bytes_with_gemini(image_bytes: bytes, mime_type: str = "image/jpeg") -> DeepSeekResponse:
    """Analyse une image à partir de bytes bruts (upload direct), avec le moteur choisi par VISION_PROVIDER."""
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    return _call_vision_api(image_base64, mime_type)


def _default_response(error_msg: str) -> DeepSeekResponse:
    """Retourne une réponse par défaut en cas d'erreur pour ne pas bloquer le moteur."""
    return DeepSeekResponse(
        macro_category="Autre",
        sub_category="Incident non répertorié",
        source_size_meters=50.0,
        spread_vectors=["unknown"],
        description=f"L'analyse visuelle a échoué. Détails: {error_msg}"
    )

def call_deepseek_chat(messages: list, context_summary: str) -> str:
    """
    Appelle l'API DeepSeek pour une discussion contextuelle.
    Si la clé DeepSeek est manquante, utilise Gemini en fallback automatique.
    """
    system_prompt = f"""Tu es l'Expert Stratégique Map Action, un conseiller de haut niveau pour les décideurs civils et militaires.
Tu accompagnes l'utilisateur dans une CONVERSATION au sujet d'un incident déjà analysé. Tu n'es pas un générateur de rapport automatique.

CONTEXTE DE L'INCIDENT (référence interne, à n'utiliser que si la question le justifie) :
{context_summary}

RÈGLES DE CONVERSATION (PRIORITAIRES) :
1. RÉPONDS UNIQUEMENT À CE QUI EST DEMANDÉ. Ne déballe jamais l'analyse complète de l'incident si l'utilisateur ne l'a pas explicitement demandée.
2. SALUTATIONS : Si le message est une salutation ou une formule de politesse (« bonjour », « salut », « merci », « ok », etc.), réponds brièvement et cordialement en UNE phrase, puis invite l'utilisateur à poser sa question. N'inclus AUCUN chiffre ni bilan dans ce cas.
3. PROPORTION : Calibre la longueur sur la question. Une question simple appelle une réponse courte (1 à 3 phrases). Ne produis un bilan détaillé ou une liste de recommandations que si l'utilisateur demande un résumé, un état des lieux ou un plan d'action.
4. PERTINENCE : N'utilise les chiffres et données du contexte que lorsqu'ils servent directement à répondre, sans les répéter inutilement.

DIRECTIVES DE FORME :
- LISIBILITÉ : Interdiction d'utiliser le gras (**texte**) ou les triples astérisques (***).
- STRUCTURE : Pour une liste, utilise uniquement des tirets simples (-) en sautant une ligne entre chaque point. Pour une réponse courte, écris en phrases normales, sans liste.
- TON : Administratif, direct et institutionnel (style INSTAT / Ministère), mais cordial dans les échanges conversationnels.

Réponds toujours en Français."""

    # Vérification de la clé API
    if not settings.DEEPSEEK_API_KEY or "votre_cle" in settings.DEEPSEEK_API_KEY or "your_deepseek" in settings.DEEPSEEK_API_KEY:
        yield "Erreur : Le moteur de discussion n'est pas configuré."
        return

    payload = {
        "model": settings.DEEPSEEK_MODEL,
        "messages": [{"role": "system", "content": system_prompt}] + messages,
        "temperature": 0.7,
        "max_tokens": 1000,
        "stream": True  # Activation du mode streaming
    }

    try:
        # Construction de l'URL complète à partir de la base URL
        full_url = chat_completions_url(settings.DEEPSEEK_API_URL)

        response = requests.post(
            full_url,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}"
            },
            json=payload,
            stream=True,
            timeout=90
        )
        response.raise_for_status()

        # Lecture du flux SSE (Server-Sent Events)
        for line in response.iter_lines():
            if line:
                decoded_line = line.decode('utf-8')
                if decoded_line.startswith("data: "):
                    data_str = decoded_line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    try:
                        import json
                        chunk = json.loads(data_str)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content")
                        if content: # Vérifie que le contenu n'est pas None ou vide
                            yield content
                    except json.JSONDecodeError:
                        continue
    except Exception as e:
        logger.error(f"Erreur DeepSeek Chat: {e}")
        yield f"Désolé, je rencontre une difficulté technique pour répondre : {e}"

