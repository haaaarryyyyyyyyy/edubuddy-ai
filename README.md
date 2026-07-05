# EduBuddy AI — Multi-Agent English Tutor for Underserved Students

> Submission for the **Kaggle x Google — 5-Day AI Agents Intensive Capstone Project**
> Track: **Agents for Good** (education / social impact)

## 1. The problem

Students in rural and low-income areas of Vietnam rarely have access to a private English
tutor. Textbooks can teach rules, but they cannot correct a student's specific mistake, quiz
them on the vocabulary they personally struggle with, or hold a live conversation to build
speaking confidence. This gap widens the education divide between students who can afford
tutoring and those who cannot.

## 2. The solution

**EduBuddy AI** is a free, browser-based **multi-agent system** that acts as a miniature
one-on-one English class:

- An **Orchestrator Agent** reads each student message and routes it to the right specialist
- Three **specialist agents**: Grammar Tutor, Vocab Quiz, and Conversation Partner
- A **Safety Guardrail Agent** that inspects every reply before it is shown — essential
  because the users are children and students

Why agents instead of one big prompt? Correcting grammar, generating quizzes, and holding
conversations each require a different persona, tone, and output format. Splitting them into
specialized agents lets each one excel at exactly one job, makes quality easier to control,
and makes the system easy to extend (e.g. a pronunciation coach agent) without breaking
existing behavior.

Note: the app's user interface is intentionally in Vietnamese, since the target users are
Vietnamese students. This documentation and the demo video are in English.

## 3. Architecture

```
Student
   │
   ▼
Orchestrator Agent  (intent classification: grammar / quiz / conversation)
   │
   ├──▶ Grammar Tutor Agent   (finds mistakes, explains simply)
   ├──▶ Vocab Quiz Agent      (generates and grades questions)
   └──▶ Conversation Agent    (bilingual conversation practice)
   │
   ▼
Safety Guardrail Agent  (blocks inappropriate content before display)
   │
   ▼
Reply shown to student + progress log
```

Everything is wrapped in a **Gradio** chat interface, powered by the **Google Gemini API**
(`gemini-2.5-flash` by default, configurable via the `GEMINI_MODEL` environment variable).

## 4. Course concepts applied (capstone requirements)

| Concept | How it is applied |
|---|---|
| Multi-agent system | 4 independent agents; the orchestrator routes based on intent classification |
| Security / guardrails | The Safety Guardrail Agent checks every output before it reaches the student |
| Deployability | Deployed publicly on Hugging Face Spaces, no login required |

## 5. Run locally

```bash
git clone https://github.com/haaaarryyyyyyyyy/edubuddy-ai.git
cd edubuddy-ai
pip install -r requirements.txt
```

Get a free API key at https://aistudio.google.com/apikey, then set it as an environment
variable (never hard-code it):

```bash
# Linux / macOS / Git Bash
export GEMINI_API_KEY="your_api_key_here"

# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"
```

Then run:

```bash
python app.py
```

Open the `http://127.0.0.1:7860` link shown in the terminal.

## 6. Public deployment (Hugging Face Spaces — free, no login needed for visitors)

1. Create an account at https://huggingface.co
2. Go to **New Space** → choose the **Gradio** SDK → name it (e.g. `edubuddy-ai`)
3. Upload `app.py` and `requirements.txt`
4. In **Settings → Variables and secrets**, add a secret named `GEMINI_API_KEY` with your key
   (⚠️ NEVER hard-code the API key in `app.py`)
5. The Space builds automatically and gives you a public URL:
   `https://huggingface.co/spaces/<username>/edubuddy-ai`

## 7. Current limitations & future work

- The progress log is in-memory and resets on restart — a production version would persist it
  to Firestore/SQLite so teachers could track student growth over time
- The guardrail currently uses Gemini itself for moderation — a dedicated content-safety API
  would add another layer of reliability
- A pronunciation-practice agent (speech-to-text) is a natural next step