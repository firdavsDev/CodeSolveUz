import os
import tempfile

import docker
from storage import results_store


def submission_utils(submission_id, language, code, input_data):

    # Use a temp directory inside the project for Docker volume mounting
    base_tmp = os.path.abspath(os.path.join(os.path.dirname(__file__), "tmp"))
    os.makedirs(base_tmp, exist_ok=True)
    temp_dir = tempfile.mkdtemp(dir=base_tmp)
    file_path = os.path.join(temp_dir, f"main.{get_extension(language)}")
    print(f"[DEBUG] Temp dir: {temp_dir}")
    print(f"[DEBUG] File path: {file_path}")
    with open(file_path, "w") as f:
        f.write(code)

    # Check if file exists
    if not os.path.exists(file_path):
        print(f"[ERROR] Code file was not created: {file_path}")
        result = {
            "stdout": "",
            "stderr": f"File not found: {file_path}",
            "status": "failed",
        }
        print(f"[{submission_id}] Result: ", result)
        return

    container = None
    result = {"stdout": "", "stderr": "", "status": "Error"}

    try:
        client = docker.from_env()  # <-- Add this line
        container = client.containers.run(
            image=get_docker_image(language),
            command=get_run_command(language),
            volumes={temp_dir: {"bind": "/workspace", "mode": "rw"}},
            working_dir="/workspace",
            network_disabled=True,
            detach=True,
            stdin_open=True,
            mem_limit="128m",
            cpu_period=100000,
            cpu_quota=50000,  # 0.5 CPU
        )

        if input_data:
            container.exec_run(cmd=f"bash -c 'echo \"{input_data}\" > input.txt'")

        logs = container.logs(stream=True)
        output_lines = []
        for line in logs:
            output_lines.append(line.decode())
        result["stdout"] = "".join(output_lines)

        # Check for error in output
        if (
            "No such file or directory" in result["stdout"]
            or "Traceback" in result["stdout"]
            or "Error" in result["stdout"]
        ):
            result["status"] = "failed"
        else:
            result["status"] = "success"

    except Exception as e:
        result["stderr"] = str(e)
        result["status"] = "failed"

    finally:
        if container:
            container.remove(force=True)
        results_store[submission_id] = result

    print(f"[{submission_id}] Result: ", result)


def get_extension(language):
    return {"python": "py", "cpp": "cpp", "java": "java"}.get(language, "txt")


def get_docker_image(language):
    return {
        "python": "python:3.11-slim",
        "cpp": "gcc:latest",
        "java": "openjdk:17-slim",
    }[language]


def get_run_command(language):
    if language == "python":
        return "python3 main.py"
    elif language == "cpp":
        return "bash -c 'g++ main.cpp -o main && ./main'"
    elif language == "java":
        return "bash -c 'javac Main.java && java Main'"
