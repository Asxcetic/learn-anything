#!/usr/bin/env python3
"""
Persists Today_Queue.md in 03_Review_Logs/ BEFORE review starts, reads both Deep-Dive Mode
and the 5-Mode Reminder Toggle (none, easy, medium, hard, exam), and prints the Pre-Live Context Staging table.
"""
import argparse
import csv
import datetime
import json
import os


def stage_daily_queue(subject: str, workspace_root: str, unit_filter: str = "", max_cards: int = 20, new_limit: int = 10):
    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    logs_dir = os.path.join(subj_dir, "03_Review_Logs")
    notes_dir = os.path.join(subj_dir, "02_Concept_Notes")
    registry_path = os.path.join(logs_dir, "Master_Deck_Registry.csv")
    cfg_path = os.path.join(notes_dir, "study_config.json")

    if not os.path.exists(registry_path):
        raise FileNotFoundError(f"Master registry not found at {registry_path}. Run create_deck.py or import_apkg.py first.")

    deep_dive_on = True
    reminder_mode = "medium"
    exam_date = ""
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as cf:
                cfg = json.load(cf)
                deep_dive_on = cfg.get("deep_dive_mode", True)
                reminder_mode = cfg.get("reminder_mode", "medium")
                exam_date = cfg.get("exam_date", "")
        except Exception:
            pass

    today = datetime.date.today().isoformat()
    due_cards = []
    new_cards = []

    with open(registry_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["status"] == "Suspended":
                continue
            if unit_filter and unit_filter.lower() not in row["deck_name"].lower():
                continue
            if row["status"] in ("Review", "Learning", "Relearning") and row["next_review_date"] <= today:
                due_cards.append(row)
            elif row["status"] == "New":
                new_cards.append(row)

    selected_due = due_cards[:max_cards]
    remaining_slots = max(0, min(new_limit, max_cards - len(selected_due)))
    selected_new = new_cards[:remaining_slots]
    queue = selected_due + selected_new

    mode_banner = "ON (4-Part Academic Deep-Dive Protocol Active)" if deep_dive_on else "OFF (High-Yield Concise Summary Mode)"
    rem_banner = f"{reminder_mode.upper()}" + (f" (Target Exam Date: {exam_date})" if reminder_mode == "exam" and exam_date else "")
    queue_path = os.path.join(logs_dir, "Today_Queue.md")
    lines = [
        f"# Today Concept Review Queue - {subject}" + (f" ({unit_filter})" if unit_filter else ""),
        f"**Date Generated**: {today}",
        f"**Deep-Dive Mode**: `{mode_banner}`",
        f"**Reminder & Pacing Mode**: `{rem_banner}`",
        f"**Session Quota**: {len(queue)} cards ({len(selected_due)} Due Reviews, {len(selected_new)} New Cards)",
        "",
        "| # | Card ID | Type | Status | Reminder Mode | Question / Prompt | Target Explanation | Source | Interval |",
        "|---|---|---|---|---|---|---|---|---|"
    ]

    for idx, c in enumerate(queue, 1):
        front_clean = c["front"].replace("|", "/")
        back_clean = c["back"].replace("|", "/")
        ctype = c.get("card_type", "Concept")
        sref = c.get("source_ref", "Notes").replace("|", "/")
        c_rmode = c.get("reminder_mode", reminder_mode)
        c_exam = c.get("exam_date", exam_date)
        rmode_label = f"{c_rmode} ({c_exam})" if c_rmode == "exam" and c_exam else c_rmode
        lines.append(
            f"| **{idx}** | `{c['card_id']}` | {ctype} | {c['status']} | `{rmode_label}` | **{front_clean}** | {back_clean} | {sref} | {c['interval_days']}d |"
        )

    lines.extend([
        "",
        "## Live Socratic & Feynman Voice Instructions",
        "1. **Pre-Review Storage Confirmed**: This queue is persisted in `03_Review_Logs/Today_Queue.md`.",
        "2. **Active Recall First**: Present the Question/Prompt and wait for the user's spoken explanation before revealing the answer.",
        "3. **Feynman Probing**: Ask the user to explain the underlying causal mechanism in plain terms or test an edge case.",
        f"4. **Deep-Dive Mode is {'ON' if deep_dive_on else 'OFF'}**: " + (
            "Structure concept explanations using the 4-part Academic Deep-Dive (1. Foundational Context, 2. Competing Perspectives & Edge Cases, 3. Broader Ecosystem, 4. Further Reading)."
            if deep_dive_on else
            "Keep explanations concise, high-yield, and fast-paced unless the user says 'Turn on deep dive'."
        ),
        f"5. **Active Reminder Mode is `{rem_banner}`**: Users can override the reminder mode for the deck or any individual card during review (e.g. 'Set this card to Hard reminder' or 'Schedule for my exam on YYYY-MM-DD')."
    ])

    output_md = "\n".join(lines)
    with open(queue_path, "w", encoding="utf-8") as f:
        f.write(output_md)

    print(output_md)
    print(f"\n[+] Pre-Review Queue persisted to {queue_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Stage today's concept review queue into context.")
    parser.add_argument("--subject", default="General", help="Subject folder name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--unit", default="", help="Optional subdeck/chapter filter")
    parser.add_argument("--max-cards", type=int, default=20, help="Maximum total cards")
    parser.add_argument("--new-limit", type=int, default=10, help="Maximum new cards")
    args = parser.parse_args()
    stage_daily_queue(args.subject, args.workspace, args.unit, args.max_cards, args.new_limit)
