"""
Tests for the loader module.
"""


import pytest

from errors import FileNotFoundError, InvalidJSONError, InvalidStructureError
from loader import load_flashcard_data, load_json_file, normalize_json_structure


class TestLoadJSONFile:
    """Test cases for load_json_file function."""

    def test_load_valid_json_array(self) -> None:
        """Test loading valid array format JSON."""
        file_path = "tests/data/valid_array_format.json"
        data = load_json_file(file_path)
        assert isinstance(data, list)
        assert len(data) == 3
        assert data[0]["front"] == "Capital of France?"

    def test_load_valid_json_object(self) -> None:
        """Test loading valid object format JSON."""
        file_path = "tests/data/valid_object_format.json"
        data = load_json_file(file_path)
        assert isinstance(data, dict)
        assert "cards" in data
        assert len(data["cards"]) == 2

    def test_load_nonexistent_file_raises_error(self) -> None:
        """Test that loading nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError) as exc_info:
            load_json_file("nonexistent_file.json")

        assert exc_info.value.file_path == "nonexistent_file.json"
        assert "Could not find the JSON file" in exc_info.value.user_message

    def test_load_invalid_json_raises_error(self) -> None:
        """Test that malformed JSON raises InvalidJSONError."""
        file_path = "tests/data/invalid_json.json"
        with pytest.raises(InvalidJSONError) as exc_info:
            load_json_file(file_path)

        assert exc_info.value.file_path == file_path
        assert "The file is not valid JSON" in exc_info.value.user_message


class TestNormalizeJSONStructure:
    """Test cases for normalize_json_structure function."""

    def test_normalize_array_format(self) -> None:
        """Test normalizing array format data."""
        data = [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]
        result = normalize_json_structure(data)
        assert result == data
        assert isinstance(result, list)
        assert len(result) == 2

    def test_normalize_object_format(self) -> None:
        """Test normalizing object format data."""
        data = {"cards": [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}]}
        result = normalize_json_structure(data)
        assert result == data["cards"]
        assert isinstance(result, list)
        assert len(result) == 2

    def test_normalize_object_without_cards_key_raises_error(self) -> None:
        """Test that object without 'cards' key raises InvalidStructureError."""
        data = {"flashcards": [{"front": "Q1", "back": "A1"}]}
        with pytest.raises(InvalidStructureError) as exc_info:
            normalize_json_structure(data)

        assert "must contain a 'cards' key" in str(exc_info.value)
        assert "Use either a card array or an object" in exc_info.value.user_message

    def test_normalize_object_with_non_list_cards_raises_error(self) -> None:
        """Test that object with non-list 'cards' value raises InvalidStructureError."""
        data = {"cards": "not a list"}
        with pytest.raises(InvalidStructureError) as exc_info:
            normalize_json_structure(data)

        assert "'cards' field must be a list" in str(exc_info.value)

    def test_normalize_string_raises_error(self) -> None:
        """Test that string input raises InvalidStructureError."""
        with pytest.raises(InvalidStructureError) as exc_info:
            normalize_json_structure("not valid structure")

        assert "Top-level JSON must be an array or object, got str" in str(
            exc_info.value
        )

    def test_normalize_number_raises_error(self) -> None:
        """Test that number input raises InvalidStructureError."""
        with pytest.raises(InvalidStructureError) as exc_info:
            normalize_json_structure(123)

        assert "Top-level JSON must be an array or object, got int" in str(
            exc_info.value
        )

    def test_normalize_null_raises_error(self) -> None:
        """Test that null input raises InvalidStructureError."""
        with pytest.raises(InvalidStructureError) as exc_info:
            normalize_json_structure(None)

        assert "Top-level JSON must be an array or object, got NoneType" in str(
            exc_info.value
        )


class TestLoadFlashcardData:
    """Test cases for load_flashcard_data function."""

    def test_load_array_format_file(self) -> None:
        """Test loading array format file end-to-end."""
        file_path = "tests/data/valid_array_format.json"
        data = load_flashcard_data(file_path)
        assert isinstance(data, list)
        assert len(data) == 3
        assert data[0]["front"] == "Capital of France?"
        assert data[0]["back"] == "Paris"

    def test_load_object_format_file(self) -> None:
        """Test loading object format file end-to-end."""
        file_path = "tests/data/valid_object_format.json"
        data = load_flashcard_data(file_path)
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["front"] == "Who wrote Romeo and Juliet?"
        assert data[0]["back"] == "William Shakespeare"

    def test_load_nonexistent_file(self) -> None:
        """Test loading nonexistent file propagates FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_flashcard_data("nonexistent.json")

    def test_load_malformed_json(self) -> None:
        """Test loading malformed JSON propagates InvalidJSONError."""
        with pytest.raises(InvalidJSONError):
            load_flashcard_data("tests/data/invalid_json.json")

    def test_load_unsupported_structure(self) -> None:
        """Test loading unsupported structure propagates InvalidStructureError."""
        with pytest.raises(InvalidStructureError):
            load_flashcard_data("tests/data/missing_cards_key.json")
