<p align="center">

	
  <img src="https://dashboard.map-action.com/static/media/logo.ff03b7a9.png" width="100" alt="project-logo">
</p>
<p align="center">
    <h1 align="center">map-action-ai-service</h1>
</p>
<p align="center">
    <em>FastAPI wrapper for Map Action Model deployment.</em>
</p>
<p align="center">
	<img src="https://img.shields.io/github/license/223MapAction/map-action-ai-service?style=flat-square&amp;logo=opensourceinitiative&amp;logoColor=white&amp;color=0080ff" alt="License">
	<img src="https://img.shields.io/github/last-commit/223MapAction/map-action-ai-service?style=flat-square&amp;logo=git&amp;logoColor=white&amp;color=0080ff" alt="Last Commit">
	<img src="https://img.shields.io/github/languages/top/223MapAction/map-action-ai-service?style=flat-square&amp;color=0080ff" alt="Top Language">
	<img src="https://img.shields.io/github/languages/count/223MapAction/map-action-ai-service?style=flat-square&amp;color=0080ff" alt="Language Count">
</p>
<p align="center">
		<em>Developed with the software and tools below.</em>
</p>
<p align="center">
	<img src="https://img.shields.io/badge/Streamlit-FF4B4B.svg?style=flat-square&amp;logo=Streamlit&amp;logoColor=white" alt="Streamlit">
	<img src="https://img.shields.io/badge/Pydantic-E92063.svg?style=flat-square&amp;logo=Pydantic&amp;logoColor=white" alt="Pydantic">
	<img src="https://img.shields.io/badge/YAML-CB171E.svg?style=flat-square&amp;logo=YAML&amp;logoColor=white" alt="YAML">
	<img src="https://img.shields.io/badge/OpenAI-412991.svg?style=flat-square&amp;logo=OpenAI&amp;logoColor=white" alt="OpenAI">
	<img src="https://img.shields.io/badge/Celery-37814A.svg?style=flat-square&amp;logo=Celery&amp;logoColor=white" alt="Celery">
	<br>
	<img src="https://img.shields.io/badge/Python-3776AB.svg?style=flat-square&amp;logo=Python&amp;logoColor=white" alt="Python">
	<img src="https://img.shields.io/badge/Docker-2496ED.svg?style=flat-square&amp;logo=Docker&amp;logoColor=white" alt="Docker">
	<img src="https://img.shields.io/badge/GitHub%20Actions-2088FF.svg?style=flat-square&amp;logo=GitHub-Actions&amp;logoColor=white" alt="GitHub Actions">
	<img src="https://img.shields.io/badge/Pytest-0A9EDC.svg?style=flat-square&amp;logo=Pytest&amp;logoColor=white" alt="Pytest">
	<img src="https://img.shields.io/badge/FastAPI-009688.svg?style=flat-square&amp;logo=FastAPI&amp;logoColor=white" alt="FastAPI">
</p>

<br><!-- TABLE OF CONTENTS -->

<details>
  <summary>Table of Contents</summary><br>

