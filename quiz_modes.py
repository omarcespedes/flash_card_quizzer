"""
Quiz mode strategy classes implementing the Strategy Pattern.

This module defines the abstract QuizMode interface and concrete implementations
for different card selection strategies: Sequential, Random, and Adaptive.
"""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional, Set

from models import Flashcard


@dataclass
class CardResult:
    """Represents the result of a card attempt."""

    card_index: int
    card: Flashcard
    user_answer: str
    correct_answer: str
    is_correct: bool


class QuizMode(ABC):
    """
    Abstract base class for quiz modes using the Strategy Pattern.

    Each quiz mode defines a different strategy for selecting which card
    to present next during a quiz session.
    """

    def __init__(self, cards: List[Flashcard]) -> None:
        """
        Initialize the quiz mode with a list of flashcards.

        Args:
            cards: List of flashcards for the quiz session
        """
        if not cards:
            raise ValueError("Cannot create quiz mode with empty card list")

        self.cards = cards
        self.total_cards = len(cards)
        self.results: List[CardResult] = []
        self.session_initialized = False

    @abstractmethod
    def initialize_session(self) -> None:
        """
        Initialize the quiz session.

        This method sets up any mode-specific state needed for card selection.
        Must be called before next_card().
        """
        pass

    @abstractmethod
    def next_card(self) -> Optional[Flashcard]:
        """
        Get the next card to present to the user.

        Returns:
            The next Flashcard to present, or None if session is complete

        Raises:
            RuntimeError: If called before initialize_session()
        """
        pass

    @abstractmethod
    def has_remaining_cards(self) -> bool:
        """
        Check if there are more cards to present in this session.

        Returns:
            True if more cards are available, False if session is complete
        """
        pass

    def record_result(
        self, card: Flashcard, user_answer: str, is_correct: bool
    ) -> None:
        """
        Record the result of a card attempt.

        Args:
            card: The flashcard that was attempted
            user_answer: The user's answer
            is_correct: Whether the answer was correct
        """
        if not self.session_initialized:
            raise RuntimeError("Session must be initialized before recording results")

        # Find the card index
        card_index = -1
        for i, deck_card in enumerate(self.cards):
            if deck_card.front == card.front and deck_card.back == card.back:
                card_index = i
                break

        if card_index == -1:
            raise ValueError("Card not found in deck")

        result = CardResult(
            card_index=card_index,
            card=card,
            user_answer=user_answer,
            correct_answer=card.back,
            is_correct=is_correct,
        )

        self.results.append(result)
        self._handle_card_result(result)

    @abstractmethod
    def _handle_card_result(self, result: CardResult) -> None:
        """
        Handle mode-specific logic when a card result is recorded.

        Args:
            result: The result that was just recorded
        """
        pass

    def get_session_summary(self) -> Dict:
        """
        Get summary statistics for the current session.

        Returns:
            Dictionary containing session statistics
        """
        if not self.results:
            return {
                "total_questions": 0,
                "accuracy_percentage": 0.0,
                "missed_terms": [],
            }

        total_questions = len(self.results)
        correct_answers = sum(1 for result in self.results if result.is_correct)
        accuracy = (
            (correct_answers / total_questions) * 100 if total_questions > 0 else 0.0
        )

        # Get cards that were ultimately never answered correctly
        # Track final result for each unique card
        card_final_results = {}
        for result in self.results:
            card_front = result.card.front
            # Keep updating until we get the final result for this card
            card_final_results[card_front] = result.is_correct

        # Only include cards that ended with incorrect answers
        missed_terms = [
            card_front
            for card_front, final_correct in card_final_results.items()
            if not final_correct
        ]

        return {
            "total_questions": total_questions,
            "accuracy_percentage": round(accuracy, 1),
            "missed_terms": missed_terms,
        }


