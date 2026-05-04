"""
Data models for the flashcard application.

This module defines the core data structures used throughout the application.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Flashcard:
    """
    Represents a single flashcard with front and back text.

    This is an immutable data class that ensures flashcards cannot be
    accidentally modified after creation.

    Attributes:
        front: The question or prompt text shown to the user
        back: The answer or explanation text
    """

    front: str
    back: str

    def __post_init__(self) -> None:
        """Validate flashcard data after initialization."""
        if not isinstance(self.front, str) or not self.front.strip():
            raise ValueError("Front text must be a non-empty string")
        if not isinstance(self.back, str) or not self.back.strip():
            raise ValueError("Back text must be a non-empty string")


@dataclass(frozen=True)
class FlashcardDeck:
    """
    Represents a collection of flashcards.

    This immutable data class holds a list of flashcards and provides
    basic information about the deck.

    Attributes:
        cards: List of Flashcard objects
        name: Optional name for the deck
    """

    cards: List[Flashcard]
    name: str = "Untitled Deck"

    def __post_init__(self) -> None:
        """Validate deck data after initialization."""
        if not isinstance(self.cards, list):
            raise ValueError("Cards must be a list")
        if not self.cards:
            raise ValueError("Deck must contain at least one card")
        if not isinstance(self.name, str):
            raise ValueError("Name must be a string")

    @property
    def size(self) -> int:
        """Return the number of cards in the deck."""
        return len(self.cards)
