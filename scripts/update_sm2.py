#!/usr/bin/env python3
"""
Applies the 5-Mode Spaced Repetition & Exam-Horizon Peak-Memory Algorithm to reviewed cards:
  - Mode 1 (none):   Standard SM-2 intervals stored silently; NO reminders or .ics generated.
  - Mode 2 (easy):   Relaxed 1.3x interval multiplier; low-frequency reminder schedule.
  - Mode 3 (medium): Standard 1.0x SM-2 intervals; daily reminder schedule.
  - Mode 4 (hard):   Intensive 0.7x interval multiplier (max 14d cap); twice-daily high-priority reminders.
  - Mode 5 (exam):   Backward-Horizon Exam Peak-Memory Scheduler. Dynamically compresses intervals across
                     remaining days D = (exam_date - today).days so cards receive multi-pass reinforcement
                     (20% -> 35% -> Eve-of-Exam) peaking on (exam_date - 1).
"""
import argparse
import csv
import datetime
import json
import os


def compute_interval_5mode(interval: int, ease: float, reps: int, lapses: int, rating: int, mode: str = "medium", exam_date_str: str = ""):
    today = datetime.date.today()

    # Mode 5: Exam-Date Backward-Horizon Peak-Memory Algorithm
    if mode == "exam" and exam_date_str:
        try:
            exam_dt = datetime.date.fromisoformat(exam_date_str)
            days_left = max(1, (exam_dt - today).days)
        except Exception:
            days_left = 7

        max_allowed = max(1, days_left - 1)  # Always land on or before Exam Eve (exam_date - 1)
        if rating == 1:
            return "Learning", 1, max(1.3, round(ease - 0.20, 2)), 0, lapses + 1
        elif rating == 2:
            ivl = max(1, min(int(round(days_left * 0.20)), 2, max_allowed))
            return "Review", ivl, max(1.3, round(ease - 0.15, 2)), reps + 1, lapses
        elif rating == 3:
            if reps == 0:
                ivl = max(1, min(int(round(days_left * 0.20)), max_allowed))
            elif reps == 1:
                ivl = max(1, min(int(round(days_left * 0.35)), max_allowed))
            else:
                ivl = max_allowed  # Final pre-exam consolidation on Exam Eve
            return "Review", ivl, round(ease, 2), reps + 1, lapses
        elif rating == 4:
            if reps == 0:
                ivl = max(1, min(int(round(days_left * 0.40)), max_allowed))
            else:
                ivl = max_allowed  # Final pre-exam consolidation on Exam Eve
            return "Review", ivl, round(ease + 0.15, 2), reps + 1, lapses

    # Base SM-2 calculation for none / easy / medium / hard
    if rating == 1:
        base_status, base_ivl, new_ease, new_reps, new_lapses = "Learning", 1, max(1.3, round(ease - 0.20, 2)), 0, lapses + 1
    elif rating == 2:
        raw_ivl = max(1, int(round(interval * 1.2))) if interval > 0 else 1
        base_status, base_ivl, new_ease, new_reps, new_lapses = "Review", raw_ivl, max(1.3, round(ease - 0.15, 2)), reps + 1, lapses
    elif rating == 3:
        if reps == 0:
            raw_ivl = 1
        elif reps == 1:
            raw_ivl = 3
        else:
            raw_ivl = max(1, int(round(interval * ease)))
        base_status, base_ivl, new_ease, new_reps, new_lapses = "Review", raw_ivl, round(ease, 2), reps + 1, lapses
    elif rating == 4:
        if reps == 0:
            raw_ivl = 3
        else:
            raw_ivl = max(1, int(round(interval * ease * 1.3)))
        base_status, base_ivl, new_ease, new_reps, new_lapses = "Review", raw_ivl, round(ease + 0.15, 2), reps + 1, lapses
    else:
        raise ValueError("Rating must be 1 (Again), 2 (Hard), 3 (Good), or 4 (Easy).")

    # Apply mode multipliers
    if mode == "easy" and rating >= 3:
        final_ivl = max(1, int(round(base_ivl * 1.30)))
    elif mode == "hard":
        final_ivl = min(14, max(1, int(round(base_ivl * 0.70))))
    else:
        final_ivl = base_ivl

    return base_status, final_ivl, new_ease, new_reps, new_lapses


