# Universal Anki & Concept Mastery Framework (Deep-Dive + 5-Mode Exam Scheduler)

This repository is an intelligent, general-purpose learning and spaced-repetition framework for mastering **any academic subject, textbook (from Google Drive, web, or local files), research paper, or technical domain**.

## Core Architectural Rules

1. **Multi-Source Textbook & Web Ingestion**:
   - Refer to any textbook, PDF, or material in Google Drive (`Mastery Learning - [Subject]/`), on the web (via search/browse), or in local project folders (`./mastery_learning/[Subject]/02_Concept_Notes/`).
2. **Mandatory Pre-Review Persistence in Drive / Local Disk**:
   - **CRITICAL**: Whenever the user asks to learn/teach from a textbook and then review, ALWAYS save the synthesized atomic flashcards to `03_Review_Logs/Master_Deck_Registry.csv` AND write `03_Review_Logs/Today_Queue.md` in Google Drive (or local disk) **BEFORE** starting the review quiz.
3. **Toggleable Academic Deep-Dive Mode (`ON` / `OFF`)**:
   - Controlled via `scripts/deep_dive_mode.py` (`--mode on|off|status`).
   - When `ON`, every concept explanation uses the 4-part `academic-deep-dive` structure (1. Foundational Context, 2. Competing Perspectives & Edge Cases, 3. Broader Ecosystem, 4. Further Reading).
4. **5-Mode Reminder & Exam-Date Peak-Memory Toggle**:
   - Controlled via `scripts/reminder_mode.py` (`--mode none|easy|medium|hard|exam --exam-date YYYY-MM-DD`).
   - Can be applied to an entire deck or specific cards (`--cards "id1,id2"`):
     - **Mode 1 (`none`)**: Silent tracking in Drive/disk; zero notifications emitted.
     - **Mode 2 (`easy`)**: `1.3x` wider intervals; low-frequency notifications (every 2-3 days or >=15 due cards).
     - **Mode 3 (`medium`)**: `1.0x` standard Anki SM-2 intervals; once-daily notifications.
     - **Mode 4 (`hard`)**: `0.7x` compressed intervals (14-day max cap); twice-daily notifications.
     - **Mode 5 (`exam`)**: Specific Exam-Date Peak-Memory Scheduler. Calculates `days_remaining = (exam_date - today).days` and dynamically compresses intervals across multiple passes (`20% -> 35% -> Exam Eve`) so memory peaks on `exam_date - 1`.

## CLI Toolchain (`./scripts/`)

- **Configure 5-Mode Reminder & Exam Date (`none` | `easy` | `medium` | `hard` | `exam`)**:
  ```bash
  python3 scripts/reminder_mode.py --subject "Neuroscience" --mode exam --exam-date "2026-12-01"
  ```
- **Toggle Academic Deep-Dive Mode (`on` | `off` | `status`)**:
  ```bash
  python3 scripts/deep_dive_mode.py --subject "Neuroscience" --mode on
  ```
- **Persist Atomic Concept Cards Before Review**:
  ```bash
  python3 scripts/create_deck.py --subject "Neuroscience" --deck "Chapter 7" --front "Question" --back "Explanation" --card-type "Mechanism" --source "Kandel Ch. 7"
  ```
- **Stage Today's Queue into Context Before Review**:
  ```bash
  python3 scripts/stage_queue.py --subject "Neuroscience" --max-cards 20
  ```
- **Update Intervals Post-Session (5-Mode & Exam-Horizon Aware)**:
  ```bash
  python3 scripts/update_sm2.py "1001:3,1002:4" --subject "Neuroscience"
  ```
- **Trigger 5-Mode Desktop Notification**:
  ```bash
  python3 scripts/notify.py --subject "Neuroscience"
  ```
