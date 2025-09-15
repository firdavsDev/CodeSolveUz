# CodeSolveUz 

This is the backend service for CodeSolveUz, a platform for executing code snippets in various programming languages. The service is built using FastAPI and Celery, and it runs code in isolated Docker containers for security.


## Features
- Execute code snippets in Python, JavaScript, and C++.
- Isolated execution environment using Docker.
- Asynchronous task processing with Celery and Redis.

## Requirements
- Docker
- Python 3.8+
- Redis (for Celery backend)
- Celery
- FastAPI
- Uvicorn
- Pydantic


## Setup Instructions
1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/CodeSolveUz.git
   cd CodeSolveUz
   ```
2. Create a virtual environment:
   ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```
3. Install the required packages:
    ```bash
    pip install -r requirements.txt
    ```

4. Create sandbox user and set permissions:
    ```bash
    sudo useradd -m sandbox
    sudo chown sandbox:sandbox /path/to/sandbox/directory
    sudo chmod 700 /path/to/sandbox/directory
    ```

    ```bash
    docker build -t my-python-sandbox .
    ``` 
5. Start docker compose to run Redis and Celery worker:
   ```bash
   docker-compose up -d
   ```
6. Start the FastAPI server:
   ```bash
   uvicorn main:app --host
    --port 8000
    ```
## Configuration
- Update the `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` in `tasks.py` if your Redis server is running on a different host or port.