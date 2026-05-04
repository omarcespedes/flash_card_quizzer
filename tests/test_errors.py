"""
Tests for the errors module.
"""


from errors import (
    EmptyDeckError,
    FileNotFoundError,
    FlashcardError,
    InvalidFieldTypeError,
    InvalidJSONError,
    InvalidStructureError,
    MissingFieldsError,
)


class TestFlashcardError:
    """Test cases for the base FlashcardError class."""

    def test_basic_error(self) -> None:
        """Test basic error creation."""
        error = FlashcardError("Technical message")
        assert str(error) == "Technical message"
        assert error.user_message == "Technical message"

    def test_error_with_user_message(self) -> None:
        """Test error with separate user message."""
        error = FlashcardError("Technical message", "User-friendly message")
        assert str(error) == "Technical message"
        assert error.user_message == "User-friendly message"


class TestFileNotFoundError:
    """Test cases for FileNotFoundError."""

    def test_file_not_found_error(self) -> None:
        """Test FileNotFoundError creation and messages."""
        error = FileNotFoundError("/path/to/file.json")
        assert "JSON file not found: /path/to/file.json" in str(error)
        assert (
            error.user_message
            == "Could not find the JSON file. Please verify the path and try again."
        )
        assert error.file_path == "/path/to/file.json"


class TestInvalidJSONError:
    """Test cases for InvalidJSONError."""

    def test_invalid_json_error(self) -> None:
        """Test InvalidJSONError creation and messages."""
        error = InvalidJSONError("/path/to/file.json", "Unexpected token")
        assert "Invalid JSON in file /path/to/file.json: Unexpected token" in str(error)
        assert (
            error.user_message
            == "The file is not valid JSON. Please fix formatting and try again."
        )
        assert error.file_path == "/path/to/file.json"
        assert error.original_error == "Unexpected token"


class TestInvalidStructureError:
    """Test cases for InvalidStructureError."""

    def test_invalid_structure_error(self) -> None:
        """Test InvalidStructureError creation and messages."""
        error = InvalidStructureError("string")
        assert "Unsupported JSON structure: string" in str(error)
        assert (
            error.user_message
            == 'Unsupported JSON structure. Use either a card array or '
            'an object with a "cards" array.'
        )
        assert error.structure_type == "string"


class TestMissingFieldsError:
    """Test cases for MissingFieldsError."""

    def test_missing_fields_error(self) -> None:
        """Test MissingFieldsError creation and messages."""
        error = MissingFieldsError(["front", "back"])
        assert 'Missing required fields: "front", "back"' in str(error)
        assert (
            error.user_message
            == 'One or more cards are missing required fields: "front" and "back".'
        )
        assert error.missing_fields == ["front", "back"]
        assert error.card_index is None

    def test_missing_fields_error_with_index(self) -> None:
        """Test MissingFieldsError with card index."""
        error = MissingFieldsError(["front"], 2)
        assert 'Card 2 missing required fields: "front"' in str(error)
        assert error.card_index == 2


class TestInvalidFieldTypeError:
    """Test cases for InvalidFieldTypeError."""

    def test_invalid_field_type_error(self) -> None:
        """Test InvalidFieldTypeError creation and messages."""
        error = InvalidFieldTypeError("front", "int")
        assert "Field 'front' has invalid type: int" in str(error)
        assert (
            error.user_message
            == 'Card fields "front" and "back" must be non-empty strings.'
        )
        assert error.field_name == "front"
        assert error.actual_type == "int"
        assert error.card_index is None

    def test_invalid_field_type_error_with_index(self) -> None:
        """Test InvalidFieldTypeError with card index."""
        error = InvalidFieldTypeError("back", "NoneType", 1)
        assert "Card 1 field 'back' has invalid type: NoneType" in str(error)
        assert error.card_index == 1


class TestEmptyDeckError:
    """Test cases for EmptyDeckError."""

    def test_empty_deck_error(self) -> None:
        """Test EmptyDeckError creation and messages."""
        error = EmptyDeckError()
        assert "Deck contains no cards" in str(error)
        assert error.user_message == "The deck must contain at least one flashcard."