def generate_ics(rows, ics_path: str, subject: str, deck_mode: str, deck_exam_date: str):
    if deck_mode == "none":
        print("[i] Reminder Mode is 'none' (No Reminders): Skipping .ics alarm generation.")
        return

    date_counts = {}
    for r in rows:
        rmode = r.get("reminder_mode", deck_mode)
        if rmode == "none":
            continue
        if r["status"] in ("Review", "Learning"):
            d = r["next_review_date"]
            date_counts[d] = date_counts.get(d, 0) + 1

    now_utc = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    ics_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Universal Anki & Concept Mastery Framework (5-Mode Engine)//EN",
        "CALSCALE:GREGORIAN"
    ]

    for d_str, count in sorted(date_counts.items())[:30]:
        dt_clean = d_str.replace("-", "")
        mode_tag = f"[{deck_mode.upper()} MODE]"
        if deck_mode == "exam" and deck_exam_date:
            try:
                d_left = (datetime.date.fromisoformat(deck_exam_date) - datetime.date.fromisoformat(d_str)).days
                mode_tag = f"[EXAM COUNTDOWN: {d_left}d TO EXAM]" if d_left > 1 else "[EVE OF EXAM: PEAK MEMORY CONSOLIDATION]"
            except Exception:
                pass

        ics_lines.extend([
            "BEGIN:VEVENT",
            f"UID:concept-review-{subject.lower()}-{dt_clean}@universal-anki",
            f"DTSTAMP:{now_utc}",
            f"DTSTART;VALUE=DATE:{dt_clean}",
            f"SUMMARY:{mode_tag} {subject}: {count} Cards Due",
            f"DESCRIPTION:Stage today's {subject} queue ({count} cards due, Mode: {deck_mode}) and start Socratic Live Voice.",
            "BEGIN:VALARM",
            "TRIGGER:-PT10M",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{mode_tag} {subject} Review Due",
            "END:VALARM",
            "END:VEVENT"
        ])

    ics_lines.append("END:VCALENDAR")
    with open(ics_path, "w", encoding="utf-8") as f:
        f.write("\r\n".join(ics_lines) + "\r\n")
    print(f"[+] Updated 5-Mode calendar schedule ({deck_mode.upper()}) at {ics_path}")


def update_reviews(subject: str, workspace_root: str, ratings_str: str, mode_override: str = "", exam_date_override: str = ""):
    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    notes_dir = os.path.join(subj_dir, "02_Concept_Notes")
    logs_dir = os.path.join(subj_dir, "03_Review_Logs")
    registry_path = os.path.join(logs_dir, "Master_Deck_Registry.csv")
    history_path = os.path.join(logs_dir, "Review_History_Log.csv")
    ics_path = os.path.join(logs_dir, "review_schedule.ics")
    cfg_path = os.path.join(notes_dir, "study_config.json")

    deck_mode = "medium"
    deck_exam_date = ""
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as cf:
                cfg = json.load(cf)
                deck_mode = cfg.get("reminder_mode", "medium")
                deck_exam_date = cfg.get("exam_date", "")
        except Exception:
            pass

    if mode_override:
        deck_mode = mode_override
    if exam_date_override:
        deck_exam_date = exam_date_override

    rating_map = {}
    for pair in ratings_str.split(","):
        if ":" in pair:
            cid, r_val = pair.strip().split(":", 1)
            rating_map[cid.strip()] = int(r_val.strip())

    today = datetime.date.today()
    updated_rows = []
    history_entries = []

    with open(registry_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        for col in ["reminder_mode", "exam_date"]:
            if col not in fieldnames:
                fieldnames.append(col)

        for row in reader:
            cid = row["card_id"]
            c_mode = mode_override or row.get("reminder_mode") or deck_mode
            c_exam = exam_date_override or row.get("exam_date") or deck_exam_date
            row["reminder_mode"] = c_mode
            row["exam_date"] = c_exam

            if cid in rating_map:
                rating = rating_map[cid]
                ivl = int(row["interval_days"])
                ease = float(row["ease_factor"])
                reps = int(row["repetitions"])
                lapses = int(row["lapses"])

                new_status, new_ivl, new_ease, new_reps, new_lapses = compute_interval_5mode(
                    ivl, ease, reps, lapses, rating, c_mode, c_exam
                )
                next_date = (today + datetime.timedelta(days=new_ivl)).isoformat()

                row["status"] = new_status
                row["interval_days"] = str(new_ivl)
                row["ease_factor"] = str(new_ease)
                row["repetitions"] = str(new_reps)
                row["lapses"] = str(new_lapses)
                row["next_review_date"] = next_date

                history_entries.append([
                    datetime.datetime.now().isoformat(timespec="seconds"),
                    cid, rating, c_mode, c_exam, ivl, new_ivl, new_ease, next_date
                ])
            updated_rows.append(row)

    with open(registry_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(updated_rows)

    write_header = not os.path.exists(history_path)
    with open(history_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["timestamp", "card_id", "rating", "reminder_mode", "exam_date", "old_interval", "new_interval", "new_ease", "next_review_date"])
        writer.writerows(history_entries)

    print(f"[+] Updated {len(history_entries)} card intervals using Mode='{deck_mode}' in {registry_path}")
    for h in history_entries:
        print(f"    Card {h[1]} (Rating {h[2]}, Mode '{h[3]}'): {h[5]}d -> {h[6]}d (Next Review: {h[8]})")
    generate_ics(updated_rows, ics_path, subject, deck_mode, deck_exam_date)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Update SM-2 / 5-Mode Exam intervals after a concept review session.")
    parser.add_argument("ratings", help="Comma-separated card_id:rating pairs (e.g. '1001:3,1002:4')")
    parser.add_argument("--subject", default="General", help="Subject folder name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--mode", choices=["", "none", "easy", "medium", "hard", "exam"], default="", help="Optional reminder mode override")
    parser.add_argument("--exam-date", default="", help="Optional target exam date YYYY-MM-DD")
    args = parser.parse_args()
    update_reviews(args.subject, args.workspace, args.ratings, args.mode, args.exam_date)
