# Daily AI Job Shortlister Agent

Automated daily job-hunting agent that checks public ATS boards (Greenhouse & Lever) for AI, Machine Learning, and Data Science roles in India, ranks them using Gemini, and sends a morning digest to Telegram.

## Project Structure
- `job_agent.py` — Fetches open roles, filters by role & location keywords, ranks via Gemini, and sends Telegram alerts.
- `.github/workflows/daily_jobs.yml` — Runs the agent daily at 08:30 AM IST (`03:00 UTC`) and commits updated `seen_jobs.json`.
- `seen_jobs.json` — Tracks already-alerted job IDs to avoid duplicate notifications.
- `requirements.txt` — Python dependencies (`requests`, `google-genai`).

## Quick Setup
1. **Create a Telegram Bot:** Message `@BotFather` on Telegram (`/newbot`), save your bot token, send a message to your bot, and get your `chat_id` from `https://api.telegram.org/bot<TOKEN>/getUpdates`.
2. **Get a Free Personal Gemini API Key:** Sign in with your personal Gmail at Google AI Studio (`aistudio.google.com`) and generate an API key (optional; falls back to keyword alerts if omitted).
3. **Upload to a Private GitHub Repository:** Push all files in this folder (including the hidden `.github/workflows/daily_jobs.yml` file) to your GitHub repo.
4. **Add Repository Secrets:** Go to **Settings → Secrets and variables → Actions** and add:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
   - `GEMINI_API_KEY`
5. **Run Manually:** Open the **Actions** tab → **Daily AI Job Shortlister** → **Run workflow** to test immediately.
