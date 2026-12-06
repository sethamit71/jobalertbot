import os
import json
import requests
from google import genai

# --- CONFIGURATION ---
# Public Greenhouse board tokens
GREENHOUSE_BOARDS = [
    "razorpay",
    "rubrik",
    "confluent",
    "cohesity",
    "postman",
    "browserstack",
    "inmobi",
    "thoughtspot",
]

# Public Lever board slugs
LEVER_BOARDS = [
    "sprinklr",
]

ROLE_KEYWORDS = [
    "ai", "artificial intelligence", "ml", "machine learning",
    "data scien", "deep learning", "nlp", "computer vision",
    "genai", "generative ai", "llm", "agent", "research scientist"
]

LOCATION_KEYWORDS = [
    "india", "pune", "bengaluru", "bangalore", "mumbai",
    "gurugram", "gurgaon", "hyderabad", "remote"
]

YOUR_PROFILE = """
Target: AI / Machine Learning / Data Science roles in India (prefer Pune, Bengaluru, or Remote).
Highlight strong matches in Applied GenAI, LLM Agents, ML Engineering, and Data Science.
"""

SEEN_FILE = "seen_jobs.json"


def load_seen_jobs():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen_jobs(seen_set):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(seen_set)), f, indent=2)


def matches_criteria(title: str, location: str) -> bool:
    t = title.lower()
    loc = location.lower()
    role_ok = any(k in t for k in ROLE_KEYWORDS)
    loc_ok = any(l in loc for l in LOCATION_KEYWORDS)
    return role_ok and loc_ok


def fetch_greenhouse(company: str, seen: set) -> list:
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs"
    matches = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return []
        for job in resp.json().get("jobs", []):
            jid = f"gh_{company}_{job['id']}"
            title = job.get("title", "")
            loc = job.get("location", {}).get("name", "")
            if jid not in seen and matches_criteria(title, loc):
                seen.add(jid)
                matches.append({
                    "company": company.title(),
                    "title": title,
                    "location": loc,
                    "url": job.get("absolute_url", "")
                })
    except Exception as e:
        print(f"Error fetching Greenhouse {company}: {e}")
    return matches


def fetch_lever(company: str, seen: set) -> list:
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    matches = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return []
        for job in resp.json():
            jid = f"lv_{company}_{job['id']}"
            title = job.get("text", "")
            loc = job.get("categories", {}).get("location", "")
            if jid not in seen and matches_criteria(title, loc):
                seen.add(jid)
                matches.append({
                    "company": company.title(),
                    "title": title,
                    "location": loc,
                    "url": job.get("hostedUrl", "")
                })
    except Exception as e:
        print(f"Error fetching Lever {company}: {e}")
    return matches


def summarize_with_gemini(jobs: list) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        lines = ["🚀 New AI/ML Openings Found:\n"]
        for j in jobs:
            lines.append(f"• {j['company']} — {j['title']} ({j['location']})\n  {j['url']}")
        return "\n".join(lines)

    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a tech career assistant. Review these newly posted AI/ML/Data Science jobs in India and format a concise Telegram message (use clean plain text, no Markdown tables).

Candidate Profile:
{YOUR_PROFILE}

For each job:
1. Give a Match Score (1-10)
2. List Company, Role Title, Location, and Direct Link
3. Add a 1-line summary of the focus area
4. Suggest a 1-sentence tailored angle for applying

Jobs JSON:
{json.dumps(jobs, indent=2)}
"""
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        print(f"Gemini error: {e}")
        lines = ["🚀 New AI/ML Openings Found:\n"]
        for j in jobs:
            lines.append(f"• {j['company']} — {j['title']} ({j['location']})\n  {j['url']}")
        return "\n".join(lines)


def send_telegram_message(text: str):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    chunks = [text[i:i + 4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        payload = {
            "chat_id": chat_id,
            "text": chunk,
            "disable_web_page_preview": True
        }
        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()


def main():
    seen = load_seen_jobs()
    new_jobs = []

    for comp in GREENHOUSE_BOARDS:
        new_jobs.extend(fetch_greenhouse(comp, seen))

    for comp in LEVER_BOARDS:
        new_jobs.extend(fetch_lever(comp, seen))

    if not new_jobs:
        print("No new matching jobs found today.")
        return

    print(f"Found {len(new_jobs)} new jobs!")
    digest = summarize_with_gemini(new_jobs)
    send_telegram_message(digest)
    save_seen_jobs(seen)


if __name__ == "__main__":
    main()
