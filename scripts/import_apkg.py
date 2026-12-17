#!/usr/bin/env python3
"""
Unpacks any Anki .apkg deck (legacy SQLite collection.anki2 or modern Zstandard collection.anki21b)
for any academic subject into ./mastery_learning/<Subject>/03_Review_Logs/Master_Deck_Registry.csv.
"""
import argparse
import csv
import datetime
import json
import os
import re
import shutil
import sqlite3
import tempfile
import zipfile


def decompress_zstd(compressed_bytes: bytes) -> bytes:
    try:
        import cramjam
        return bytes(cramjam.zstd.decompress(compressed_bytes))
    except ImportError:
        pass
    try:
        import zstandard as zstd
        dctx = zstd.ZstdDecompressor()
        return dctx.decompress(compressed_bytes, max_output_size=100 * 1024 * 1024)
    except ImportError:
        pass
    raise RuntimeError("Install cramjam (`pip install cramjam`) to unpack modern Anki .apkg files.")


def strip_html(text: str) -> str:
    text = re.sub(r"<br\s*/?>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    return text.replace("&nbsp;", " ").strip()


def unpack_apkg(apkg_path: str, subject: str, workspace_root: str, reminder_mode: str = "medium", exam_date: str = ""):
    if not os.path.exists(apkg_path):
        raise FileNotFoundError(f"APKG file not found: {apkg_path}")

    subj_dir = os.path.join(workspace_root, "mastery_learning", subject)
    decks_dir = os.path.join(subj_dir, "01_Anki_Decks")
    notes_dir = os.path.join(subj_dir, "02_Concept_Notes")
    logs_dir = os.path.join(subj_dir, "03_Review_Logs")
    socratic_dir = os.path.join(subj_dir, "04_Socratic_Live_Notes")

    for d in [decks_dir, notes_dir, logs_dir, socratic_dir]:
        os.makedirs(d, exist_ok=True)

    shutil.copy2(apkg_path, os.path.join(decks_dir, os.path.basename(apkg_path)))

    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "collection.sqlite")
        with zipfile.ZipFile(apkg_path, "r") as z:
            names = z.namelist()
            if "collection.anki21b" in names:
                with open(db_path, "wb") as f:
                    f.write(decompress_zstd(z.read("collection.anki21b")))
            elif "collection.anki21" in names:
                z.extract("collection.anki21", tmpdir)
                os.rename(os.path.join(tmpdir, "collection.anki21"), db_path)
            elif "collection.anki2" in names:
                z.extract("collection.anki2", tmpdir)
                os.rename(os.path.join(tmpdir, "collection.anki2"), db_path)
            else:
                raise ValueError("No valid Anki database found in .apkg archive.")

        conn = sqlite3.connect(db_path)
        conn.create_collation("unicase", lambda a, b: (a.lower() > b.lower()) - (a.lower() < b.lower()))
        cur = conn.cursor()

        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cur.fetchall()}

        deck_map = {}
        if "decks" in tables:
            cur.execute("SELECT id, name FROM decks")
            for did, dname in cur.fetchall():
                deck_map[did] = dname.replace("\x1f", "::")
        elif "col" in tables:
            cur.execute("SELECT decks FROM col")
            for did, dinfo in json.loads(cur.fetchone()[0]).items():
                deck_map[int(did)] = dinfo.get("name", "Default")

        cur.execute("""
            SELECT c.id, c.did, c.type, c.queue, c.due, c.ivl, c.factor, c.reps, c.lapses, n.flds
            FROM cards c
            JOIN notes n ON c.nid = n.id
            ORDER BY c.did ASC, c.type DESC, c.due ASC
        """)
        rows = cur.fetchall()

        today = datetime.date.today()
        registry_path = os.path.join(logs_dir, "Master_Deck_Registry.csv")
        status_map = {0: "New", 1: "Learning", 2: "Review", 3: "Relearning"}

        with open(registry_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([
                "card_id", "deck_name", "card_type", "status", "front", "back",
                "source_ref", "reminder_mode", "exam_date", "interval_days", "ease_factor", "repetitions", "lapses", "next_review_date"
            ])
            for r in rows:
                cid, did, ctype, cqueue, due, ivl, factor, reps, lapses, flds = r
                dname = deck_map.get(did, "Default")
                status = "Suspended" if cqueue == -1 else status_map.get(ctype, "New")
                fields = flds.split("\x1f")
                front = strip_html(fields[0]) if len(fields) > 0 else ""
                back = strip_html(fields[1]) if len(fields) > 1 else ""
                ease = round(factor / 1000.0, 2) if factor and factor > 0 else 2.5
                card_type = "Cloze" if "{{c" in front else "Concept Q&A"

                if status in ("Review", "Learning", "Relearning"):
                    next_date = (today + datetime.timedelta(days=max(0, int(ivl)))).isoformat()
                else:
                    next_date = today.isoformat()

                writer.writerow([
                    cid, dname, card_type, status, front, back,
                    os.path.basename(apkg_path), reminder_mode, exam_date, ivl, ease, reps, lapses, next_date
                ])

        print(f"[+] Imported {len(rows)} cards into {registry_path} (Reminder Mode: {reminder_mode})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import an Anki .apkg deck for any subject.")
    parser.add_argument("apkg_path", help="Path to the .apkg file")
    parser.add_argument("--subject", default="General", help="Subject folder name")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--reminder-mode", choices=["none", "easy", "medium", "hard", "exam"], default="medium")
    parser.add_argument("--exam-date", default="", help="Optional target exam date YYYY-MM-DD")
    args = parser.parse_args()
    unpack_apkg(args.apkg_path, args.subject, args.workspace, args.reminder_mode, args.exam_date)
