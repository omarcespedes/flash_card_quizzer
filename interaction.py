"""
User interaction module for the flashcard quiz application.

This module handles the quiz interaction loop, including user input,
answer checking, progress display, and graceful exit handling.
"""

import sys
from typing import Callable, Optional

import colors
from models import Flashcard
from quiz_engine import QuizEngine, QuizSession


class UserExit(Exception):
    """Exception raised when user requests to exit."""

    pass


def get_user_input(prompt: str = "Your answer: ") -> str:
    """
    Get user input with exit command handling.

    Args:
        prompt: Input prompt to display

    Returns:
        User input string

    Raises:
        UserExit: If user types 'exit'
        KeyboardInterrupt: If user presses Ctrl+C
    """
    try:
        user_input = input(prompt).strip()

        # Check for exit command (case-insensitive)
        if user_input.lower() == "exit":
            raise UserExit("User requested exit")

        return user_input

    except EOFError:
        # Handle EOF (e.g., when input is redirected)
        raise UserExit("End of input stream")


def display_card(card: Flashcard, card_number: int, total_cards: int) -> None:
    """
    Display a flashcard question to the user.

    Args:
        card: The flashcard to display
        card_number: Current card number (1-based)
        total_cards: Total number of cards in session
    """
    print(f"Question {card_number}/{total_cards}:")
    print(colors.blue(f"📝 {card.front}", bold=True))
    print()


def display_feedback(is_correct: bool, correct_answer: str, user_answer: str) -> None:
    """
    Display feedback for the user's answer.

    Args:
        is_correct: Whether the answer was correct
        correct_answer: The correct answer
        user_answer: The user's answer
    """
    if is_correct:
        print(colors.success("✓ Correct!"))
    else:
        print(colors.error("✗ Incorrect"))
        print(f"Your answer: {user_answer}")
        print(f"Correct answer: {colors.success(correct_answer)}")
    print()


def display_progress(
    question_number: int, total_questions: int, accuracy: float
) -> None:
    """
    Display current progress statistics.

    Args:
        question_number: Current question number
        total_questions: Total questions answered so far
        accuracy: Current accuracy percentage
    """
    if total_questions > 0:
        progress_bar = "█" * min(20, int(20 * question_number / total_questions))
        progress_bar += "░" * (20 - len(progress_bar))

        print(f"Progress: [{progress_bar}] {accuracy:.1f}% correct")
        print()


def display_session_summary(session: QuizSession) -> None:
    """
    Display the final quiz session summary.

    Args:
        session: Completed quiz session
    """
    print(colors.info("🎯 Quiz Complete!"))
    print("=" * 50)
    print(f"Mode: {session.mode_name.title()}")
    print(f"Total Questions: {session.total_questions}")
    accuracy_color = (
        colors.success(f"{session.accuracy_percentage}%")
        if session.accuracy_percentage >= 70
        else colors.warning(f"{session.accuracy_percentage}%")
    )
    print(f"Accuracy: {accuracy_color}")

    if session.missed_terms:
        print(
            f"\n{colors.warning('📚 Terms to Review:')} ({len(session.missed_terms)})"
        )
        for i, term in enumerate(session.missed_terms, 1):
            print(f"  {i}. {term}")
    else:
        print(f"\n{colors.success('🎉 Perfect score! You got all questions correct!')}")

    print("=" * 50)


def run_quiz_loop(engine: QuizEngine) -> QuizSession:
    """
    Run the main quiz interaction loop.

    Args:
        engine: Configured quiz engine

    Returns:
        Completed quiz session

    Raises:
        UserExit: If user requests to exit
        KeyboardInterrupt: If user interrupts with Ctrl+C
    """
    # Start the quiz session
    if not engine.start_session():
        raise RuntimeError("Failed to start quiz session")

    attempt_count = 0
    unique_cards_seen = set()

    try:
        # Main quiz loop
        while engine.has_more_cards():
            card = engine.get_next_card()
            if card is None:
                break

            attempt_count += 1
            unique_cards_seen.add(card.front)

            # For adaptive mode, show unique card progress; otherwise attempt progress
            if hasattr(engine.mode, "cards_to_review"):  # Adaptive mode
                card_progress = len(unique_cards_seen)
                total_progress = len(engine.cards)
            else:
                card_progress = attempt_count
                total_progress = len(engine.cards)

            # Display the card
            display_card(card, card_progress, total_progress)

            # Get user answer
            user_answer = get_user_input("Your answer: ")

            # Check answer and provide feedback
            is_correct = engine.submit_answer(card, user_answer)
            display_feedback(is_correct, card.back, user_answer)

            # Show progress (but not after every single question to avoid clutter)
            if attempt_count % max(1, len(engine.cards) // 5) == 0:
                summary = engine.get_session_summary()
                display_progress(
                    attempt_count,
                    summary["total_questions"],
                    summary["accuracy_percentage"],
                )

    except UserExit:
        # User requested to exit - show partial session
        print(colors.warning("Exit requested. Here's your progress so far:"))
        print()

    # End session and return results
    return engine.end_session()


def handle_graceful_exit(message: str = "Goodbye! 👋") -> int:
    """
    Handle graceful exit scenarios.

    Args:
        message: Exit message to display

    Returns:
        Exit code
    """
    print(colors.info(message))
    return 0


def handle_interrupt_exit() -> int:
    """
    Handle Ctrl+C interrupt.

    Returns:
        Exit code for interrupt
    """
    print(colors.warning("\nSession interrupted. Exiting gracefully. 👋"))
    return 130  # Standard exit code for SIGINT


def run_interactive_quiz(
    engine: QuizEngine,
    input_func: Callable[[str], str] = input,
    print_func: Callable[..., None] = print,
) -> int:
    """
    Run an interactive quiz session with graceful error handling.

    This is the main entry point for the interactive quiz experience.
    It handles all user interactions, errors, and exit scenarios.

    Args:
        engine: Configured quiz engine
        input_func: Input function (for testing)
        print_func: Print function (for testing)

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    # Override global input/print for testing if provided
    if input_func != input:
        import builtins

        builtins.input = input_func  # type: ignore

    try:
        # Run the quiz loop
        session = run_quiz_loop(engine)

        # Display final results
        display_session_summary(session)

        return 0

    except UserExit:
        return handle_graceful_exit("Exit requested. Goodbye! 👋")

    except KeyboardInterrupt:
        return handle_interrupt_exit()

    except Exception as e:
        print_func(colors.error(f"Unexpected error during quiz: {e}"), file=sys.stderr)
        return 1


def run_demo_quiz(
    engine: QuizEngine, auto_answers: Optional[list] = None
) -> QuizSession:
    """
    Run a demo quiz with automatic answers (for testing/demo purposes).

    Args:
        engine: Configured quiz engine
        auto_answers: List of automatic answers to provide

    Returns:
        Completed quiz session
    """
    if auto_answers is None:
        auto_answers = []

    answer_index = 0

    def mock_input(prompt: str) -> str:
        nonlocal answer_index
        if answer_index < len(auto_answers):
            answer = auto_answers[answer_index]
            answer_index += 1
            print(f"{prompt}{answer}")  # Echo the answer
            return answer
        return "demo answer"

    # Run with mocked input by temporarily replacing builtins.input
    import builtins

    original_input = builtins.input
    try:
        builtins.input = mock_input  # type: ignore
        return run_quiz_loop(engine)
    finally:
        builtins.input = original_input  # type: ignore
