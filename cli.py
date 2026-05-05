"""
Command-line interface for the flashcard quiz application.

This module handles argument parsing, validation, and orchestrates the
integration between the data layer, quiz engine, and user interaction.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

import colors
from errors import FlashcardError
from loader import load_flashcard_data
from models import FlashcardDeck
from quiz_engine import QuizEngine
from quiz_factory import QuizModeFactory
from validator import validate_and_create_deck


class CLIError(Exception):
    """Exception raised for CLI-specific errors."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


def create_argument_parser() -> argparse.ArgumentParser:
    """
    Create and configure the command-line argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="flashcard-quiz",
        description="Interactive flashcard quiz application with multiple modes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -f cards.json -m sequential    # Sequential mode quiz
  %(prog)s -f cards.json -m random        # Random mode quiz
  %(prog)s -f cards.json -m adaptive      # Adaptive mode quiz
  %(prog)s -f cards.json --stats          # Show statistics only

Modes:
  sequential  Present cards in order (1, 2, 3, ...)
  random      Present cards in shuffled order
  adaptive    Prioritize previously incorrect cards
        """,
    )

    # Required file argument
    parser.add_argument(
        "-f",
        "--file",
        type=str,
        required=True,
        metavar="PATH",
        help="Path to JSON file containing flashcards",
    )

    # Quiz mode selection
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        choices=["sequential", "random", "adaptive"],
        default="sequential",
        help="Quiz mode (default: sequential)",
    )

    # Stats-only mode
    parser.add_argument(
        "-s",
        "--stats",
        action="store_true",
        help="Show deck statistics without starting quiz",
    )

    # Optional seed for random mode (hidden, for testing)
    parser.add_argument(
        "--random-seed", type=int, help=argparse.SUPPRESS  # Hidden from help
    )

    return parser


def validate_arguments(args: argparse.Namespace) -> None:
    """
    Validate command-line arguments and check file existence.

    Args:
        args: Parsed command-line arguments

    Raises:
        CLIError: If arguments are invalid
    """
    # Check if file exists
    file_path = Path(args.file)
    if not file_path.exists():
        raise CLIError(f"File not found: {args.file}")

    if not file_path.is_file():
        raise CLIError(f"Path is not a file: {args.file}")

    # Validate mode (should already be handled by choices, but double-check)
    if args.mode not in QuizModeFactory.get_available_modes():
        available = ", ".join(QuizModeFactory.get_available_modes())
        raise CLIError(f"Invalid mode '{args.mode}'. Choose one of: {available}")


def load_and_validate_deck(file_path: str) -> FlashcardDeck:
    """
    Load and validate flashcard data from file.

    Args:
        file_path: Path to the JSON file

    Returns:
        Validated FlashcardDeck instance

    Raises:
        CLIError: If loading or validation fails
    """
    try:
        # Load raw card data
        cards_data = load_flashcard_data(file_path)

        # Validate and create deck
        deck = validate_and_create_deck(cards_data, f"Deck from {Path(file_path).name}")

        return deck

    except FlashcardError as e:
        # Convert flashcard errors to CLI errors with user-friendly messages
        raise CLIError(e.user_message)
    except Exception as e:
        # Handle unexpected errors
        raise CLIError(f"Unexpected error loading file: {e}")


def show_deck_statistics(deck: FlashcardDeck) -> None:
    """
    Display statistics about the flashcard deck.

    Args:
        deck: The flashcard deck to analyze
    """
    print(colors.info("📊 Deck Statistics"))
    print("=" * 50)
    print(f"Deck name: {deck.name}")
    print(f"Total cards: {deck.size}")

    if deck.size > 0:
        # Analyze card content
        front_lengths = [len(card.front) for card in deck.cards]
        back_lengths = [len(card.back) for card in deck.cards]

        avg_front_length = sum(front_lengths) / len(front_lengths)
        avg_back_length = sum(back_lengths) / len(back_lengths)

        print(f"Average question length: {avg_front_length:.1f} characters")
        print(f"Average answer length: {avg_back_length:.1f} characters")

        # Show sample cards
        print("\nSample cards (up to 3):")
        for i, card in enumerate(deck.cards[:3]):
            print(f"  {i+1}. Q: {card.front}")
            print(f"     A: {card.back}")
            if i < len(deck.cards[:3]) - 1:
                print()

    print("\n" + "=" * 50)


def create_quiz_engine(
    deck: FlashcardDeck, mode: str, random_seed: Optional[int] = None
) -> QuizEngine:
    """
    Create and configure a quiz engine.

    Args:
        deck: Flashcard deck to use
        mode: Quiz mode name
        random_seed: Optional seed for random mode

    Returns:
        Configured QuizEngine instance

    Raises:
        CLIError: If engine creation fails
    """
    try:
        engine = QuizEngine(deck.cards)

        if not engine.set_mode(mode, random_seed):
            error_msg = engine.get_mode_error(mode)
            raise CLIError(error_msg)

        return engine

    except Exception as e:
        raise CLIError(f"Failed to create quiz engine: {e}")


def print_welcome_message(deck: FlashcardDeck, mode: str) -> None:
    """
    Print welcome message and quiz information.

    Args:
        deck: The flashcard deck
        mode: Quiz mode name
    """
    print(colors.info("🎓 Flashcard Quiz"))
    print("=" * 50)
    print(f"Deck: {deck.name}")
    print(f"Cards: {deck.size}")
    print(f"Mode: {mode.title()}")
    print()
    print(colors.yellow("Instructions:"))
    print("• Type your answer and press Enter")
    print("• Type 'exit' at any time to quit")
    print("• Press Ctrl+C to interrupt")
    print("=" * 50)
    print()


def handle_cli_error(error: CLIError) -> None:
    """
    Handle CLI errors by printing user-friendly messages.

    Args:
        error: The CLI error to handle
    """
    print(colors.error(f"Error: {error}"), file=sys.stderr)
    sys.exit(error.exit_code)


def parse_arguments(args: Optional[List[str]] = None) -> argparse.Namespace:
    """
    Parse and validate command-line arguments.

    Args:
        args: Optional list of arguments (for testing)

    Returns:
        Parsed and validated arguments

    Raises:
        CLIError: If arguments are invalid
    """
    parser = create_argument_parser()
    parsed_args = parser.parse_args(args)
    validate_arguments(parsed_args)
    return parsed_args


def main(args: Optional[List[str]] = None) -> int:
    """
    Main CLI entry point.

    Args:
        args: Optional list of arguments (for testing)

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        # Parse and validate arguments
        parsed_args = parse_arguments(args)

        # Load and validate deck
        deck = load_and_validate_deck(parsed_args.file)

        # Handle stats-only mode
        if parsed_args.stats:
            show_deck_statistics(deck)
            return 0

        # Create quiz engine
        engine = create_quiz_engine(deck, parsed_args.mode, parsed_args.random_seed)

        # Print welcome message
        print_welcome_message(deck, parsed_args.mode)

        # Import and run interactive session
        from interaction import run_interactive_quiz

        return run_interactive_quiz(engine)

    except CLIError as e:
        handle_cli_error(e)
        return e.exit_code
    except KeyboardInterrupt:
        print(colors.warning("\nSession interrupted. Exiting gracefully."))
        return 130  # Standard exit code for Ctrl+C
    except Exception as e:
        print(colors.error(f"Unexpected error: {e}"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
