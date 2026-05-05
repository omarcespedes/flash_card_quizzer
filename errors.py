"""
Custom exception classes for the flashcard application.

This module defines user-friendly exceptions that provide clear, actionable
error messages without exposing technical details or stack traces to end users.
"""

from typing import List, Optional


class FlashcardError(Exception):
    """Base exception class for all flashcard-related errors."""

    def __init__(self, message: str, user_message: Optional[str] = None) -> None:
        """
        Initialize a flashcard error.

        Args:
            message: Technical error message for developers/logs
            user_message: User-friendly message for display
        """
        super().__init__(message)
        self.user_message = user_message or message


class FileNotFoundError(FlashcardError):
    """Raised when the JSON file cannot be found."""

    def __init__(self, file_path: str) -> None:
        technical_msg = f"JSON file not found: {file_path}"
        user_msg = "Could not find the JSON file. Please verify the path and try again."
        super().__init__(technical_msg, user_msg)
        self.file_path = file_path


class InvalidJSONError(FlashcardError):
    """Raised when the file contains malformed JSON."""

    def __init__(self, file_path: str, original_error: str) -> None:
        technical_msg = f"Invalid JSON in file {file_path}: {original_error}"
        user_msg = "The file is not valid JSON. Please fix formatting and try again."
        super().__init__(technical_msg, user_msg)
        self.file_path = file_path
        self.original_error = original_error


class InvalidStructureError(FlashcardError):
    """Raised when JSON has an unsupported top-level structure."""

    def __init__(self, structure_type: str) -> None:
        technical_msg = f"Unsupported JSON structure: {structure_type}"
        user_msg = (
            "Unsupported JSON structure. Use either a card array or "
            'an object with a "cards" array.'
        )
        super().__init__(technical_msg, user_msg)
        self.structure_type = structure_type


class MissingFieldsError(FlashcardError):
    """Raised when cards are missing required fields."""

    def __init__(
        self, missing_fields: List[str], card_index: Optional[int] = None
    ) -> None:
        fields_str = ", ".join(f'"{field}"' for field in missing_fields)
        if card_index is not None:
            technical_msg = f"Card {card_index} missing required fields: {fields_str}"
        else:
            technical_msg = f"Missing required fields: {fields_str}"
        user_msg = 'One or more cards are missing required fields: "front" and "back".'
        super().__init__(technical_msg, user_msg)
        self.missing_fields = missing_fields
        self.card_index = card_index


class InvalidFieldTypeError(FlashcardError):
    """Raised when card fields have invalid types or empty values."""

    def __init__(
        self, field_name: str, actual_type: str, card_index: Optional[int] = None
    ) -> None:
        if card_index is not None:
            technical_msg = (
                f"Card {card_index} field '{field_name}' has invalid type: "
                f"{actual_type}"
            )
        else:
            technical_msg = f"Field '{field_name}' has invalid type: {actual_type}"
        user_msg = 'Card fields "front" and "back" must be non-empty strings.'
        super().__init__(technical_msg, user_msg)
        self.field_name = field_name
        self.actual_type = actual_type
        self.card_index = card_index


class EmptyDeckError(FlashcardError):
    """Raised when the deck contains no cards."""

    def __init__(self) -> None:
        technical_msg = "Deck contains no cards"
        user_msg = "The deck must contain at least one flashcard."
        super().__init__(technical_msg, user_msg)
