#!/usr/bin/env python3
"""
Demo script for the flashcard data layer.

This script demonstrates the complete data loading, validation, and error handling
capabilities of the flashcard application's data layer.
"""

from errors import FlashcardError
from loader import load_flashcard_data
from validator import validate_and_create_deck


def demonstrate_successful_loading() -> None:
    """Demonstrate successful data loading from both supported formats."""
    print("=== Successful Data Loading ===")

    # Test array format
    print("\n1. Loading array format file:")
    try:
        cards_data = load_flashcard_data("tests/data/valid_array_format.json")
        deck = validate_and_create_deck(cards_data, "Demo Array Deck")
        print(f"   ✓ Loaded '{deck.name}' with {deck.size} cards")
        print(f"   ✓ First card: '{deck.cards[0].front}' -> '{deck.cards[0].back}'")
    except FlashcardError as e:
        print(f"   ✗ Error: {e.user_message}")

    # Test object format
    print("\n2. Loading object format file:")
    try:
        cards_data = load_flashcard_data("tests/data/valid_object_format.json")
        deck = validate_and_create_deck(cards_data, "Demo Object Deck")
        print(f"   ✓ Loaded '{deck.name}' with {deck.size} cards")
        print(f"   ✓ First card: '{deck.cards[0].front}' -> '{deck.cards[0].back}'")
    except FlashcardError as e:
        print(f"   ✗ Error: {e.user_message}")


def demonstrate_error_handling() -> None:
    """Demonstrate user-friendly error handling for various failure scenarios."""
    print("\n\n=== Error Handling Demonstrations ===")

    # Test cases: (file_path, description)
    test_cases = [
        ("nonexistent_file.json", "File not found"),
        ("tests/data/invalid_json.json", "Malformed JSON"),
        ("tests/data/missing_cards_key.json", "Invalid structure"),
        ("tests/data/empty_deck.json", "Empty deck"),
        ("tests/data/missing_fields.json", "Missing required fields"),
        ("tests/data/invalid_types.json", "Invalid field types"),
    ]

    for file_path, description in test_cases:
        test_num = len(test_cases) - test_cases.index((file_path, description)) + 2
        print(f"\n{test_num}. Testing {description}:")
        try:
            cards_data = load_flashcard_data(file_path)
            deck = validate_and_create_deck(cards_data)
            print(f"   ✓ Unexpectedly succeeded with {deck.size} cards")
        except FlashcardError as e:
            print(f"   ✓ User-friendly error: {e.user_message}")
        except Exception as e:
            print(f"   ✗ Unexpected error type: {type(e).__name__}: {e}")


def demonstrate_data_layer_features() -> None:
    """Demonstrate key features of the data layer."""
    print("\n\n=== Data Layer Features ===")

    try:
        # Load and validate data
        cards_data = load_flashcard_data("tests/data/valid_array_format.json")
        deck = validate_and_create_deck(cards_data, "Feature Demo Deck")

        print("\n✓ Immutable flashcards:")
        print(f"  - Front: '{deck.cards[0].front}'")
        print(f"  - Back: '{deck.cards[0].back}'")

        print("\n✓ Deck properties:")
        print(f"  - Name: '{deck.name}'")
        print(f"  - Size: {deck.size}")
        print(f"  - Cards count: {len(deck.cards)}")

        print("\n✓ Type safety:")
        print(f"  - Deck type: {type(deck).__name__}")
        print(f"  - Card type: {type(deck.cards[0]).__name__}")

    except FlashcardError as e:
        print(f"   ✗ Error: {e.user_message}")


def main() -> None:
    """Main demo function."""
    print("Flashcard Data Layer Demo")
    print("========================")

    demonstrate_successful_loading()
    demonstrate_error_handling()
    demonstrate_data_layer_features()

    print("\n\n=== Demo Complete ===")
    print("The data layer successfully handles:")
    print("• Two JSON input formats (array and object)")
    print("• Comprehensive validation with friendly error messages")
    print("• Type-safe, immutable data models")
    print("• Modular, testable architecture")


if __name__ == "__main__":
    main()
