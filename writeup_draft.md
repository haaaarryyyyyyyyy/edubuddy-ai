# EduBuddy AI — Multi-Agent English Tutor for Underserved Students

*Subtitle: A multi-agent AI tutor that brings a free, patient English teacher to students who have never had one.*

## The problem

Across rural and low-income areas in Vietnam, students rarely have access to an English tutor.
Textbooks explain grammar rules, but they cannot correct a student's specific mistake, quiz them
on the vocabulary they personally struggle with, or hold a live conversation to build speaking
confidence. This gap widens the education divide between students who can afford private tutoring
and those who cannot.

## Why agents

A single large prompt could technically answer grammar questions, generate quizzes, and chat —
but it would do all three poorly, because each task needs a different persona, tone, and output
format. Splitting responsibilities into specialized agents lets each one excel at exactly one job,
makes quality easier to control, and makes the system easy to extend (e.g. adding a pronunciation
coach agent later) without touching existing logic.

## The solution: EduBuddy AI

EduBuddy AI is a multi-agent system built with the Google Gemini API:

- **Orchestrator Agent** — classifies the student's message into one of three intents and routes
  it to the right specialist.
- **Grammar Tutor Agent** — finds grammar mistakes, explains them in simple Vietnamese, and gives
  the corrected sentence plus a practice example.
- **Vocab Quiz Agent** — generates multiple-choice vocabulary questions and grades the student's
  answers with explanations.
- **Conversation Agent** — chats in simple English with a Vietnamese translation alongside, and
  naturally models correct grammar without shaming the student.
- **Safety Guardrail Agent** — every draft reply passes through a content-safety check before it
  reaches the student, since the audience includes minors.

All of this is wrapped in a simple Gradio chat interface, deployed publicly on Hugging Face
Spaces so anyone can try it without logging in.

## Architecture

```
Student
   |
   v
Orchestrator Agent (intent classification)
   |
   |--> Grammar Tutor Agent
   |--> Vocab Quiz Agent
   |--> Conversation Agent
   |
   v
Safety Guardrail Agent
   |
   v
Reply shown to student + progress log
```

## How it was built

The system is implemented in Python using the `google-generativeai` SDK (`gemini-2.0-flash`) and
`gradio` for the interface. Each agent is a separate function with its own carefully scoped system
prompt, keeping responsibilities cleanly separated. The orchestrator performs a lightweight
classification call before delegating, and the guardrail agent runs a structured JSON safety check
on every draft reply, only forwarding content marked safe. The full source code, including inline
comments explaining each design decision, is available in the linked GitHub repository.

## Try it

- Live demo: *[dán link Hugging Face Spaces của bạn ở đây]*
- Source code: *[dán link GitHub repo ở đây]*
- Video walkthrough: *[dán link YouTube ở đây]*

## Limitations and future work

The progress log currently lives in memory and resets on restart; a production version would
persist it to a database so teachers could track student growth over time. The safety guardrail
currently uses Gemini itself for moderation — a dedicated content-safety API could add another
layer of reliability. A pronunciation-practice agent using speech-to-text is a natural next step.
