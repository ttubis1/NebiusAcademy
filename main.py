from fastapi import FastAPI, HTTPException
from models import SummarizeRequest, SummarizeResponse, ErrorResponse
from github_fetcher import fetch_repo_tree
from summarizer import summarize_repository


app = FastAPI(title="GitHub Repo Summarizer")

@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_repo(request: SummarizeRequest):
    try:
        tree = fetch_repo_tree(request.github_url)
        result = summarize_repository(tree, request.github_url)
        return SummarizeResponse(**result)

    except ValueError as ve:
        raise HTTPException(
            status_code=400,
            detail={"status": "error", "message": str(ve)},
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "message": str(e)},
        )