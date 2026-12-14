## Getting Started

**System Requirements:**

-   **Docker**: Ensure Docker is installed and running on your system.

### Installation

<h4>Using Docker</h4>

> 1. Clone the repository:
>
> ```console
> $ git clone https://github.com/223MapAction/map-action-ai-service.git
> ```
>
> 2. Change to the project directory:
>
> ```console
> $ cd map-action-ai-service
> ```
>
> 3. Build and start the Docker containers:
>
> ```console
> $ cp .cv_deploy.env.example .cv_deploy.env
> $ docker compose -f docker-compose.local.yaml up --build
> ```

### Usage

<h4>Access the Application</h4>

> Once the containers are up and running, access the application at:
>
> ```console
> http://localhost:8001
> ```

### Tests

> Run the test suite using the command below:
>
> ```console
> $ docker compose -f _ci_pipeline.yml up --build
> ```
