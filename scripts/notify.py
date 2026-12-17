#!/usr/bin/env python3
"""
Cross-platform local OS notification helper (Tier 4 Notification Engine).
Respects the 5-Mode Reminder Toggle:
  - If mode == 'none', exits silently with zero notifications.
  - If mode == 'exam', displays days remaining until the target exam.
"""
import argparse
import csv
import datetime
import json
import os
import platform
import subprocess


def send_os_notification(title: str, message: str):
    system = platform.system()
    try:
        if system == "Linux":
            subprocess.run(["notify-send", title, message], check=False)
        elif system == "Darwin":
            script = f'display notification "{message}" with title "{title}"'
            subprocess.run(["osascript", "-e", script], check=False)
        elif system == "Windows":
            ps_cmd = (
                f"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null; "
                f"$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
                f"$textNodes = $template.GetElementsByTagName('text'); "
                f"$textNodes.Item(0).AppendChild($template.CreateTextNode('{title}')) > $null; "
                f"$textNodes.Item(1).AppendChild($template.CreateTextNode('{message}')) > $null; "
                f"$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
                f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Universal Concept Tutor').Show($toast);"
            )
            subprocess.run(["powershell", "-Command", ps_cmd], check=False)
    except Exception as e:
        print(f"[!] Notification fallback: {title} - {message} ({e})")


def check_and_notify(subject: str, workspace_root: str):
    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    cfg_path = os.path.join(subj_dir, "02_Concept_Notes", "study_config.json")
    registry_path = os.path.join(subj_dir, "03_Review_Logs", "Master_Deck_Registry.csv")

    if not os.path.exists(registry_path):
        print(f"No registry found at {registry_path}")
        return

    deck_mode = "medium"
    exam_date = ""
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as cf:
                cfg = json.load(cf)
                deck_mode = cfg.get("reminder_mode", "medium")
                exam_date = cfg.get("exam_date", "")
        except Exception:
            pass

    if deck_mode == "none":
        print(f"[i] Reminder Mode for '{subject}' is set to 'none' (Mode 1). No notifications sent.")
        return

    today = datetime.date.today().isoformat()
    due_count = 0
    new_count = 0

    with open(registry_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("reminder_mode") == "none":
                continue
            if row["status"] in ("Review", "Learning", "Relearning") and row["next_review_date"] <= today:
                due_count += 1
            elif row["status"] == "New":
                new_count += 1

    if deck_mode == "easy" and due_count < 15 and new_count == 0:
        print(f"[i] Easy Mode active: Only {due_count} cards due (threshold is 15). Skipping notification.")
        return

    if due_count > 0 or new_count > 0:
        prefix = f"[{deck_mode.upper()} MODE]"
        if deck_mode == "exam" and exam_date:
            try:
                days_left = (datetime.date.fromisoformat(exam_date) - datetime.date.today()).days
                prefix = f"[EXAM IN {days_left} DAYS]"
            except Exception:
                pass
        title = f"{prefix} {subject} Review Ready"
        msg = f"{due_count} due cards + {new_count} new cards waiting. Stage your queue for Live Voice!"
        print(f"[+] {title}: {msg}")
        send_os_notification(title, msg)
    else:
        print(f"[+] All caught up on {subject} reviews for today!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check due cards and trigger 5-Mode native OS notification.")
    parser.add_argument("--subject", default="General", help="Subject folder name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    args = parser.parse_args()
    check_and_notify(args.subject, args.workspace)
