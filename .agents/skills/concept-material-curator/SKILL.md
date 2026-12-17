---
name: concept-material-curator
description: Source, extract, and teach from academic textbooks in Google Drive, web resources/articles, local PDFs, or online Anki decks, then synthesize atomic flashcard datasets persisted to Google Drive or local disk before review. Features a toggleable Academic Deep-Dive Mode (ON/OFF). Use when referencing textbooks from Google Drive or the web, teaching concepts, or creating flashcard decks from any subject.
---
# Concept Material Curator

Universal knowledge extraction, teaching, and deck synthesis engine that references user textbooks from Google Drive, web URLs/articles, or local project directories, teaches concepts with a toggleable **Academic Deep-Dive Mode**, and persists atomic Anki flashcard decks to Drive/disk before review begins.

## When to Use

- User asks to refer to a textbook, PDF, Doc, or lecture note in Google Drive, on the web, or in a local project folder and teach concepts from it.
- User asks to explain a concept and then transition into reviewing it.
- User toggles **Deep-Dive Mode ON** (always-on 4-part academic breakdown) or **OFF** (high-yield concise mode).
- User wants to find existing community Anki decks (`.apkg`) for any academic discipline.

## Steps

### 1. Multi-Source Textbook & Web Ingestion

Locate and read the requested learning material across any source:

- **Source A — Google Drive Textbook / Document**: Search the user's Google Drive for the named textbook, PDF, or Google Doc and read the relevant chapter or section.
- **Source B — Web Textbook / Documentation / Paper**: Use web search and web browsing to retrieve open textbooks, academic papers, documentation, or course materials from the web.
- **Source C — Local Project File**: Read from `./mastery_learning/[Subject]/02_Concept_Notes/` or the local workspace directory.
- **Source D — Community Anki Decks (`.apkg`)**: Search AnkiWeb (`site:ankiweb.net/shared/decks`) and open repositories.

### 2. Concept Teaching with Toggleable Deep-Dive Mode

Teach the requested concepts clearly before starting any review:

- **When Deep-Dive Mode is ON (`academic-deep-dive` 4-section protocol)**:
  1. **Foundational Concepts & Context**: First principles, historical background, prerequisite frameworks, and precise disciplinary terminology.
  2. **Deep Answer & Competing Perspectives**: Nuanced analysis detailing where scholars disagree, competing theories, methodologies, edge cases, and common misconceptions.
  3. **The Broader Ecosystem**: Interdisciplinary connections and systemic implications.
  4. **Further Reading & Exploration**: 2-3 real foundational books (full titles and authors) and 3-4 seminal papers, theorists, or search paths.
- **When Deep-Dive Mode is OFF (High-Yield Summary Mode)**:
  Deliver a crisp breakdown of core definitions, causal mechanisms, and key takeaways.

### 3. Pre-Review Atomic Deck Persistence (Store in Drive/Disk BEFORE Review)

Before any review session begins, persist both the taught concept notes and the Anki card data into Google Drive (`Mastery Learning - [Subject]/`) or local disk (`./mastery_learning/[Subject]/`):

1. Save the taught concept guide to `02_Concept_Notes/[Topic_Name].md`.
2. Formulate atomic flashcards (`Mechanism`, `Cloze`, `Contrast`, `Edge Case`, `Feynman`) from the taught material.
3. Write the cards to `03_Review_Logs/Master_Deck_Registry.csv`, update `03_Review_Logs/Master_Deck_Summary.md`, and generate `03_Review_Logs/Today_Queue.md` in Google Drive (or local disk) **before** the tutor starts quizzing the user.

### 4. Reminder Mode Handshake

When handing off the newly created deck for review, prompt the user (if not already specified) to choose their **Reminder & Pacing Mode** for the deck or specific cards:
- `1: No Reminders` | `2: Easy` | `3: Medium` | `4: Hard` | `5: Specific Exam Date (YYYY-MM-DD)`
