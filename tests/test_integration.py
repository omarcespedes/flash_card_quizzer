"""
Integration tests for the complete data layer workflow.

These tests verify that the entire data loading, validation, and model creation
process works correctly end-to-end with real files and user-friendly error messages.
"""

import json
import tempfile
from pathlib import Path

import pytest

from errors import (
    EmptyDeckError,
    FileNotFoundError,
    InvalidFieldTypeError,
    InvalidJSONError,
    InvalidStructureError,
    MissingFieldsError,
)
from loader import load_flashcard_data
from models import FlashcardDeck
from validator import validate_and_create_deck


class TestCompleteDataLayerWorkflow:
    """Test the complete data layer from file to model."""

    def test_complete_workflow_array_format(self) -> None:
        """Test complete workflow with array format file."""
        file_path = "tests/data/valid_array_format.json"

        # Load data
        cards_data = load_flashcard_data(file_path)

        # Validate and create deck
        deck = validate_and_create_deck(cards_data, "Array Format Deck")

        # Verify results
        assert isinstance(deck, FlashcardDeck)
        assert deck.name == "Array Format Deck"
        assert deck.size == 3
        assert deck.cards[0].front == "Capital of France?"
        assert deck.cards[0].back == "Paris"

    def test_complete_workflow_object_format(self) -> None:
        """Test complete workflow with object format file."""
        file_path = "tests/data/valid_object_format.json"

        # Load data
        cards_data = load_flashcard_data(file_path)

        # Validate and create deck
        deck = validate_and_create_deck(cards_data)

        # Verify results
        assert isinstance(deck, FlashcardDeck)
        assert deck.name == "Untitled Deck"
        assert deck.size == 2
        assert deck.cards[0].front == "Who wrote Romeo and Juliet?"

    def test_file_not_found_error_message(self) -> None:
        """Test user-friendly error message for missing file."""
        with pytest.raises(FileNotFoundError) as exc_info:
            load_flashcard_data("nonexistent_file.json")

        error = exc_info.value
        assert (
            error.user_message
            == "Could not find the JSON file. Please verify the path and try again."
        )
        # Verify no stack trace details in user message
        assert "FileNotFoundError" not in error.user_message
        assert "Traceback" not in error.user_message

    def test_invalid_json_error_message(self) -> None:
        """Test user-friendly error message for malformed JSON."""
        with pytest.raises(InvalidJSONError) as exc_info:
            load_flashcard_data("tests/data/invalid_json.json")

        error = exc_info.value
        assert (
            error.user_message
            == "The file is not valid JSON. Please fix formatting and try again."
        )
        # Verify no stack trace details in user message
        assert "JSONDecodeError" not in error.user_message
        assert "line" not in error.user_message.lower()

    def test_invalid_structure_error_message(self) -> None:
        """Test user-friendly error message for unsupported structure."""
        with pytest.raises(InvalidStructureError) as exc_info:
            load_flashcard_data("tests/data/missing_cards_key.json")

        error = exc_info.value
        assert (
            error.user_message
            == "Unsupported JSON structure. Use either a card array or "
            'an object with a "cards" array.'
        )
        # Verify actionable guidance is provided
        assert "array" in error.user_message
        assert "cards" in error.user_message

    def test_missing_fields_error_message(self) -> None:
        """Test user-friendly error message for missing fields."""
        file_path = "tests/data/missing_fields.json"
        cards_data = load_flashcard_data(file_path)

        with pytest.raises(MissingFieldsError) as exc_info:
            validate_and_create_deck(cards_data)

        error = exc_info.value
        assert (
            error.user_message
            == 'One or more cards are missing required fields: "front" and "back".'
        )
        # Verify clear field requirements
        assert "front" in error.user_message
        assert "back" in error.user_message

    def test_invalid_field_types_error_message(self) -> None:
        """Test user-friendly error message for invalid field types."""
        file_path = "tests/data/invalid_types.json"
        cards_data = load_flashcard_data(file_path)

        with pytest.raises(InvalidFieldTypeError) as exc_info:
            validate_and_create_deck(cards_data)

        error = exc_info.value
        assert (
            error.user_message
            == 'Card fields "front" and "back" must be non-empty strings.'
        )
        # Verify clear type requirements
        assert "non-empty strings" in error.user_message

    def test_empty_deck_error_message(self) -> None:
        """Test user-friendly error message for empty deck."""
        file_path = "tests/data/empty_deck.json"
        cards_data = load_flashcard_data(file_path)

        with pytest.raises(EmptyDeckError) as exc_info:
            validate_and_create_deck(cards_data)

        error = exc_info.value
        assert error.user_message == "The deck must contain at least one flashcard."


class TestTemporaryFileCreation:
    """Test with dynamically created files to verify edge cases."""

    def test_create_and_process_temporary_file(self) -> None:
        """Test creating and processing a temporary file."""
        # Create temporary file with valid data
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            data = [
                {"front": "Temp Question 1", "back": "Temp Answer 1"},
                {"front": "Temp Question 2", "back": "Temp Answer 2"},
            ]
            json.dump(data, temp_file)
            temp_path = temp_file.name

        try:
            # Test complete workflow
            cards_data = load_flashcard_data(temp_path)
            deck = validate_and_create_deck(cards_data, "Temporary Deck")

            assert deck.size == 2
            assert deck.name == "Temporary Deck"
            assert "Temp Question 1" in deck.cards[0].front

        finally:
            # Clean up
            Path(temp_path).unlink()

    def test_process_file_with_unicode_characters(self) -> None:
        """Test processing file with Unicode characters."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False, encoding="utf-8"
        ) as temp_file:
            data = [
                {"front": "¿Cuál es la capital de España?", "back": "Madrid"},
                {"front": "什么是世界上最高的山？", "back": "珠穆朗玛峰"},
            ]
            json.dump(data, temp_file, ensure_ascii=False)
            temp_path = temp_file.name

        try:
            # Test complete workflow with Unicode
            cards_data = load_flashcard_data(temp_path)
            deck = validate_and_create_deck(cards_data, "Unicode Deck")

            assert deck.size == 2
            assert "España" in deck.cards[0].front
            assert "珠穆朗玛峰" in deck.cards[1].back

        finally:
            # Clean up
            Path(temp_path).unlink()

    def test_process_file_with_mixed_valid_invalid_cards(self) -> None:
        """Test that processing stops at first invalid card."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            data = [
                {"front": "Valid card", "back": "Valid answer"},
                {"front": "Invalid card"},  # Missing back - should fail here
                {"front": "Another card", "back": "Another answer"},
            ]
            json.dump(data, temp_file)
            temp_path = temp_file.name

        try:
            cards_data = load_flashcard_data(temp_path)

            # Should fail on the second card (index 1)
            with pytest.raises(MissingFieldsError) as exc_info:
                validate_and_create_deck(cards_data)

            assert exc_info.value.card_index == 1

        finally:
            # Clean up
            Path(temp_path).unlink()
