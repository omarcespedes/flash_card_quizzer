"""
Factory for creating quiz mode strategies.

This module implements the Factory Pattern for selecting and instantiating
the appropriate QuizMode strategy based on user input.
"""

from typing import List, Optional, Union

from errors import FlashcardError
from models import Flashcard
from quiz_modes import AdaptiveMode, QuizMode, RandomMode, SequentialMode


class InvalidQuizModeError(FlashcardError):
    """Raised when an invalid quiz mode is requested."""

    def __init__(self, mode: str, available_modes: List[str]) -> None:
        available_str = ", ".join(available_modes)
        technical_msg = f"Invalid quiz mode: '{mode}'"
        user_msg = f"Invalid quiz mode '{mode}'. Available modes: {available_str}"
        super().__init__(technical_msg, user_msg)
        self.mode = mode
        self.available_modes = available_modes


class QuizModeFactory:
    """
    Factory class for creating QuizMode instances.

    This factory uses the Factory Pattern to instantiate the appropriate
    quiz mode strategy based on string input from the user.
    """

    # Registry of available modes
    AVAILABLE_MODES = {
        "sequential": SequentialMode,
        "random": RandomMode,
        "adaptive": AdaptiveMode,
    }

    @classmethod
    def create_mode(
        cls, mode_name: str, cards: List[Flashcard], random_seed: Optional[int] = None
    ) -> QuizMode:
        """
        Create a QuizMode instance based on the mode name.

        Args:
            mode_name: Name of the quiz mode ("sequential", "random", "adaptive")
            cards: List of flashcards for the quiz session
            random_seed: Optional seed for RandomMode (for testing)

        Returns:
            QuizMode instance configured for the requested mode

        Raises:
            InvalidQuizModeError: If the mode name is not supported
            ValueError: If cards list is empty
        """
        if not cards:
            raise ValueError("Cannot create quiz mode with empty card list")

        # Normalize mode name
        mode_name = mode_name.lower().strip()

        # Check if mode is supported
        if mode_name not in cls.AVAILABLE_MODES:
            available_modes = list(cls.AVAILABLE_MODES.keys())
            raise InvalidQuizModeError(mode_name, available_modes)

        # Get the mode class
        mode_class = cls.AVAILABLE_MODES[mode_name]

        # Create instance with appropriate parameters
        if mode_name == "random" and random_seed is not None:
            return mode_class(cards, random_seed=random_seed)
        else:
            return mode_class(cards)

    @classmethod
    def get_available_modes(cls) -> List[str]:
        """
        Get list of available quiz mode names.

        Returns:
            List of supported mode names
        """
        return list(cls.AVAILABLE_MODES.keys())

    @classmethod
    def is_valid_mode(cls, mode_name: str) -> bool:
        """
        Check if a mode name is valid.

        Args:
            mode_name: Mode name to check

        Returns:
            True if mode is supported, False otherwise
        """
        return mode_name.lower().strip() in cls.AVAILABLE_MODES


def create_quiz_mode(
    mode_name: str, cards: List[Flashcard], random_seed: Optional[int] = None
) -> Union[QuizMode, str]:
    """
    Convenience function to create a quiz mode with error handling.

    This function wraps the factory method and returns either a QuizMode
    instance or a user-friendly error message string.

    Args:
        mode_name: Name of the quiz mode
        cards: List of flashcards for the quiz session
        random_seed: Optional seed for RandomMode

    Returns:
        QuizMode instance if successful, error message string if failed
    """
    try:
        return QuizModeFactory.create_mode(mode_name, cards, random_seed)
    except InvalidQuizModeError as e:
        return e.user_message
    except ValueError as e:
        return str(e)
