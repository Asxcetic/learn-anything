---
name: universal-anki-manager
description: Manage, schedule, and edit Anki flashcard decks for any academic subject in Google Drive or local IDE project folders (`./mastery_learning/`). Always persists Anki deck registries and review queues to Drive/disk BEFORE review starts. Features a 5-Mode Reminder & Interval Pacing Engine (1: No Reminders, 2: Easy, 3: Medium, 4: Hard, 5: Specific Exam Date Peak-Memory Scheduler) across 4 notification tiers. Use when managing concept decks, setting exam-date schedules, importing .apkg files, or updating review intervals.
---
# Universal Anki Manager

General-purpose spaced repetition and exam-deadline scheduling engine that persists flashcard registries in Google Drive or local project directories **before** review starts, runs adaptive SM-2 & Exam-Horizon interval math, and manages a **5-Mode Reminder Toggle**.

## When to Use

- User transitions from learning/teaching a textbook or web concept into reviewing and needs the Anki data saved to Drive/disk before review begins.
- User wants to configure or toggle the **5 Reminder & Pacing Modes** (`none`, `easy`, `medium`, `hard`, or `exam` with a target exam date) for a deck or specific cards.
- User imports an `.apkg` archive or adds synthesized textbook cards.
- User finishes a review session and needs intervals, exam countdown schedules, and notifications updated.

## Steps

### 1. Mandatory Pre-Review Persistence in Google Drive / Local Disk

Before any review drill starts (whether from newly taught textbook concepts or an existing deck):

1. Ensure the workspace exists in Google Drive (`Mastery Learning - [Subject]/`) or local disk (`./mastery_learning/[Subject]/`) with subfolders:
   - `01_Anki_Decks/`
   - `02_Concept_Notes/` (contains `study_config.json` and concept guides)
   - `03_Review_Logs/` (contains `Master_Deck_Registry.csv`, `Master_Deck_Summary.md`, `Today_Queue.md`, `Review_History_Log.csv`, and `review_schedule.ics`)
   - `04_Socratic_Live_Notes/`
2. Write or update all new/existing cards in `03_Review_Logs/Master_Deck_Registry.csv` with columns:
   `card_id,deck_name,card_type,status,front,back,source_ref,reminder_mode,exam_date,interval_days,ease_factor,repetitions,lapses,next_review_date`
3. Assemble and save `03_Review_Logs/Today_Queue.md` in Google Drive (or local disk) **before** presenting the first review question.

### 2. The 5-Mode Reminder & Interval Pacing Toggle

Ask the user (or read from `02_Concept_Notes/study_config.json` / card overrides) which of the **5 Reminder Modes** applies to the deck or specific cards:

- **Mode 1 — `none` (No Reminders)**:
  - Intervals and review dates are calculated and saved in `Master_Deck_Registry.csv`, but **zero** notifications, Google Tasks, AI schedules, or `.ics` alarms are emitted.
- **Mode 2 — `easy` (Relaxed / Long-Term Maintenance — ~82% Retention Target)**:
  - Interval Multiplier: `1.30x` (wider intervals: e.g., `1d -> 4d -> 10d -> 26d`).
  - Notification Cadence: Low-frequency reminders (every 2–3 days or only when `due_cards >= 15`).
- **Mode 3 — `medium` (Standard Anki SM-2 — ~90% Retention Target)**:
  - Interval Multiplier: `1.00x` (standard SM-2: `1d -> 3d -> 7d -> 18d`).
  - Notification Cadence: Once-daily review reminder at the user's preferred study time whenever cards are due.
- **Mode 4 — `hard` (Intensive / High-Retention — ~95%+ Retention Target)**:
  - Interval Multiplier: `0.70x` with a maximum interval cap of `14 days` (frequent reinforcement: `1d -> 2d -> 4d -> 7d -> 12d`).
  - Notification Cadence: Twice-daily reminders (Morning & Evening) plus same-day follow-up alerts for any card rated `Again (1)` or `Hard (2)`.
- **Mode 5 — `exam` (Specific Exam-Date Peak-Memory Scheduler)**:
  - Requires `exam_date` (`YYYY-MM-DD`).
  - Let `D = max(1, (exam_date - today).days)` be the days remaining until the exam.
  - **Backward-Horizon Peak-Memory Algorithm**:
    - Guarantees every unmastered or target card achieves at least `3` spaced passes before `exam_date`, culminating in a final consolidation review on `exam_date - 1` (the day before the exam):
      - If `rating == 1 (Again)`: `new_ivl = 1` day.
      - If `rating == 2 (Hard)`: `new_ivl = max(1, min(int(D * 0.20), 2))` days.
      - If `rating == 3 (Good)`:
        - Pass 1 (`reps == 0`): `new_ivl = max(1, int(round(D * 0.20)))`
        - Pass 2 (`reps == 1`): `new_ivl = max(1, int(round(D * 0.35)))`
        - Pass 3+ (`reps >= 2`): `new_ivl = max(1, D - 1)` (lands directly on the day before the exam for peak recall).
      - If `rating == 4 (Easy)`:
        - Pass 1 (`reps == 0`): `new_ivl = max(1, int(round(D * 0.40)))`
        - Pass 2+ (`reps >= 1`): `new_ivl = max(1, D - 1)` (schedules final pre-exam check on `exam_date - 1`).
    - Never schedules a pre-exam review past `exam_date - 1` while `today < exam_date`.
  - Notification Cadence: Creates an explicit **Exam Countdown Schedule** with milestone alerts at each calculated review wave plus a final **"Eve-of-Exam Peak Recall Review"** 24 hours before the exam.

### 3. Executing the 4-Tier Notification Dispatch (When Mode != `none`)

Whenever Mode is `easy`, `medium`, `hard`, or `exam`:

1. **Tier 1 (Native AI Scheduled Actions)**: Schedule a Gemini Scheduled Action / ChatGPT Task matching the mode's cadence (every 2-3 days for `easy`, daily for `medium`, twice-daily for `hard`, or exact wave dates + Eve-of-Exam for `exam`).
2. **Tier 2 (Google Tasks / Calendar)**: Create Google Tasks with due dates matching the calculated review waves (e.g., `[EXAM MODE - 5 Days Left] Review 20 Cards for Neuroscience`).
3. **Tier 3 (Universal `.ics` Calendar)**: Generate `03_Review_Logs/review_schedule.ics` with `VALARM` notifications for every scheduled review wave and the Eve-of-Exam consolidation.
4. **Tier 4 (Local OS Alerts)**: Run `scripts/notify.py` in Agentic IDEs.