-   [Overview](#overview)
-   [Features](#features)
-   [Repository Structure](#repository-structure)
-   [Modules](#modules)
-   [Getting Started](#getting-started)
    -   [Installation](#installation)
    -   [Usage](#usage)
    -   [Tests](#tests)
-   [Contributing](#contributing)
-   [License](#license)
-   [Acknowledgments](#acknowledgments)
-   [Code of Conduct](#code-of-conduct)
</details>
<hr>

## Overview

map-action-ai-service (formerly Model_deploy) is a versatile open-source project designed for seamless deployment and scalable management of machine learning models. Leveraging FastAPI, Celery, and Transformers, it offers robust features such as asynchronous task management, context building, and image classification. With Dockerized environments, CI/CD pipelines, and PostgreSQL integration, Model_deploy ensures efficient ML deployment with enhanced maintainability and scalability. This project's value proposition lies in simplifying ML model deployment processes while enabling reliable and performance-driven AI applications.
[Developer Documentation](https://223mapaction.github.io/map-action-ai-service/)

---

## System Architecture

The system uses FastAPI endpoints to make predictions using computer vision models and generate summaries using a Large Language Model (LLM).

![System Architecture Diagram](system_arch.png)


---

## How it works

1. The user submits an image through the FastAPI endpoint.
2. The image is processed by a Convolutional Neural Network (CNN) for classification.
3. Based on the CNN output, relevant context is retrieved from the database.
4. The LLM generates a summary using the image classification and retrieved context.
5. The results are returned to the user and stored in the database.

---

## Features

|     | Feature              | Description                                                                                                              |
| --- | -------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| ⚙️  | **Architecture**     | Utilizes FastAPI for API creation, Celery for asynchronous tasks, and PostgreSQL for database operations.                |
| 🖼️  | **Image Processing** | Implements CNN-based image classification for environmental issue detection.                                             |
| 🧠  | **LLM Integration**  | Incorporates Large Language Models for context-aware summarization and response generation.                              |
| 🔌  | **Integrations**     | Connects with OpenAI models, uses Redis for Celery task queuing, and implements GitHub Actions for CI/CD.                |
| 🧩  | **Modularity**       | Features a modular codebase with separate services for CNN processing, LLM operations, and API handling.                 |
| 🛡️  | **Security**         | Implements secure practices for handling sensitive information and maintains Docker secrets.                             |
| 📦  | **Dependencies**     | Relies on key libraries including FastAPI, Celery, Transformers, PyTorch, and PostgreSQL for robust ML model deployment. |

---

## Repository Structure

```sh
└── map-action-ai-service/
    ├── .github
    │   └── workflows
    ├── app
    │   ├── apis
    │   ├── models
    │   └── services
    │       ├── analysis
    │       ├── celery
    │       ├── cnn
    │       ├── llm
    │       └── websockets
    ├── config
    │   └── redis
    ├── cv_model
    ├── docs
    ├── documents
    ├── test
    │   ├── test_apis
    │   ├── test_celery
    │   ├── test_cnn
    │   ├── test_database
    │   ├── test_image_model
    │   └── test_llm
    ├── vector_index
    ├── Dockerfile
    ├── Dockerfile.CI
    ├── Dockerfile.Celery
    ├── LICENSE
    ├── README.md
    ├── _cd_pipeline.yaml
    ├── _ci_pipeline.yml
    ├── mkdocs.yml
    ├── pytest.ini
    ├── requirements.txt
```

This structure highlights the main components of the Model_deploy project:

-   `app/`: Contains the core application code
    -   `apis/`: API endpoints
    -   `models/`: Data models
    -   `services/`: Various services including CNN, LLM, and Celery tasks
-   `config/`: Configuration files
-   `cv_model/`: Computer Vision model files
-   `docs/`: Documentation files
-   `documents/`: Document storage for LLM processing
-   `test/`: Test suites for different components
-   `vector_index/`: Vector storage for LLM
-   Docker-related files for containerization
-   CI/CD pipeline configurations
-   Documentation and licensing files

---

## Modules

<details closed><summary>.</summary>

| File                                                                                             | Summary                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [requirements.txt](https://github.com/223MapAction/map-action-ai-service/blob/main/requirements.txt)    | Lists Python package dependencies in requirements.txt for seamless project setup and reproducibility. Key libraries include fastapi, celery, transformers, and uvicorn to support ML deployment. Enhances project scalability and maintainability by managing package versions efficiently. |
| [Dockerfile.Celery](https://github.com/223MapAction/map-action-ai-service/blob/main/Dockerfile.Celery)  | Builds a Docker image for Celery worker, leveraging Python 3.10.13, to manage asynchronous tasks in the Model_deploy project. Inherits project dependencies from requirements.txt while ensuring a streamlined environment setup for seamless task execution.                               |
| [Dockerfile](https://github.com/223MapAction/map-action-ai-service/blob/main/Dockerfile)                | Enables deploying a Python application using Uvicorn server, handling data processing requests. Utilizes Docker for portability, installs dependencies, and configures the execution environment. Dynamically serves the app on port 8001 in the container.                                 |
| [Dockerfile.CI](https://github.com/223MapAction/map-action-ai-service/blob/main/Dockerfile.CI)          | Builds Python environment, installs project dependencies, and runs test coverage using pytest in the CI pipeline for Model_deploy.                                                                                                                                                          |
| [\_cd_pipeline.yaml](https://github.com/223MapAction/map-action-ai-service/blob/main/_cd_pipeline.yaml) | Sets up Docker services for a FastAPI app, Redis, and Celery workers with networking configurations in a micro-services environment. Enables communication between services for seamless deployment and scalability.                                                                        |
| [\_ci_pipeline.yml](https://github.com/223MapAction/map-action-ai-service/blob/main/_ci_pipeline.yml)   | Automates creation and configuration of a CI service within the Model_deploy repository. Orchestrates building a Docker container for testing purposes based on the specified Dockerfile.CI. Integrates environment variables for seamless deployment.                                      |

</details>

<details closed><summary>app</summary>

| File                                                                                    | Summary                                                                                                                                                                                                                                                 |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [main.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/main.py)         | Initializes FastAPI app with CORS middleware.-Connects to the database on app startup.-Gracefully disconnects from the database on app shutdown.-Includes main_routers APIs under /api1 prefix.                                                         |
| [database.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/database.py) | Establishes a connection to a PostgreSQL database within the Model_deploy repo's app module. Leveraging the databases library, it initializes a database instance with a predefined URL for subsequent data operations across the ML deployment system. |

</details>

<details closed><summary>app.services.llm</summary>

| File                                                                                       | Summary                         |
| ------------------------------------------------------------------------------------------ | ------------------------------- |
| [llm.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/services/llm/llm.py) | Contains core LLM functionality |

</details>

<details closed><summary>app.services.cnn</summary>

| File                                                                                                             | Summary                                                                                                             |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| [cnn_preprocess.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/services/cnn/cnn_preprocess.py) | Implements image preprocessing for the CNN model, including resizing and normalization.                             |
| [cnn.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/services/cnn/cnn.py)                       | Contains the main CNN prediction logic, using a pre-trained VGG16 model to classify environmental issues in images. |
| [cnn_model.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/services/cnn/cnn_model.py)           | Defines the CNN model architecture, adapting VGG16 for the specific classification task.                            |

</details>

<details closed><summary>app.apis</summary>

| File                                                                                               | Summary                                                                                                                                                                                                                                                                |
| -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [main_router.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/apis/main_router.py) | Handles image prediction, contextualization, and data insertion. Utilizes FastAPI, requests, and Celery for async tasks. Fetches images, processes predictions, and stores results in the Mapapi_prediction table. Resilient to exceptions with proper error handling. |

</details>

<details closed><summary>app.models</summary>

| File                                                                                                 | Summary                                                                               |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| [image_model.py](https://github.com/223MapAction/map-action-ai-service/blob/master/app/models/image_model.py) | Defines ImageModel with image_name, sensitive_structures, and incident_id attributes. |

</details>

<details closed><summary>test.apis</summary>

| File                                                                                                          | Summary                                                                                                                                            |
| ------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| [test_main_router.py](https://github.com/223MapAction/map-action-ai-service/blob/master/test/apis/test_main_router.py) | Verifies FastAPI endpoint functionality by simulating HTTP requests to ensure the Index route returns a 200 status code and correct JSON response. |

</details>

<details closed><summary>.github.workflows</summary>

| File                                                                                              | Summary                                                                                                                                                                                                                                                  |
| ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [ci_cd.yml](https://github.com/223MapAction/map-action-ai-service/blob/master/.github/workflows/ci_cd.yml) | Handles continuous integration and deployment via GitHub Actions. Runs test suites to validate code quality, builds and pushes Docker images, and deploys the ML model API on master branch pushes. Includes secret handling for Docker Hub credentials. |

</details>

---

## Getting Started

This section lets someone unfamiliar with Map Action run the AI service on their own machine.

### Requirements

-   Docker and Docker Compose.
-   A PostgreSQL database reachable from Docker (the same database as
    [`map-action-api`](https://github.com/223MapAction/map-action-api), or any other).

Redis is started by the local Docker setup.

### Installation

1. Clone the repository:

    ```bash
    git clone https://github.com/223MapAction/map-action-ai-service.git
    cd map-action-ai-service
    ```

2. Create the configuration file and fill in the variables you need (table below):

    ```bash
    cp .cv_deploy.env.example .cv_deploy.env
    ```

3. Build and start the containers (FastAPI app, Redis, Celery worker):

    ```bash
    docker compose -f docker-compose.local.yaml up --build
    ```

### Configuration

All variables go in `.cv_deploy.env`, which is never committed. A missing optional variable disables the matching
feature; the service still starts.

| Variable | Required | Purpose |
|---|---|---|
| `POSTGRES_URL` | Yes | PostgreSQL connection string, e.g. `postgresql://user:password@host:5432/db`. |
| `REDIS_URL` | Yes | Celery broker. With the local Docker setup: `redis://:<password>@redis:6379/0`, where `<password>` is the `requirepass` value of `config/redis/redis.conf`. |
| `VISION_PROVIDER` | No | Vision engine that classifies the photo of an incident: `gemini` (default) or `openai_compatible`. See [Vision engine](docs/vision-engine.md). |
| `GEMINI_API_KEY`, `GEMINI_MODEL` | With `VISION_PROVIDER=gemini` | Google Gemini key and model. |
| `VISION_API_URL`, `VISION_MODEL`, `VISION_API_KEY` | With `VISION_PROVIDER=openai_compatible` | Any OpenAI-compatible endpoint, including a self-hosted open model (Ollama, vLLM). The key is optional. |
| `DEEPSEEK_API_KEY`, `DEEPSEEK_API_URL`, `DEEPSEEK_MODEL` | For the assistant | Chat model. `DEEPSEEK_API_URL` is the base URL of any OpenAI-compatible chat server, including a self-hosted open model (for Ollama: `http://host:11434/v1`, with any non-empty key). Without a key, the assistant answers that it is not configured; the rest of the service works. |
| `SATELLITE_PROVIDER` | No | Source of satellite data: `earthengine` (default), `open` (public open-data archives, no account) or `none`. See [Satellite data source](docs/satellite-source.md). |
| `GEE_PROJECT_ID`, `GEE_SERVICE_ACCOUNT_FILE` | With `SATELLITE_PROVIDER=earthengine` | Google Earth Engine project and service-account key (default file: `gee-key.json`). Without them, satellite analysis is disabled and a warning is logged. |
| `COPERNICUS_CLIENT_ID`, `COPERNICUS_CLIENT_SECRET` | No | Copernicus Data Space (Sentinel data). |
| `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_BUCKET` | No | Read and write images in Supabase Storage. |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_BUCKET_NAME`, `AWS_REGION` | No | Read and write images in Amazon S3. |
| `SERVER_URL` | No | Public address of this service, used in generated links. |

Never commit `.cv_deploy.env` or `gee-key.json`.

### Usage

Once the containers are running:

-   the service answers at `http://localhost:8001`;
-   the interactive API documentation (OpenAPI) is at `http://localhost:8001/docs`.

To connect it to the API, set `MODEL_DEPLOY_ANALYZE_URL` and `MODEL_DEPLOY_CHAT_URL` in the `.env` of
[`map-action-api`](https://github.com/223MapAction/map-action-api#setup).

### Tests

```bash
docker compose -f _ci_pipeline.yml up --build
```

---

## Contributing

Contributions are welcome! Here are several ways you can contribute:

-   **[Report Issues](https://github.com/223MapAction/map-action-ai-service/issues)**: Submit bugs found or log feature requests for the `map-action-ai-service` project.
-   **[Submit Pull Requests](https://github.com/223MapAction/map-action-ai-service/pulls)**: Review open PRs, and submit your own PRs.
-   **[Join the Discussions](https://github.com/223MapAction/map-action-ai-service/discussions)**: Share your insights, provide feedback, or ask questions.

See our [Contribution Guidelines](https://github.com/223MapAction/.github/blob/main/CONTRIBUTING.md) for details on how to contribute.

<details closed>
<summary>Contributor Graph</summary>
<br>
<p align="center">
   <a href="https://github.com/223MapAction/map-action-ai-service/graphs/contributors">
      <img src="https://contrib.rocks/image?repo=223MapAction/map-action-ai-service">
   </a>
</p>
</details>

---

## License

This project is licensed under the [GNU Affero General Public License v3.0](https://choosealicense.com/licenses/agpl-3.0/). For more details, refer to the [LICENSE](LICENSE) file.

---

## Acknowledgments

-   List any resources, contributors, inspiration, etc. here.

[**Return**](#-overview)

---

## Code of Conduct

See our [Code of Conduct](https://github.com/223MapAction/.github/blob/main/CODE_OF_CONDUCT.md) for details on expected behavior in our community.

---

## Digital Public Goods Standard Compliance

This project aims to comply with the Digital Public Goods Standard. Below is a summary of our current compliance status:

1. Relevance to Sustainable Development Goals: The project aligns with SDGs by promoting sustainable urban and environmental management through technology and data-driven insights.
2. Use of Approved Open License: Compliant (AGPL-3.0 license)
3. Clear Ownership: The project is owned and maintained by Map Action, ensuring accountability and continuous development.
4. Platform Independence: The project is designed to be platform-independent, running on various operating systems and environments with Docker support.
5. Documentation: Largely compliant (see README and [developer documentation](https://223mapaction.github.io/map-action-ai-service/))
6. Mechanism for Extracting Data: The project includes APIs and data processing pipelines to extract and analyze environmental data efficiently.
7. Adherence to Privacy and Applicable Laws: The project follows best practices for data privacy and complies with relevant legal requirements to protect user data.
8. Adherence to Standards & Best Practices: The project adheres to industry standards and best practices in software development, ensuring high-quality and reliable solutions.
9. Do No Harm Assessment: The project undergoes regular assessments to ensure it does not negatively impact users or the environment.

For a detailed assessment and ongoing compliance efforts, please see our [Digital Public Goods Standard Assessment](DPG_ASSESSMENT.md).
