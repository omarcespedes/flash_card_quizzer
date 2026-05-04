"""
Tests for the validator module.
"""

from typing import Any, List

import pytest

from errors import EmptyDeckError, InvalidFieldTypeError, MissingFieldsError
from models import Flashcard, FlashcardDeck
from validator import (
    create_flashcards,
    validate_and_create_deck,
    validate_card_schema,
    validate_cards_list,
)


class TestValidateCardSchema:
    """Test cases for validate_card_schema function."""

    def test_validate_valid_card(self) -> None:
        """Test validating a valid card."""
        card_data = {"front": "Question", "back": "Answer"}
        # Should not raise any exception
        validate_card_schema(card_data, 0)

    def test_validate_card_with_extra_fields(self) -> None:
        """Test validating card with extra fields (should be allowed)."""
        card_data = {"front": "Question", "back": "Answer", "category": "Math"}
        # Should not raise any exception
        validate_card_schema(card_data, 0)

    def test_validate_card_missing_front(self) -> None:
        """Test validating card missing front field."""
        card_data = {"back": "Answer"}
        with pytest.raises(MissingFieldsError) as exc_info:
            validate_card_schema(card_data, 1)

        assert "front" in exc_info.value.missing_fields
        assert exc_info.value.card_index == 1

    def test_validate_card_missing_back(self) -> None:
        """Test validating card missing back field."""
        card_data = {"front": "Question"}
        with pytest.raises(MissingFieldsError) as exc_info:
            validate_card_schema(card_data, 2)

        assert "back" in exc_info.value.missing_fields
        assert exc_info.value.card_index == 2

    def test_validate_card_missing_both_fields(self) -> None:
        """Test validating card missing both required fields."""
        card_data = {"category": "Math"}
        with pytest.raises(MissingFieldsError) as exc_info:
            validate_card_schema(card_data, 0)

        assert "front" in exc_info.value.missing_fields
        assert "back" in exc_info.value.missing_fields
        assert len(exc_info.value.missing_fields) == 2

    def test_validate_card_non_string_front(self) -> None:
        """Test validating card with non-string front field."""
        card_data = {"front": 123, "back": "Answer"}
        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_card_schema(card_data, 0)

        assert exc_info.value.field_name == "front"
        assert exc_info.value.actual_type == "int"
        assert exc_info.value.card_index == 0

    def test_validate_card_non_string_back(self) -> None:
        """Test validating card with non-string back field."""
        card_data = {"front": "Question", "back": None}
        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_card_schema(card_data, 1)

        assert exc_info.value.field_name == "back"
        assert exc_info.value.actual_type == "NoneType"

    def test_validate_card_empty_front(self) -> None:
        """Test validating card with empty front field."""
        card_data = {"front": "", "back": "Answer"}
        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_card_schema(card_data, 0)

        assert exc_info.value.field_name == "front"
        assert exc_info.value.actual_type == "empty string"

    def test_validate_card_whitespace_only_back(self) -> None:
        """Test validating card with whitespace-only back field."""
        card_data = {"front": "Question", "back": "   "}
        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_card_schema(card_data, 0)

        assert exc_info.value.field_name == "back"
        assert exc_info.value.actual_type == "empty string"


class TestValidateCardsList:
    """Test cases for validate_cards_list function."""

    def test_validate_valid_cards_list(self) -> None:
        """Test validating a valid list of cards."""
        cards_data = [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]
        # Should not raise any exception
        validate_cards_list(cards_data)

    def test_validate_empty_cards_list(self) -> None:
        """Test validating empty cards list."""
        with pytest.raises(EmptyDeckError):
            validate_cards_list([])

    def test_validate_cards_list_with_invalid_card(self) -> None:
        """Test validating cards list with one invalid card."""
        cards_data = [{"front": "Q1", "back": "A1"}, {"front": "Q2"}]  # Missing back
        with pytest.raises(MissingFieldsError) as exc_info:
            validate_cards_list(cards_data)

        assert exc_info.value.card_index == 1

    def test_validate_cards_list_non_dict_card(self) -> None:
        """Test validating cards list with non-dictionary card."""
        cards_data: List[Any] = [{"front": "Q1", "back": "A1"}, "not a dictionary"]
        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_cards_list(cards_data)

        assert exc_info.value.field_name == "card"
        assert exc_info.value.actual_type == "str"
        assert exc_info.value.card_index == 1


class TestCreateFlashcards:
    """Test cases for create_flashcards function."""

    def test_create_flashcards_from_valid_data(self) -> None:
        """Test creating flashcards from valid data."""
        cards_data = [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]
        flashcards = create_flashcards(cards_data)

        assert len(flashcards) == 2
        assert all(isinstance(card, Flashcard) for card in flashcards)
        assert flashcards[0].front == "Q1"
        assert flashcards[0].back == "A1"

    def test_create_flashcards_strips_whitespace(self) -> None:
        """Test that flashcard creation strips whitespace."""
        cards_data = [{"front": "  Q1  ", "back": "  A1  "}]
        flashcards = create_flashcards(cards_data)

        assert flashcards[0].front == "Q1"
        assert flashcards[0].back == "A1"

    def test_create_flashcards_with_extra_fields(self) -> None:
        """Test creating flashcards ignores extra fields."""
        cards_data = [
            {"front": "Q1", "back": "A1", "category": "Math", "difficulty": "Easy"}
        ]
        flashcards = create_flashcards(cards_data)

        assert len(flashcards) == 1
        assert flashcards[0].front == "Q1"
        assert flashcards[0].back == "A1"


class TestValidateAndCreateDeck:
    """Test cases for validate_and_create_deck function."""

    def test_create_deck_from_valid_data(self) -> None:
        """Test creating deck from valid card data."""
        cards_data = [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]
        deck = validate_and_create_deck(cards_data, "Test Deck")

        assert isinstance(deck, FlashcardDeck)
        assert deck.name == "Test Deck"
        assert deck.size == 2
        assert len(deck.cards) == 2

    def test_create_deck_with_default_name(self) -> None:
        """Test creating deck with default name."""
        cards_data = [{"front": "Q1", "back": "A1"}]
        deck = validate_and_create_deck(cards_data)

        assert deck.name == "Untitled Deck"

    def test_create_deck_from_empty_data(self) -> None:
        """Test creating deck from empty data raises EmptyDeckError."""
        with pytest.raises(EmptyDeckError):
            validate_and_create_deck([])

    def test_create_deck_from_invalid_data(self) -> None:
        """Test creating deck from invalid data raises appropriate error."""
        cards_data = [{"front": "Q1", "back": "A1"}, {"front": "Q2"}]  # Missing back
        with pytest.raises(MissingFieldsError):
            validate_and_create_deck(cards_data)

    def test_create_deck_validation_failure_propagates(self) -> None:
        """Test that validation failures propagate correctly."""
        cards_data = [{"front": 123, "back": "A1"}]  # Invalid type
        with pytest.raises(InvalidFieldTypeError):
            validate_and_create_deck(cards_data)
