import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from storage import results_store
from utils import submission_utils

app = FastAPI(
    title="Code Execution Service",
    description="A service to execute code snippets in various programming languages.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Submission(BaseModel):
    language: str
    code: str
    input_data: str = ""


@app.post("/submit/")
async def submit_code(submission: Submission):
    submission_id = str(uuid.uuid4())
    # Push to Celery for async execution
    submission_utils(
        submission_id, submission.language, submission.code, submission.input_data
    )
    return {"submission_id": submission_id, "status": "queued"}


@app.get("/result/{submission_id}")
async def get_result(submission_id: str):
    if submission_id not in results_store:
        raise HTTPException(404, "Submission not found")
    return results_store[submission_id]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
