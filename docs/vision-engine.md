# Vision engine

When an incident is reported, the AI service sends its photo to a **vision engine**: a model that looks at the
image and returns the type of incident (from the official taxonomy), the visible size of its source, how it can
spread, and a description.

The engine is a setting, not a dependency. The platform can use a proprietary service or an open model hosted by
the operator, without any change to the code.

| `VISION_PROVIDER` | Engine | Settings |
|---|---|---|
| `gemini` (default) | Google Gemini API | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| `openai_compatible` | Any server exposing the OpenAI Chat Completions API with images | `VISION_API_URL`, `VISION_MODEL`, `VISION_API_KEY` (optional) |

If no engine is reachable, the incident is still recorded and handled normally. It is then classified
"Autre / Incident non répertorié", with the reason in its description.

## Using an open model hosted on your own server

The `openai_compatible` engine works with the common open-source inference servers, for example
[Ollama](https://ollama.com), [vLLM](https://docs.vllm.ai) or [LocalAI](https://localai.io), and with open
vision models such as Qwen2.5-VL, Gemma 3 or LLaVA. No data leaves the operator's infrastructure.

Example with Ollama, on the machine that runs the AI service:

```bash
ollama pull qwen2.5vl:7b
```

Then in `.cv_deploy.env`:

```bash
VISION_PROVIDER=openai_compatible
# From inside the Docker container, the host machine is host.docker.internal
# (on Linux, add `extra_hosts: ["host.docker.internal:host-gateway"]` to the service)
VISION_API_URL=http://host.docker.internal:11434/v1/chat/completions
VISION_MODEL=qwen2.5vl:7b
```

Restart the service. The logs show `Analyse vision (qwen2.5vl:7b) réussie` for each analysed photo.

Accuracy depends on the model: larger models classify better but need more memory (a GPU is recommended in
production). Test a sample of real incident photos before switching.

## How it works

The code is in [`app/services/ai_service.py`](https://github.com/223MapAction/map-action-ai-service/blob/main/app/services/ai_service.py):
the same prompt and taxonomy are sent to either engine, and the answer is validated against the same schema.
Tests: [`test/test_services/test_vision_provider.py`](https://github.com/223MapAction/map-action-ai-service/blob/main/test/test_services/test_vision_provider.py).
