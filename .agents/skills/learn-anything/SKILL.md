---
name: learn-anything
description: Universal Anki & Mastery Learning Orchestrator for any academic subject, textbook, or web source. References textbooks from Google Drive, local project folders, or the web; teaches concepts with a toggleable Academic Deep-Dive Mode (ON/OFF); persists all Anki registries and pre-review queues to Drive/disk BEFORE review; asks for or applies a 5-Mode Reminder & Exam-Date Scheduling Toggle (None, Easy, Medium, Hard, Exam Date Deadline); and runs Socratic live voice tutoring. Use when the user wants to learn from a textbook/web source, create decks, set exam-date reminders, or review concepts.
---
# Learn Anything (Universal Anki & Concept Mastery Orchestrator)

End-to-end learning orchestrator that ingests textbooks from Google Drive, the web, or local files; teaches concepts with a toggleable **Academic Deep-Dive Mode**; persists all Anki card registries and review queues to Drive/disk **before** any review starts; and schedules intervals and reminders using a **5-Mode Reminder & Exam-Target Engine**.

## When to Use

- User asks to reference a textbook or material from Google Drive, a web URL/source, or a local folder, teach concepts, and then review.
- User wants to toggle **Deep-Dive Mode (`ON` / `OFF`)** or **5-Mode Reminder Intensity (`None`, `Easy`, `Medium`, `Hard`, `Exam Date`)**.
- User has an upcoming exam date and needs intervals compressed and reminders scheduled to peak memory right before the exam.
- User uploads an `.apkg` deck or asks to run a live voice review session.

## Steps

### 1. Environment, Deep-Dive, and 5-Mode Reminder Configuration

Check or initialize `02_Concept_Notes/study_config.json` in Google Drive (`Mastery Learning - [Subject]/`) or local disk (`./mastery_learning/[Subject]/`):

- **Storage Target**:
  - Cloud Mode (Google Drive): Root folder `Mastery Learning - [Subject]`.
  - Local / Agentic IDE Mode (Antigravity, Cursor, VS Code): `./mastery_learning/[Subject]/`.
- **Deep-Dive Mode Toggle (`ON` | `OFF`)**:
  - `ON`: Full 4-part `academic-deep-dive` breakdown (1. Foundational Context, 2. Competing Perspectives & Edge Cases, 3. Broader Ecosystem, 4. Further Reading).
  - `OFF`: High-yield concise synthesis.
- **5-Mode Reminder & Interval Pacing Toggle** (Ask the user which mode they want for the deck or specific cards if not yet set):
  1. **Mode 1 — `none` (No Reminders)**: Silent mode. Intervals are tracked in Drive/disk, but zero push notifications, tasks, or calendar alerts are created.
  2. **Mode 2 — `easy` (Relaxed / Long-Term Maintenance)**: Target ~80-85% retention. Interval multiplier `1.3x` (wider spacing), reminders only when >= 15 cards are due (checked every 2-3 days).
  3. **Mode 3 — `medium` (Standard Anki Default)**: Target ~90% retention. Standard SM-2 intervals (`1.0x` multiplier), daily review reminder at the user's study time.
  4. **Mode 4 — `hard` (Intensive / High-Retention)**: Target ~95%+ retention. Compressed intervals (`0.7x` multiplier, max interval cap 14 days), twice-daily check-ins (morning & evening) + extra drill reminders for cards rated `Again` or `Hard`.
  5. **Mode 5 — `exam` (Specific Exam-Date Peak Memory)**: User provides an `exam_date` (`YYYY-MM-DD`). Calculates `days_remaining = (exam_date - today).days` and dynamically compresses intervals so every card is seen multiple times and hits a final consolidated review on `exam_date - 1` (the day before the exam) to peak recall on exam day.

### 2. Multi-Source Textbook Ingestion & Concept Teaching (`concept-material-curator`)

When the user asks to refer to a textbook/material (in Google Drive, on the web, or local disk) and teach concepts:

- Locate and read the source material (via Drive search/read, web search/browse, or local file read).
- Teach the concepts according to the active **Deep-Dive Mode** (`ON` = 4-part academic deep dive; `OFF` = high-yield summary).
- Persist the concept guide into `02_Concept_Notes/[Topic_Name].md` in Google Drive (or local disk).

### 3. Mandatory Pre-Review Drive Persistence & Reminder Prompt (`universal-anki-manager`)

**CRITICAL RULE — Store to Drive/Disk BEFORE Starting Any Review**:
Whenever transitioning from teaching to reviewing (or when starting any review session):

1. **Synthesize & Save Cards First**: Convert the taught concepts into atomic flashcards (`Mechanism`, `Cloze`, `Contrast`, `Edge Case`, `Feynman`) and write/update `03_Review_Logs/Master_Deck_Registry.csv` and `03_Review_Logs/Master_Deck_Summary.md` in Google Drive (or local folder).
2. **Generate & Save `Today_Queue.md` in Drive First**: Assemble the active review batch and save `03_Review_Logs/Today_Queue.md` in Google Drive **before** asking the first review question.
3. **Confirm Reminder Mode**: Ask the user (or apply their stated preference) which of the **5 Reminder Modes** (`1: No Reminders`, `2: Easy`, `3: Medium`, `4: Hard`, or `5: Exam Date [YYYY-MM-DD]`) to attach to this deck/card batch, and persist it in `02_Concept_Notes/study_config.json`.

### 4. Pre-Live Context Staging & Interactive Review (`live-concept-tutor`)

- Print the staged cards from `Today_Queue.md` directly into the chat transcript (with Question, Target Explanation, Source Citation, Socratic Follow-up, Deep-Dive state, and active Reminder Mode).
- Conduct the interactive review (in text or via Gemini Live / ChatGPT Voice / Claude / Antigravity Live Audio) using active recall, Feynman explanations, and edge-case probing.

### 5. Post-Review SM-2 / Exam-Target Sync & Notification Dispatch

- Calculate each card's next interval using the active **Reminder Mode** (applying the `easy` `1.3x`, `medium` `1.0x`, `hard` `0.7x`, or `exam` backward-horizon compression formula).
- Update `03_Review_Logs/Master_Deck_Registry.csv` and `03_Review_Logs/Review_History_Log.csv` in Google Drive (or local disk).
- If Reminder Mode is `2` (`easy`), `3` (`medium`), `4` (`hard`), or `5` (`exam`), dispatch notifications across the 4-tier engine (Native AI Schedules -> Google Tasks -> `review_schedule.ics` -> Local OS `notify.py`). If Mode is `1` (`none`), skip all notifications.