class SequentialMode(QuizMode):
    """
    Sequential quiz mode that presents cards in deterministic order: 1, 2, 3, ... N.
    """

    def __init__(self, cards: List[Flashcard]) -> None:
        super().__init__(cards)
        self.current_index = 0

    def initialize_session(self) -> None:
        """Initialize sequential mode by resetting to first card."""
        self.current_index = 0
        self.session_initialized = True

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card in sequential order."""
        if not self.session_initialized:
            raise RuntimeError("Session must be initialized before getting next card")

        if self.current_index >= self.total_cards:
            return None

        card = self.cards[self.current_index]
        self.current_index += 1
        return card

    def has_remaining_cards(self) -> bool:
        """Check if more cards remain in sequential order."""
        return self.current_index < self.total_cards

    def _handle_card_result(self, result: CardResult) -> None:
        """Sequential mode doesn't need special handling for results."""
        pass


class RandomMode(QuizMode):
    """
    Random quiz mode that shuffles cards and presents them in random order.
    All cards are presented exactly once per session.
    """

    def __init__(
        self, cards: List[Flashcard], random_seed: Optional[int] = None
    ) -> None:
        super().__init__(cards)
        self.random_seed = random_seed
        self.shuffled_indices: List[int] = []
        self.current_position = 0

    def initialize_session(self) -> None:
        """Initialize random mode by shuffling the card order."""
        # Create list of indices and shuffle them
        self.shuffled_indices = list(range(self.total_cards))

        if self.random_seed is not None:
            # Use provided seed for deterministic testing
            rng = random.Random(self.random_seed)
            rng.shuffle(self.shuffled_indices)
        else:
            # Use system random for normal operation
            random.shuffle(self.shuffled_indices)

        self.current_position = 0
        self.session_initialized = True

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card in shuffled order."""
        if not self.session_initialized:
            raise RuntimeError("Session must be initialized before getting next card")

        if self.current_position >= len(self.shuffled_indices):
            return None

        card_index = self.shuffled_indices[self.current_position]
        self.current_position += 1
        return self.cards[card_index]

    def has_remaining_cards(self) -> bool:
        """Check if more cards remain in shuffled order."""
        return self.current_position < len(self.shuffled_indices)

    def _handle_card_result(self, result: CardResult) -> None:
        """Random mode doesn't need special handling for results."""
        pass


class AdaptiveMode(QuizMode):
    """
    Adaptive quiz mode that prioritizes cards the user previously answered incorrectly.
    Wrong cards are repeated sooner while still allowing session progress.
    """

    def __init__(self, cards: List[Flashcard]) -> None:
        super().__init__(cards)
        self.incorrect_cards: Set[int] = set()  # Indices of cards answered incorrectly
        self.remaining_cards: Set[int] = set()  # Indices of cards not yet shown
        self.cards_to_review: List[int] = []  # Queue of cards to show next

    def initialize_session(self) -> None:
        """Initialize adaptive mode with all cards remaining."""
        self.incorrect_cards.clear()
        self.remaining_cards = set(range(self.total_cards))
        self.cards_to_review.clear()
        self.session_initialized = True

    def next_card(self) -> Optional[Flashcard]:
        """Get the next card, prioritizing previously incorrect cards."""
        if not self.session_initialized:
            raise RuntimeError("Session must be initialized before getting next card")

        # If we have cards queued for review, prioritize them
        if self.cards_to_review:
            card_index = self.cards_to_review.pop(0)
            return self.cards[card_index]

        # If no cards to review, get next unshown card
        if self.remaining_cards:
            card_index = min(self.remaining_cards)  # Use min for deterministic order
            self.remaining_cards.remove(card_index)
            return self.cards[card_index]

        # No more cards available
        return None

    def has_remaining_cards(self) -> bool:
        """Check if more cards remain or need review."""
        return bool(self.cards_to_review or self.remaining_cards)

    def _handle_card_result(self, result: CardResult) -> None:
        """Handle adaptive logic for incorrect answers."""
        if not result.is_correct:
            # Add to incorrect set and queue for review
            self.incorrect_cards.add(result.card_index)

            # Schedule for review after showing a few more cards
            # This allows session progress while reinforcing difficult cards
            if result.card_index not in self.cards_to_review:
                self.cards_to_review.append(result.card_index)
