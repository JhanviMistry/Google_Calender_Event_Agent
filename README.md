# 📅 Google Calendar AI Agent (ADK)

A local AI scheduling assistant built with **Google Agent Development Kit (ADK)** and the **Google Calendar API** that lets you manage your Google Calendar using natural language. It runs locally on your machine (`127.0.0.1`) with a **Gradio** chatbot interface (plus an optional CLI) so your OAuth tokens, calendar data, and attendee emails stay off public servers.

---

## ✨ Features

- 📅 **Create events** from natural-language dates, times, and durations
- 🔄 **Update existing events** (only changed fields via `patch`, with optional attendee notifications)
- ❌ **Delete calendar events** with confirmation guidance
- 🔍 **Search and list upcoming events** with local timezone formatting and event IDs
- 🤖 **Suggest available meeting times** using Google Calendar `freebusy` queries
- 🔁 **Recurring meetings support** converted to `RRULE` strings
- 👥 **Add and manage attendees**
- 🌍 **Automatic local timezone detection** (`tzlocal` + `zoneinfo`)
- 💬 **Local browser chatbot UI** (`chat_ui.py`) and terminal runner (`cli.py`)

---

## 🛠 Tech Stack

- **Python** (3.12+ recommended)
- **Google Agent Development Kit (ADK)** (`google-adk`)
- **Google GenAI SDK** (`google-genai`)
- **Google Calendar API** (`google-api-python-client`, `google-auth`, `google-auth-oauthlib`)
- **Gradio** (local `127.0.0.1` chat interface)
- **Date & Recurrence Parsing** (`dateparser`, `python-dateutil`, `tzlocal`)
- **Environment Management** (`python-dotenv`)

---

## 🚀 Example Commands

```text
List my upcoming events for this week
Find free time for a 30-minute meeting tomorrow afternoon
Schedule a meeting tomorrow at 2 PM for 1 hour called Project Sync
Create a weekly standup every Monday at 9:30 AM for 4 weeks
Move my meeting with Alex to Friday at 4 PM
Delete my meeting tomorrow
```

---

## 📸 Screenshots

Place your screenshots in an `assets/` folder in the repo root using these filenames (or update the paths below to match yours).

### Home & Quick Prompts
![Chatbot Home](Screenshorts/Prompt_to_schedule_event.png)

### Listing Events & Checking Availability
![Events and Availability](Screenshorts/No_Events.png)

### Scheduling & Confirmation Flow
![Before Event](Screenshorts/Calendar_before_event.png)
![After Event](Screenshorts/Calendar_after_event.png)

> **Privacy tip:** Blur or avoid personal emails, meeting links, and credential files in screenshots.

---

## ⚙️ Setup & Local Usage

### 1. Clone and enter the repository

```bash
git clone [https://github.com/JhanviMistry/Google_Calender_Event_Agent.git](https://github.com/JhanviMistry/Google_Calender_Event_Agent.git)
cd Google_Calender_Event_Agent
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Gemini API Key (`.env`)

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Configure Google Calendar OAuth (`credentials.json`)

1. In **Google Cloud Console**, enable the **Google Calendar API**.
2. Under **Google Auth Platform**, configure branding/support email, add the `https://www.googleapis.com/auth/calendar` scope, and (for External apps in Testing mode) add your Google account under **Test users**.
3. Create a **Desktop app** OAuth client ID, download the JSON, rename it to `credentials.json`, and place it in the project root.

### 5. Verify your local environment

```bash
python check_env.py
```

### 6. Run the chatbot (local-only)

```bash
python chat_ui.py
```

Open `http://127.0.0.1:7860` (`share=False`). On your first calendar query, complete the browser OAuth consent flow to generate `token.json` locally.

To run the terminal interface instead:

```bash
python cli.py
```

---

## 📂 Project Structure

```text
Google_Calender_Event_Agent/
├── .gitignore
├── .env                  # Local Gemini API key (not committed)
├── credentials.json        # Desktop OAuth client secret (not committed)
├── token.json              # Generated OAuth token (not committed)
├── assets/                 # Chatbot screenshots for README
├── requirements.txt
├── check_env.py
├── datetime_parser.py
├── recurrence_parser.py
├── calendar_tools.py
├── agent.py
├── cli.py
├── chat_ui.py
└── README.md
```

---

## 🔐 Security Notes

- Keep `.env`, `credentials.json`, and `token.json` in `.gitignore` and never commit them to GitHub.
- If your Google Auth Platform consent screen is in **Testing** mode, OAuth tokens can expire periodically and require re-authentication.
- Double-check attendee lists before sending updates (`send_updates="all"`).

---

## 🙏 Credits & Notes

- Inspired by the Google Cloud Medium tutorial *Build Your Own AI Google Calendar Assistant with Agent Development Kit*.
- Hardened for local ADK execution with modular parsers/tools, async `Runner.run_async` handling, `127.0.0.1` Gradio chat UI compatibility guards, and Google Calendar API bug fixes.

---

## 👩‍💻 Author

**Jhanvi Mistry**