"""
Quiz engine that orchestrates the flashcard quiz experience.

This module implements the main QuizEngine class that coordinates the quiz flow
using the Strategy Pattern for different quiz modes.
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from models import Flashcard
from quiz_factory import QuizModeFactory, create_quiz_mode
from quiz_modes import QuizMode


@dataclass
class QuizSession:
    """Represents a completed quiz session with results."""

    mode_name: str
    total_questions: int
    accuracy_percentage: float
    missed_terms: List[str]
    completed: bool = True


class QuizEngine:
    """
    Main quiz engine that orchestrates the flashcard quiz experience.

    The engine uses composition with QuizMode strategies to handle different
    quiz behaviors while maintaining the core interaction loop.
    """

    def __init__(self, cards: List[Flashcard]) -> None:
        """
        Initialize the quiz engine with flashcards.

        Args:
            cards: List of flashcards for quizzing

        Raises:
            ValueError: If cards list is empty
        """
        if not cards:
            raise ValueError("Cannot create quiz engine with empty card list")

        self.cards = cards
        self.mode: Optional[QuizMode] = None
        self.current_session: Optional[QuizSession] = None

    def set_mode(self, mode_name: str, random_seed: Optional[int] = None) -> bool:
        """
        Set the quiz mode for the session.

        Args:
            mode_name: Name of the quiz mode ("sequential", "random", "adaptive")
            random_seed: Optional seed for RandomMode (for testing)

        Returns:
            True if mode was set successfully, False otherwise
        """
        result = create_quiz_mode(mode_name, self.cards, random_seed)

        if isinstance(result, str):
            # Error occurred, result is error message
            return False

        self.mode = result
        return True

    def get_mode_error(self, mode_name: str) -> str:
        """
        Get the error message for an invalid mode.

        Args:
            mode_name: Name of the mode that failed

        Returns:
            User-friendly error message
        """
        result = create_quiz_mode(mode_name, self.cards)
        if isinstance(result, str):
            return result
        return "Unknown error occurred"

    def start_session(self) -> bool:
        """
        Start a new quiz session.

        Returns:
            True if session started successfully, False if no mode is set
        """
        if self.mode is None:
            return False

        self.mode.initialize_session()
        self.current_session = None  # Will be created when session ends
        return True

    def get_next_card(self) -> Optional[Flashcard]:
        """
        Get the next card to present to the user.

        Returns:
            Next flashcard to present, or None if session is complete

        Raises:
            RuntimeError: If no mode is set or session not started
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        return self.mode.next_card()

    def has_more_cards(self) -> bool:
        """
        Check if there are more cards in the current session.

        Returns:
            True if more cards are available, False if session is complete

        Raises:
            RuntimeError: If no mode is set
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        return self.mode.has_remaining_cards()

    def submit_answer(self, card: Flashcard, user_answer: str) -> bool:
        """
        Submit an answer for a card and get immediate feedback.

        Args:
            card: The flashcard being answered
            user_answer: The user's answer

        Returns:
            True if answer is correct (case-insensitive), False otherwise

        Raises:
            RuntimeError: If no mode is set
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        # Perform case-insensitive comparison
        correct_answer = card.back.strip()
        user_answer_normalized = user_answer.strip()
        is_correct = correct_answer.lower() == user_answer_normalized.lower()

        # Record the result in the mode
        self.mode.record_result(card, user_answer, is_correct)

        return is_correct

    def get_session_summary(self) -> Dict:
        """
        Get summary statistics for the current session.

        Returns:
            Dictionary containing session statistics

        Raises:
            RuntimeError: If no mode is set
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        return self.mode.get_session_summary()

    def end_session(self) -> QuizSession:
        """
        End the current quiz session and return results.

        Returns:
            QuizSession object with complete session results

        Raises:
            RuntimeError: If no mode is set
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        summary = self.get_session_summary()
        mode_name = self.mode.__class__.__name__.replace("Mode", "").lower()

        session = QuizSession(
            mode_name=mode_name,
            total_questions=summary["total_questions"],
            accuracy_percentage=summary["accuracy_percentage"],
            missed_terms=summary["missed_terms"],
            completed=True,
        )

        self.current_session = session
        return session

    def run_interactive_session(
        self,
        input_function: Callable[[str], str] = input,
        print_function: Callable[[str], None] = print,
    ) -> QuizSession:
        """
        Run a complete interactive quiz session.

        This method orchestrates the entire quiz flow: presenting cards,
        accepting answers, providing feedback, and showing final results.

        Args:
            input_function: Function to get user input (default: built-in input)
            print_function: Function to display output (default: built-in print)

        Returns:
            QuizSession object with complete results

        Raises:
            RuntimeError: If no mode is set or session not started
        """
        if self.mode is None:
            raise RuntimeError("No quiz mode set")

        if not self.start_session():
            raise RuntimeError("Failed to start session")

        print_function(
            f"Starting {self.mode.__class__.__name__.replace('Mode', '')} mode quiz!"
        )
        print_function(f"Total cards: {len(self.cards)}")
        print_function("=" * 50)

        # Main quiz loop
        while self.has_more_cards():
            card = self.get_next_card()
            if card is None:
                break

            # Present the card
            print_function(f"\nQuestion: {card.front}")
            user_answer = input_function("Your answer: ")

            # Check answer and provide feedback
            is_correct = self.submit_answer(card, user_answer)

            if is_correct:
                print_function("✓ Correct!")
            else:
                print_function(f"✗ Incorrect. The answer is: {card.back}")

        # Show session summary
        session = self.end_session()
        self._print_session_summary(session, print_function)

        return session

    def _print_session_summary(
        self, session: QuizSession, print_function: Callable[[str], None]
    ) -> None:
        """
        Print the session summary in a formatted way.

        Args:
            session: The completed quiz session
            print_function: Function to display output
        """
        print_function("\n" + "=" * 50)
        print_function("QUIZ COMPLETE!")
        print_function("=" * 50)
        print_function(f"Mode: {session.mode_name.title()}")
        print_function(f"Total Questions: {session.total_questions}")
        print_function(f"Accuracy: {session.accuracy_percentage}%")

        if session.missed_terms:
            print_function(f"\nTerms to review ({len(session.missed_terms)}):")
            for term in session.missed_terms:
                print_function(f"  • {term}")
        else:
            print_function("\n🎉 Perfect score! You got all questions correct!")

    def get_available_modes(self) -> List[str]:
        """
        Get list of available quiz modes.

        Returns:
            List of supported mode names
        """
        return QuizModeFactory.get_available_modes()
