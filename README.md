# Learn Anything

A universal Anki spaced-repetition and concept mastery skill set for AI assistants and agentic IDEs (Gemini, Claude, Cursor, Antigravity).

It ingests textbooks and notes from Google Drive, the web, or local files, teaches concepts with a toggleable **Academic Deep-Dive Mode**, persists flashcard decks and review queues before quizzing begins, and schedules reviews with a **5-Mode Reminder & Exam-Date Engine**.

## Included Skills

Located in both `skills/` and `.agents/skills/`:

- **`learn-anything`** — End-to-end orchestrator tying together ingestion, teaching, persistence, and review.
- **`concept-material-curator`** — Reads Drive, web, or local materials, teaches concepts (with optional 4-part Deep-Dive Mode), and synthesizes atomic flashcards.
- **`universal-anki-manager`** — Manages SM-2 and Exam-Horizon scheduling, `.apkg` imports, pre-review persistence, and 5-Mode reminders (`none`, `easy`, `medium`, `hard`, `exam`).
- **`live-concept-tutor`** — Stages `Today_Queue.md` into context for Socratic and Feynman active-recall drills over voice or text.
- **`academic-deep-dive`** — Toggleable 4-part academic explanation framework (*Foundational Context*, *Competing Perspectives & Edge Cases*, *Broader Ecosystem*, *Further Reading*).

## Quick Start

1. **Install dependencies** (needed only for `.apkg` Zstandard unpacking):
   ```bash
   pip install -r requirements.txt
   ```

2. **Load into your AI tool**:
   - **Antigravity / Cursor / Claude / Gemini CLI**: Clone this repo and open it in your workspace (`.agents/skills/`, `GEMINI.md`, `CLAUDE.md`, and `.cursorrules` are preconfigured).
   - **Cloud AI Skill Libraries**: Import the `SKILL.md` files from `skills/<skill-name>/`.

## CLI Scripts (`scripts/`)

| Script | Purpose |
| --- | --- |
| `create_deck.py` | Create and persist atomic flashcards before a review session |
| `import_apkg.py` | Unpack and import Anki `.apkg` decks (SQLite & Zstd `anki21b`) |
| `deep_dive_mode.py` | Toggle Academic Deep-Dive Mode (`on`, `off`, `status`) |
| `reminder_mode.py` | Configure 5-Mode reminders (`none`, `easy`, `medium`, `hard`, `exam`) |
| `stage_queue.py` | Build and stage `Today_Queue.md` for live voice or text review |
| `update_sm2.py` | Recalculate intervals post-session using SM-2 or Exam-Date math |
| `notify.py` | Dispatch local OS review reminders |

## Example Workflow

```bash
python3 scripts/deep_dive_mode.py --subject "Neuroscience" --mode on
python3 scripts/reminder_mode.py --subject "Neuroscience" --mode exam --exam-date "2026-12-30"
python3 scripts/stage_queue.py --subject "Neuroscience" --max-cards 20
python3 scripts/update_sm2.py "1001:3,1002:4" --subject "Neuroscience"
```
