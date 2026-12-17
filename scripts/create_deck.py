#!/usr/bin/env python3
"""
Synthesizes or appends atomic flashcards from textbook concepts (Google Drive, web, or local notes)
into ./mastery_learning/<Subject>/03_Review_Logs/Master_Deck_Registry.csv BEFORE review starts.
"""
import argparse
import csv
import datetime
import json
import os
import time


FIELDNAMES = [
    "card_id", "deck_name", "card_type", "status", "front", "back",
    "source_ref", "reminder_mode", "exam_date", "interval_days", "ease_factor", "repetitions", "lapses", "next_review_date"
]


def ensure_workspace(subject: str, workspace_root: str):
    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    for sub in ["01_Anki_Decks", "02_Concept_Notes", "03_Review_Logs", "04_Socratic_Live_Notes"]:
        os.makedirs(os.path.join(subj_dir, sub), exist_ok=True)
    return subj_dir


def add_cards(subject: str, workspace_root: str, deck_name: str, cards_data: list, reminder_mode: str = "", exam_date: str = ""):
    subj_dir = ensure_workspace(subject, workspace_root)
    notes_dir = os.path.join(subj_dir, "02_Concept_Notes")
    logs_dir = os.path.join(subj_dir, "03_Review_Logs")
    registry_path = os.path.join(logs_dir, "Master_Deck_Registry.csv")
    cfg_path = os.path.join(notes_dir, "study_config.json")

    default_rmode = "medium"
    default_exam = ""
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as cf:
                cfg = json.load(cf)
                default_rmode = cfg.get("reminder_mode", "medium")
                default_exam = cfg.get("exam_date", "")
        except Exception:
            pass

    active_rmode = reminder_mode or default_rmode
    active_exam = exam_date or default_exam

    file_exists = os.path.exists(registry_path)
    today = datetime.date.today().isoformat()
    base_id = int(time.time() * 1000)

    with open(registry_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()

        for idx, c in enumerate(cards_data, 1):
            writer.writerow({
                "card_id": c.get("card_id", str(base_id + idx)),
                "deck_name": c.get("deck_name", deck_name),
                "card_type": c.get("card_type", "Mechanism"),
                "status": c.get("status", "New"),
                "front": c["front"].strip(),
                "back": c["back"].strip(),
                "source_ref": c.get("source_ref", "Textbook / Concept Note"),
                "reminder_mode": c.get("reminder_mode", active_rmode),
                "exam_date": c.get("exam_date", active_exam),
                "interval_days": c.get("interval_days", 0),
                "ease_factor": c.get("ease_factor", 2.50),
                "repetitions": c.get("repetitions", 0),
                "lapses": c.get("lapses", 0),
                "next_review_date": c.get("next_review_date", today)
            })

    print(f"[+] Pre-Review Persistence Complete: Added {len(cards_data)} atomic cards to {registry_path} (Reminder Mode: {active_rmode})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create or append atomic flashcards from textbook concepts before review.")
    parser.add_argument("--subject", required=True, help="Subject folder name")
    parser.add_argument("--deck", default="Chapter 1", help="Subdeck or chapter name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--json-file", help="Path to JSON file containing list of cards")
    parser.add_argument("--front", help="Single card front question")
    parser.add_argument("--back", help="Single card back explanation")
    parser.add_argument("--card-type", default="Mechanism", help="Card type: Mechanism, Cloze, Contrast, Edge Case, Feynman")
    parser.add_argument("--source", default="Textbook Reference", help="Textbook title / chapter / page / URL reference")
    parser.add_argument("--reminder-mode", choices=["", "none", "easy", "medium", "hard", "exam"], default="", help="Optional reminder mode override")
    parser.add_argument("--exam-date", default="", help="Optional target exam date YYYY-MM-DD")
    args = parser.parse_args()

    cards = []
    if args.json_file:
        with open(args.json_file, "r", encoding="utf-8") as jf:
            cards.extend(json.load(jf))
    if args.front and args.back:
        cards.append({
            "front": args.front,
            "back": args.back,
            "card_type": args.card_type,
            "source_ref": args.source
        })

    if not cards:
        raise SystemExit("Please provide either --json-file or both --front and --back.")

    add_cards(args.subject, args.workspace, args.deck, cards, args.reminder_mode, args.exam_date)
