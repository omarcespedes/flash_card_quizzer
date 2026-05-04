"""
Main entry point for the CLI Flashcard Quizzer application.

This application provides an interactive command-line interface for studying
flashcards using different quiz modes: sequential, random, and adaptive.
"""

import sys

from cli import main as cli_main


def main() -> int:
    """
    Main application entry point.

    Returns:
        Exit code (0 for success, non-zero for error)
    """
    return cli_main()


if __name__ == "__main__":
    sys.exit(main())
