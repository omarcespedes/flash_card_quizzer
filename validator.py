"""
Validation module for flashcard data.

This module provides functions to validate flashcard data structure and content,
ensuring all cards meet the required schema before creating model instances.
"""

from typing import Any, Dict, List

from errors import EmptyDeckError, InvalidFieldTypeError, MissingFieldsError
from models import Flashcard, FlashcardDeck


def validate_card_schema(card_data: Dict[str, Any], card_index: int) -> None:
    """
    Validate a single card's schema and field types.

    Args:
        card_data: Dictionary containing card data
        card_index: Index of the card for error reporting

    Raises:
        MissingFieldsError: If required fields are missing
        InvalidFieldTypeError: If field types are invalid
    """
    required_fields = ["front", "back"]
    missing_fields = []

    # Check for missing fields
    for field in required_fields:
        if field not in card_data:
            missing_fields.append(field)

    if missing_fields:
        raise MissingFieldsError(missing_fields, card_index)

    # Validate field types and content
    for field in required_fields:
        value = card_data[field]

        # Check if value is a string
        if not isinstance(value, str):
            raise InvalidFieldTypeError(field, type(value).__name__, card_index)

        # Check if string is not empty (after stripping whitespace)
        if not value.strip():
            raise InvalidFieldTypeError(field, "empty string", card_index)


def validate_cards_list(cards_data: List[Dict[str, Any]]) -> None:
    """
    Validate a list of card dictionaries.

    Args:
        cards_data: List of card dictionaries to validate

    Raises:
        EmptyDeckError: If the cards list is empty
        MissingFieldsError: If any card is missing required fields
        InvalidFieldTypeError: If any card has invalid field types
    """
    if not cards_data:
        raise EmptyDeckError()

    # Validate each card
    for index, card_data in enumerate(cards_data):
        # Ensure card_data is a dictionary
        if not isinstance(card_data, dict):
            raise InvalidFieldTypeError("card", type(card_data).__name__, index)

        validate_card_schema(card_data, index)


def create_flashcards(cards_data: List[Dict[str, Any]]) -> List[Flashcard]:
    """
    Create Flashcard objects from validated card data.

    Args:
        cards_data: List of validated card dictionaries

    Returns:
        List of Flashcard objects

    Raises:
        ValueError: If card data is invalid (should not happen after validation)
    """
    flashcards = []

    for card_data in cards_data:
        # Extract and clean the text fields
        front = card_data["front"].strip()
        back = card_data["back"].strip()

        # Create flashcard (this may raise ValueError for invalid data)
        flashcard = Flashcard(front=front, back=back)
        flashcards.append(flashcard)

    return flashcards


def validate_and_create_deck(
    cards_data: List[Dict[str, Any]], deck_name: str = "Untitled Deck"
) -> FlashcardDeck:
    """
    Validate card data and create a FlashcardDeck.

    This is the main entry point for validation. It performs complete validation
    of the cards data and creates a FlashcardDeck object.

    Args:
        cards_data: List of card dictionaries to validate and convert
        deck_name: Optional name for the deck

    Returns:
        FlashcardDeck object containing validated flashcards

    Raises:
        EmptyDeckError: If the cards list is empty
        MissingFieldsError: If any card is missing required fields
        InvalidFieldTypeError: If any card has invalid field types
    """
    # Validate the cards structure and content
    validate_cards_list(cards_data)

    # Create flashcard objects
    flashcards = create_flashcards(cards_data)

    # Create and return the deck
    return FlashcardDeck(cards=flashcards, name=deck_name)
