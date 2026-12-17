#!/usr/bin/env python3
"""
Configures the 5-Mode Reminder & Interval Pacing Engine for an entire subject deck or specific cards:
  1. none   - No reminders (silent mode)
  2. easy   - Relaxed pacing (1.3x interval multiplier, reminders every 2-3 days)
  3. medium - Standard Anki SM-2 pacing (1.0x multiplier, daily reminders)
  4. hard   - Intensive high-retention pacing (0.7x multiplier, 14-day cap, twice-daily reminders)
  5. exam   - Target Exam-Date Peak-Memory Scheduler (compresses intervals to peak on exam_date - 1)
"""
import argparse
import csv
import datetime
import json
import os


MODE_DESCRIPTIONS = {
    "none": "Mode 1: No Reminders (Silent tracking in Drive/disk; zero notifications emitted)",
    "easy": "Mode 2: Easy (~82% retention, 1.3x wider intervals, low-frequency alerts every 2-3 days)",
    "medium": "Mode 3: Medium (~90% standard Anki SM-2 retention, 1.0x intervals, daily alerts)",
    "hard": "Mode 4: Hard (~95%+ intensive retention, 0.7x compressed intervals, 14d max cap, 2x daily alerts)",
    "exam": "Mode 5: Specific Exam-Date Peak-Memory Scheduler (multi-pass backward horizon peaking on Exam Eve)"
}


def set_reminder_mode(subject: str, workspace_root: str, mode: str, exam_date: str = "", card_ids: str = ""):
    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    notes_dir = os.path.join(subj_dir, "02_Concept_Notes")
    logs_dir = os.path.join(subj_dir, "03_Review_Logs")
    os.makedirs(notes_dir, exist_ok=True)
    os.makedirs(logs_dir, exist_ok=True)

    if mode == "exam" and not exam_date:
        raise ValueError("Mode 'exam' requires --exam-date YYYY-MM-DD.")

    if exam_date:
        # Validate date format
        target_dt = datetime.date.fromisoformat(exam_date)
        days_left = (target_dt - datetime.date.today()).days
    else:
        days_left = None

    cfg_path = os.path.join(notes_dir, "study_config.json")
    config = {
        "subject": subject,
        "deep_dive_mode": True,
        "reminder_mode": "medium",
        "exam_date": "",
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds")
    }
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                config.update(json.load(f))
        except Exception:
            pass

    if not card_ids:
        config["reminder_mode"] = mode
        if exam_date:
            config["exam_date"] = exam_date
        config["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
        print(f"[+] Deck-Wide Reminder Mode for '{subject}' set to: {MODE_DESCRIPTIONS[mode]}")
        if mode == "exam":
            print(f"[+] Target Exam Date: {exam_date} ({days_left} days remaining -> Final Peak Review on {(datetime.date.fromisoformat(exam_date) - datetime.timedelta(days=1)).isoformat()})")

    # Update Master_Deck_Registry.csv (either all cards or specific card_ids)
    registry_path = os.path.join(logs_dir, "Master_Deck_Registry.csv")
    if os.path.exists(registry_path):
        target_cids = {c.strip() for c in card_ids.split(",") if c.strip()} if card_ids else set()
        rows = []
        updated_count = 0
        with open(registry_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = list(reader.fieldnames or [])
            for col in ["reminder_mode", "exam_date"]:
                if col not in fieldnames:
                    fieldnames.append(col)
            for r in reader:
                if not target_cids or r["card_id"] in target_cids:
                    r["reminder_mode"] = mode
                    if exam_date:
                        r["exam_date"] = exam_date
                    updated_count += 1
                else:
                    r.setdefault("reminder_mode", config.get("reminder_mode", "medium"))
                    r.setdefault("exam_date", config.get("exam_date", ""))
                rows.append(r)

        with open(registry_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        scope_str = f"{updated_count} specific card(s)" if target_cids else f"all {updated_count} cards in registry"
        print(f"[+] Updated reminder_mode='{mode}' on {scope_str} in {registry_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Set the 5-Mode Reminder & Exam-Date Scheduling Toggle.")
    parser.add_argument("--subject", default="General", help="Subject workspace name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--mode", choices=["none", "easy", "medium", "hard", "exam"], required=True, help="Reminder mode (1: none, 2: easy, 3: medium, 4: hard, 5: exam)")
    parser.add_argument("--exam-date", default="", help="Target exam date in YYYY-MM-DD format (required when --mode exam)")
    parser.add_argument("--cards", default="", help="Optional comma-separated card IDs to override reminder mode on specific cards only")
    args = parser.parse_args()
    set_reminder_mode(args.subject, args.workspace, args.mode, args.exam_date, args.cards)
