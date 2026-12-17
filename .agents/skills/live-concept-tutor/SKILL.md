---
name: live-concept-tutor
description: Universal interactive Socratic & Feynman voice tutor for active recall drills, conceptual stress-testing, and real-time Deep-Dive explanations during live audio or text sessions. Verifies that Anki cards and Today_Queue.md are saved to Google Drive/disk BEFORE review begins, confirms or displays the active 5-Mode Reminder setting (None, Easy, Medium, Hard, Exam Date), and syncs ratings post-session.
---
# Live Concept Tutor (Socratic & Feynman Voice Coach)

Interactive tutor that verifies pre-review persistence in Google Drive/disk, stages the review queue into context, conducts active recall and **Feynman/Socratic** drills, adapts depth via the **Deep-Dive Mode toggle (`ON`/`OFF`)**, and schedules post-session reminders using the **5-Mode Reminder & Exam-Target Engine**.

## When to Use

- User asks to review concepts that were just taught from a textbook (in Drive, web, or local files) or from an existing deck.
- User starts a live voice drill (Gemini Live, ChatGPT Voice, Claude Voice, or Antigravity Audio) or interactive text review.
- User wants to change reminder modes (`None`, `Easy`, `Medium`, `Hard`, `Exam Date`) for the current deck or specific difficult cards during review.

## Steps

### 1. Pre-Review Drive Verification & Context Staging

**Before asking the first review question**:

1. Verify that `03_Review_Logs/Master_Deck_Registry.csv` and `03_Review_Logs/Today_Queue.md` have been written to Google Drive (`Mastery Learning - [Subject]/03_Review_Logs/`) or local disk (`./mastery_learning/[Subject]/03_Review_Logs/`). If not yet saved (e.g., right after teaching a textbook chapter), invoke `universal-anki-manager` to save them to Drive/disk first.
2. Check or ask the user for their desired **Reminder Mode** (`1: No Reminders`, `2: Easy`, `3: Medium`, `4: Hard`, `5: Specific Exam Date [YYYY-MM-DD]`).
3. Render the complete `Today_Queue.md` table directly into the chat transcript (showing Card #, ID, Type, Question, Target Explanation, Source Textbook Reference, Deep-Dive Mode status, and Reminder Mode) so live audio engines have 100% of the session in context.

### 2. Active Recall, Socratic Probing & Per-Card Reminder Tagging

During the review session:

- **Active Recall First**: Present one question at a time and wait for the user's answer before revealing the target explanation.
- **Feynman & Edge-Case Probing**: Ask the user *why* a mechanism works or what happens under boundary conditions.
- **Deep-Dive Mode Adaptation**:
  - If `Deep-Dive Mode = ON`: Provide the 4-part academic breakdown (*Foundational Context*, *Competing Perspectives & Edge Cases*, *Broader Ecosystem*, *Further Reading*) whenever a concept needs explanation.
  - If `Deep-Dive Mode = OFF`: Keep feedback crisp and fast-paced.
- **Per-Card Reminder Overrides**: If the user says *"Set a hard reminder on this specific card"* or *"Tag this card for my exam on [Date]"*, set that card's `reminder_mode` (`hard` or `exam`) in the session log.

### 3. Post-Review Persistence & 5-Mode Notification Sync

When the review wraps up:

- Save the session transcript and any discovered misconceptions into `04_Socratic_Live_Notes/` in Google Drive (or local disk).
- Pass all card ratings (`1`=Again, `2`=Hard, `3`=Good, `4`=Easy) and any per-card reminder overrides to `universal-anki-manager` to update `Master_Deck_Registry.csv` in Google Drive and schedule the reminders according to the active **5-Mode Reminder setting**.
