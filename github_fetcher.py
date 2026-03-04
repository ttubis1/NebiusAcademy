import requests

def fetch_repo_tree(github_url: str) -> dict:
    url = str(github_url)
    parts = url.rstrip("/").split("/")
    if len(parts) < 2:
        raise ValueError("Invalid GitHub URL")

    owner, repo = parts[-2], parts[-1]
    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    repo_resp = requests.get(api_url)
    if repo_resp.status_code != 200:
        raise ValueError(f"GitHub API error: {repo_resp.text}")

    # Get default branch
    default_branch = repo_resp.json().get("default_branch", "main")

    tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
    tree_resp = requests.get(tree_url)
    if tree_resp.status_code != 200:
        raise ValueError(f"GitHub tree API error: {tree_resp.text}")

    return tree_resp.json()