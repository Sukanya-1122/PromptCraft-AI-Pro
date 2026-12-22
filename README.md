<<<<<<< HEAD
# PromptCraft AI Pro

PromptCraft AI Pro is a Streamlit application for creating, improving, saving, and managing prompts. It uses the Gemini API for AI-assisted prompt generation and SQLite for local prompt storage and version history.

## Features

- **Manual Prompt Creation:** Write and download a prompt directly.
- **Guided Prompt Builder:** Build prompts using role, task, context, tone, and output format.
- **AI Prompt Generation:** Generate an improved prompt from a short idea using Gemini.
- **AI Prompt Improver:** Convert a basic prompt into a clearer, more structured prompt.
- **Prompt Library:** Save, search, edit, download, categorize, and delete prompts.
- **Version History:** Track prompt updates, compare versions, and restore an earlier version.
- **Prompt Playground:** Generate model responses with temperature, top-p, and token controls.
- **Response Comparison:** Compare the outputs of two prompts side by side.
- **Prompt Evaluator:** Review a prompt response for relevance, clarity, completeness, and instruction following.

## Tech Stack

- Python
- Streamlit
- Google Gen AI SDK
- SQLite
- python-dotenv

## Project Structure

```text
PromptCraft-AI-Pro/
|-- app.py                  # Streamlit application and navigation
|-- config.py               # Environment-variable configuration
|-- database/
|   |-- db.py               # SQLite operations and version history
|-- utils/
|   |-- gemini_client.py    # Gemini prompt-generation integration
|-- requirements.txt        # Python dependencies
|-- .env.example            # Example environment configuration
`-- README.md
```

## Prerequisites

- Python 3.10 or newer
- A Gemini API key
- Git

## Installation

1. Clone the repository:

```powershell
git clone <your-repository-url>
cd PromptCraft-AI-Pro
```

2. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Create a local environment file:

```powershell
Copy-Item .env.example .env
```

5. Add your Gemini API key to `.env`:

```text
GEMINI_API_KEY=your_api_key_here
```

Never commit `.env`, API keys, or other secrets to GitHub.

## Run the Application

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, usually `http://localhost:8501`.

## How to Use

1. Open **Prompt Builder**.
2. Choose Manual, Guided, or AI Generator mode.
3. Create or edit a prompt and download it if needed.
4. Open **AI Prompt Improver** to improve a prompt with Gemini.
5. Save useful prompts in **Prompt Library**.
6. Edit saved prompts to create previous versions.
7. Open **Version History** to compare or restore an earlier version.

## Gemini Configuration

The application reads `GEMINI_API_KEY` from the `.env` file through `config.py`. AI-generated prompts are currently handled with the Gemini model configured in `utils/gemini_client.py`.

## Database

The SQLite database is created automatically at:

```text
database/promptcraft.db
```

The application stores:

- Prompt title
- Prompt content
- Category
- Creation and update timestamps
- Previous versions for prompt updates

The database file should generally remain local and should not contain secrets.

## Security

- Keep API keys in `.env`.
- Use `.gitignore` to prevent environment files and virtual environments from being committed.
- Rotate a key immediately if it is exposed.

## Troubleshooting

**`Gemini API key not found. Check your .env file.`**

- Confirm that `.env` exists in the project root.
- Confirm that it contains `GEMINI_API_KEY=...`.
- Restart the Streamlit application after changing `.env`.

**Database error**

- Run the application from the project directory so the database path is resolved correctly.
- Confirm that the `database` folder is writable.

## Future Improvements

- Add unit tests for database and Gemini integration functions.
- Add deployment instructions for Streamlit Community Cloud.
=======
# PromptCraft-AI-Pro
PromptCraft AI Pro is an AI-powered prompt engineering platform built using Python, Streamlit, Gemini API, and SQLite. It helps users create, improve, test, evaluate, and manage AI prompts through an interactive interface.
>>>>>>> 9c0b7b181566f84626f2dd1f475a17d299bf71e2
