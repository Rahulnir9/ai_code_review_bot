import hmac, hashlib, os, json
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException, Header
from app.github import get_pr_diff

load_dotenv()
WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET", "")

app = FastAPI()

def verify_signature(payload: bytes, signature: str) -> bool:
    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)

@app.get("/")
def root():
    return {"message": "Bot is alive!"}

@app.post("/webhook")
async def webhook(
    request: Request,
    x_hub_signature_256: str = Header(None),
    x_github_event: str = Header(None),
):
    payload = await request.body()

    if not verify_signature(payload, x_hub_signature_256 or ""):
        raise HTTPException(status_code=401, detail="Invalid signature")

    if x_github_event != "pull_request":
        return {"status": "ignored", "reason": "not a pull_request event"}

    data = json.loads(payload)
    action = data.get("action")

    if action not in ("opened", "synchronize"):
        return {"status": "ignored", "reason": f"action was {action}"}

    pr        = data["pull_request"]
    repo      = data["repository"]["full_name"]
    pr_number = pr["number"]
    pr_title  = pr["title"]
    pr_body   = pr.get("body") or "No description provided"

    print(f"Fetching diff for PR #{pr_number} in {repo}...")
    diff = await get_pr_diff(repo, pr_number)

    print(f"Got diff! Length: {len(diff)} characters")
    print(diff[:500])

    return {
        "status": "diff fetched",
        "pr_number": pr_number,
        "pr_title": pr_title,
        "diff_length": len(diff)
    }