# AI-Assisted Development Project Report

**Student Name:** AI Development Student
**Project Title:** CLI Flashcard Quizzer with Adaptive Learning
**Date:** May 4, 2026

## Executive Summary

This project produced a CLI Flashcard Quizzer application built entirely through AI-assisted development using Claude Code as the primary partner. The application supports three quiz modes—Sequential, Random, and Adaptive—alongside cross-platform colored output, dual JSON format support, and a custom exception hierarchy for user-friendly error handling. Development proceeded in three phases: data layer, quiz engine with design patterns, and user interface. The result is a production-ready educational tool with 93% test coverage, 223 passing tests, and full compliance with Black, isort, flake8, and mypy standards. The project demonstrates that thoughtful AI collaboration—treating AI output as a starting point rather than a final solution—produces high-quality, maintainable software when paired with systematic testing and human review.


## Project Overview

Learners need flashcard tools that adapt to individual performance, not just present cards in a fixed sequence. This project addresses that gap with a modular CLI application organized in three layers: a data layer (`models.py`, `loader.py`, `validator.py`, `errors.py`) for loading and validating JSON decks; a business logic layer (`quiz_modes.py`, `quiz_factory.py`, `quiz_engine.py`) implementing the quiz algorithms; and a user interface layer (`cli.py`, `interaction.py`, `colors.py`) managing argument parsing and terminal interaction.

Key design decisions drove the architecture. The Strategy Pattern, implemented in `quiz_modes.py`, allows runtime selection among Sequential, Random, and Adaptive modes and makes adding new modes trivial. A Factory Pattern in `quiz_factory.py` centralizes mode creation and validation. Frozen dataclasses in `models.py` provide immutable data objects, ensuring data integrity throughout a session. A custom exception hierarchy in `errors.py` separates user-facing messages from technical details. The application supports dual JSON input formats (bare array `[{...}]` and object-wrapped `{"cards": [{...]}`), ANSI color output with graceful terminal fallback, and progress tracking with session summaries.

## AI Collaboration Experience

Claude Code served as the sole AI partner across the entire project lifecycle—architecture design, module implementation, test generation, bug investigation, and documentation.

**What worked well.** Structured prompts with explicit context, deliverables, and acceptance criteria consistently produced higher-quality first drafts than open-ended requests. For example, specifying "Implement AdaptiveMode using Strategy pattern; failed cards must requeue immediately; track unique cards for progress display" yielded a nearly complete implementation in a single exchange. Providing AI-generated test suites alongside implementation code caught integration issues early—particularly for the adaptive mode's progress counter, where AI-authored tests reproduced the bug before the fix was written.

**Representative interactions.**

- *Adaptive Mode Algorithm*: Initial prompt requested the Strategy-pattern implementation with review queuing. AI delivered the core class. Manual refinement was needed to fix the progress counter (which was incrementing on every attempt rather than on unique cards) and to deduplicate the missed-terms summary. Lesson: AI handles structure well; edge-case semantics still require human review.

- *Custom Exception Hierarchy*: Prompted for exceptions that store both a technical message and a user-friendly message. AI produced the base `FlashcardError` class and subclasses. Added more granular validation exceptions and tightened message wording. Lesson: AI-generated hierarchies are good starting points but benefit from domain-specific tuning.

- *Cross-Platform Color Support*: Asked for ANSI detection with environment-variable checking and plain-text fallback. AI provided the detection logic; extended it to check additional terminal variables and added semantic helpers (`success()`, `warning()`, `error()`). Lesson: AI handles the common case; edge cases on non-standard terminals required manual additions.

**Where AI required correction.** AI occasionally assumed a single JSON format and needed explicit prompting to handle both. Error messages sometimes lacked consistency in tone across modules. Integration points between modules required careful review since AI treated each module somewhat in isolation. In all cases a short follow-up prompt or direct edit resolved the issue quickly—no interaction required more than two rounds of refinement.

**Overall pattern.** AI reduced boilerplate and implementation time dramatically. Human effort shifted toward review, integration testing, and user-experience decisions. The collaboration was most productive when prompts included the relevant existing interfaces so AI could match them exactly.

## Software Engineering Practices

**Testing.** The test suite contains 223 tests across 11 test modules achieving 93% overall coverage (100% on `errors.py`, `models.py`, `quiz_factory.py`, and `validator.py`). Tests span unit, integration, and user-interaction categories, using `unittest.mock` to simulate terminal input and capture output. Test-driven principles guided bug fixes: a failing test reproducing the adaptive-mode counter bug was written before the fix was implemented.

**Code quality tooling.** Black (line length 88) and isort (`--profile black`) enforce formatting. A `.flake8` configuration excludes `.venv` and aligns `max-line-length` with Black to eliminate false E501 positives. Mypy passes with zero errors across all 29 source files. All four tools run cleanly in CI order:

```
python -m black --check .
python -m isort --check-only --profile black .
python -m flake8 .
python -m mypy . --cache-dir <writable-cache-dir>
```

**Design patterns.** Strategy (`quiz_modes.py`) and Factory (`quiz_factory.py`) are the primary patterns. Composition over inheritance is used in `quiz_engine.py`, which delegates to a mode instance rather than subclassing. Immutable frozen dataclasses in `models.py` eliminate accidental mutation bugs. The custom exception hierarchy in `errors.py` provides clean separation between developer-facing details and user-facing messages.

**Code organization.** Module responsibilities are narrow and single-purpose, with dependencies flowing strictly from UI layer → business logic layer → data layer. This prevented circular imports and kept unit testing straightforward.

## Technical Challenges and Learning Outcomes

**Adaptive mode progress tracking.** The progress counter incremented on every card attempt, so a three-card deck would display "Question 5/3" after two retries. The fix tracks a set of unique card IDs attempted and uses its length for the numerator. The missed-terms list was similarly deduplicating incorrectly; it now includes only cards that were never answered correctly in the session. Outcome: the fix required changes in both `interaction.py` and `quiz_modes.py` and highlighted the importance of writing integration tests that simulate full sessions, not just individual method calls.

**Dual JSON format support.** Users supplied decks in two different shapes. A normalization step in `loader.py` detects format at load time and converts to a uniform internal representation. Validation then runs against the normalized form. Outcome: supporting multiple input formats is easier when normalization is a distinct, tested step rather than inline conditionals scattered through the loader.

**Cross-platform terminal compatibility.** Color output needed to degrade gracefully on Windows Command Prompt and on terminals that do not set `TERM`. Detection checks multiple environment variables (`TERM`, `COLORTERM`, `NO_COLOR`) and the `sys.stdout.isatty()` flag, falling back to plain text when uncertain. Outcome: graceful degradation is the right default—users on unsupported terminals get a functional experience rather than raw escape codes.

**CLI option consistency.** The README documented `-s` as a short alias for `--stats`, but argparse only registered `--stats`. Any user copying from the documentation would receive an "unrecognized arguments" error. The fix added `"-s"` as a positional argument to the `add_argument` call. Outcome: documentation and implementation must be verified together; small discrepancies erode user trust.

## Conclusion

This project demonstrated that AI collaboration, applied with discipline, accelerates development without sacrificing quality. The most important practice was treating every AI-generated artifact as a draft: run it, test it, review the edge cases, and refine. The Strategy and Factory patterns proved their value when adding the Adaptive mode required zero changes to existing code. The 93% test suite provided the safety net needed to fix bugs and reformat the entire codebase confidently. Looking forward, the lessons from this project—structured prompts, mandatory testing of AI output, and explicit validation of documentation against implementation—will serve as the baseline for any future AI-assisted work.
