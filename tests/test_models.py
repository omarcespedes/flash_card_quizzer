"""
Tests for the models module.
"""

import pytest

from models import Flashcard, FlashcardDeck


class TestFlashcard:
    """Test cases for the Flashcard model."""

    def test_create_valid_flashcard(self) -> None:
        """Test creating a valid flashcard."""
        card = Flashcard(front="Question", back="Answer")
        assert card.front == "Question"
        assert card.back == "Answer"

    def test_flashcard_immutability(self) -> None:
        """Test that flashcards are immutable."""
        card = Flashcard(front="Question", back="Answer")
        with pytest.raises(AttributeError):
            card.front = "New Question"  # type: ignore

    def test_create_flashcard_with_whitespace(self) -> None:
        """Test creating flashcard with whitespace padding."""
        card = Flashcard(front="  Question  ", back="  Answer  ")
        assert card.front == "  Question  "
        assert card.back == "  Answer  "

    def test_empty_front_raises_error(self) -> None:
        """Test that empty front text raises ValueError."""
        with pytest.raises(ValueError, match="Front text must be a non-empty string"):
            Flashcard(front="", back="Answer")

    def test_empty_back_raises_error(self) -> None:
        """Test that empty back text raises ValueError."""
        with pytest.raises(ValueError, match="Back text must be a non-empty string"):
            Flashcard(front="Question", back="")

    def test_whitespace_only_front_raises_error(self) -> None:
        """Test that whitespace-only front text raises ValueError."""
        with pytest.raises(ValueError, match="Front text must be a non-empty string"):
            Flashcard(front="   ", back="Answer")

    def test_whitespace_only_back_raises_error(self) -> None:
        """Test that whitespace-only back text raises ValueError."""
        with pytest.raises(ValueError, match="Back text must be a non-empty string"):
            Flashcard(front="Question", back="   ")

    def test_non_string_front_raises_error(self) -> None:
        """Test that non-string front text raises ValueError."""
        with pytest.raises(ValueError, match="Front text must be a non-empty string"):
            Flashcard(front=123, back="Answer")  # type: ignore

    def test_non_string_back_raises_error(self) -> None:
        """Test that non-string back text raises ValueError."""
        with pytest.raises(ValueError, match="Back text must be a non-empty string"):
            Flashcard(front="Question", back=None)  # type: ignore


class TestFlashcardDeck:
    """Test cases for the FlashcardDeck model."""

    def test_create_valid_deck(self) -> None:
        """Test creating a valid deck."""
        cards = [Flashcard(front="Q1", back="A1"), Flashcard(front="Q2", back="A2")]
        deck = FlashcardDeck(cards=cards, name="Test Deck")
        assert deck.name == "Test Deck"
        assert len(deck.cards) == 2
        assert deck.size == 2

    def test_deck_with_default_name(self) -> None:
        """Test creating deck with default name."""
        cards = [Flashcard(front="Q1", back="A1")]
        deck = FlashcardDeck(cards=cards)
        assert deck.name == "Untitled Deck"

    def test_deck_immutability(self) -> None:
        """Test that decks are immutable."""
        cards = [Flashcard(front="Q1", back="A1")]
        deck = FlashcardDeck(cards=cards)
        with pytest.raises(AttributeError):
            deck.name = "New Name"  # type: ignore

    def test_empty_deck_raises_error(self) -> None:
        """Test that empty deck raises ValueError."""
        with pytest.raises(ValueError, match="Deck must contain at least one card"):
            FlashcardDeck(cards=[])

    def test_non_list_cards_raises_error(self) -> None:
        """Test that non-list cards raises ValueError."""
        with pytest.raises(ValueError, match="Cards must be a list"):
            FlashcardDeck(cards="not a list")  # type: ignore

    def test_non_string_name_raises_error(self) -> None:
        """Test that non-string name raises ValueError."""
        cards = [Flashcard(front="Q1", back="A1")]
        with pytest.raises(ValueError, match="Name must be a string"):
            FlashcardDeck(cards=cards, name=123)  # type: ignore

    def test_deck_size_property(self) -> None:
        """Test the size property returns correct count."""
        cards = [
            Flashcard(front="Q1", back="A1"),
            Flashcard(front="Q2", back="A2"),
            Flashcard(front="Q3", back="A3"),
        ]
        deck = FlashcardDeck(cards=cards)
        assert deck.size == 3
