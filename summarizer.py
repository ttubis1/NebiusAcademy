import os
from typing import Dict, List
from openai import OpenAI
import requests


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MAX_FILE_SIZE = 8000  
MAX_FILES = 20        

TEXT_EXTENSIONS = {".py", ".md", ".txt", ".toml", ".yaml", ".yml", ".json"}

def is_text_file(path: str) -> bool:
    return any(path.lower().endswith(ext) for ext in TEXT_EXTENSIONS)

def is_relevant_path(path: str) -> bool:
    lower = path.lower()
    if lower.startswith(("tests/", ".github/", "__pycache__/", "node_modules/")):
        return False
    return True

def fetch_relevant_files(tree: Dict, owner: str, repo: str) -> List[Dict]:
    files = []
    for item in tree.get("tree", []):
        if item["type"] != "blob":
            continue
        path = item["path"]
        if not is_relevant_path(path):
            continue
        if not is_text_file(path):
            continue
        files.append(item)
    return files[:MAX_FILES]

def download_file(owner: str, repo: str, path: str) -> str:
    raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/main/{path}"
    resp = requests.get(raw_url)
    if resp.status_code != 200:
        return ""
    content = resp.text
    return content[:MAX_FILE_SIZE]

def summarize_repository(tree: Dict, github_url: str) -> Dict:
    parts = str(github_url).rstrip("/").split("/")
    owner, repo = parts[-2], parts[-1]

    files = fetch_relevant_files(tree, owner, repo)

    file_snippets = []
    for f in files:
        content = download_file(owner, repo, f["path"])
        if content:
            file_snippets.append(f"=== FILE: {f['path']} ===\n{content}")

    files_preview = "\n\n".join(file_snippets)

    prompt = f"""
You are analyzing a GitHub repository.

Here are selected file contents (truncated for length):

{files_preview}

Respond ONLY with valid JSON in this format:

{{
  "summary": "<what the project does>",
  "technologies": ["<tech1>", "<tech2>", "..."],
  "structure": "<brief description of the project structure>"
}}

"technologies" must include frameworks, libraries, tools, and concurrency mechanisms
(e.g., FastAPI, RabbitMQ, threading, asyncio, Docker).
"""

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are an expert software project analyst."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    import json
    data = json.loads(completion.choices[0].message.content)

    return {
        "summary": data["summary"],
        "technologies": data["technologies"],
        "structure": data["structure"],
    }