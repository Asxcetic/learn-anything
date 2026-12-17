#!/usr/bin/env python3
"""
Toggles or checks the Always-On Academic Deep-Dive Mode for a subject workspace.
Persists state in ./mastery_learning/<Subject>/02_Concept_Notes/study_config.json.
"""
import argparse
import datetime
import json
import os


def manage_deep_dive(subject: str, workspace_root: str, mode: str = "status"):
    notes_dir = os.path.join(workspace_root, "mastery_learning", subject, "02_Concept_Notes")
    os.makedirs(notes_dir, exist_ok=True)
    cfg_path = os.path.join(notes_dir, "study_config.json")

    config = {
        "subject": subject,
        "deep_dive_mode": True,
        "reminder_mode": "medium",
        "exam_date": "",
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "framework": "academic-deep-dive (4-Section Protocol: Foundational Context, Competing Perspectives, Broader Ecosystem, Further Reading)"
    }
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                config.update(json.load(f))
        except Exception:
            pass

    if mode.lower() == "on":
        config["deep_dive_mode"] = True
        config["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    elif mode.lower() == "off":
        config["deep_dive_mode"] = False
        config["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")

    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    state_str = "ON (4-Part Academic Deep-Dive Always Active)" if config["deep_dive_mode"] else "OFF (High-Yield Concise Summary Mode)"
    print(f"[+] Subject: {subject} | Deep-Dive Mode: {state_str} | Reminder Mode: {config.get('reminder_mode', 'medium').upper()}")
    print(f"[+] Config saved at: {cfg_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Toggle or check Academic Deep-Dive Mode.")
    parser.add_argument("--subject", default="General", help="Subject workspace name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--mode", choices=["on", "off", "status"], default="status", help="Set mode to 'on', 'off', or check 'status'")
    args = parser.parse_args()
    manage_deep_dive(args.subject, args.workspace, args.mode)
