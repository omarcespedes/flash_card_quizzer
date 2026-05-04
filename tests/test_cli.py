"""
Tests for the CLI module.
"""

import argparse
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from cli import (
    CLIError,
    create_argument_parser,
    create_quiz_engine,
    handle_cli_error,
    load_and_validate_deck,
    main,
    parse_arguments,
    show_deck_statistics,
    validate_arguments,
)
from models import Flashcard, FlashcardDeck
from quiz_engine import QuizEngine


class TestArgumentParser:
    """Test cases for argument parsing."""

    def test_create_argument_parser(self):
        """Test argument parser creation."""
        parser = create_argument_parser()
        assert isinstance(parser, argparse.ArgumentParser)
        assert parser.prog == "flashcard-quiz"

    def test_required_file_argument(self):
        """Test that file argument is required."""
        parser = create_argument_parser()

        with pytest.raises(SystemExit):
            parser.parse_args([])  # No arguments should fail

    def test_parse_valid_arguments(self):
        """Test parsing valid arguments."""
        parser = create_argument_parser()

        args = parser.parse_args(["-f", "test.json"])
        assert args.file == "test.json"
        assert args.mode == "sequential"  # Default
        assert not args.stats

        args = parser.parse_args(["--file", "test.json", "--mode", "random"])
        assert args.file == "test.json"
        assert args.mode == "random"

        args = parser.parse_args(["-f", "test.json", "--stats"])
        assert args.stats

    def test_mode_choices(self):
        """Test mode argument validation."""
        parser = create_argument_parser()

        # Valid modes should work
        args = parser.parse_args(["-f", "test.json", "-m", "sequential"])
        assert args.mode == "sequential"

        args = parser.parse_args(["-f", "test.json", "-m", "random"])
        assert args.mode == "random"

        args = parser.parse_args(["-f", "test.json", "-m", "adaptive"])
        assert args.mode == "adaptive"

        # Invalid mode should fail
        with pytest.raises(SystemExit):
            parser.parse_args(["-f", "test.json", "-m", "invalid"])


class TestArgumentValidation:
    """Test cases for argument validation."""

    def test_validate_existing_file(self):
        """Test validation with existing file."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write("[]")
            temp_path = temp_file.name

        try:
            args = argparse.Namespace(file=temp_path, mode="sequential")
            # Should not raise exception
            validate_arguments(args)
        finally:
            Path(temp_path).unlink()

    def test_validate_nonexistent_file(self):
        """Test validation with nonexistent file."""
        args = argparse.Namespace(file="nonexistent.json", mode="sequential")

        with pytest.raises(CLIError) as exc_info:
            validate_arguments(args)

        assert "File not found" in str(exc_info.value)

    def test_validate_directory_path(self):
        """Test validation when path is a directory."""
        with tempfile.TemporaryDirectory() as temp_dir:
            args = argparse.Namespace(file=temp_dir, mode="sequential")

            with pytest.raises(CLIError) as exc_info:
                validate_arguments(args)

            assert "not a file" in str(exc_info.value)

    def test_validate_invalid_mode(self):
        """Test validation with invalid mode."""
        # This shouldn't happen with argparse choices, but test anyway
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write("[]")
            temp_path = temp_file.name

        try:
            args = argparse.Namespace(file=temp_path, mode="invalid_mode")

            with pytest.raises(CLIError) as exc_info:
                validate_arguments(args)

            assert "Invalid mode" in str(exc_info.value)
        finally:
            Path(temp_path).unlink()


class TestDeckLoading:
    """Test cases for deck loading and validation."""

    def test_load_valid_deck(self):
        """Test loading a valid deck."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write('[{"front": "Q1", "back": "A1"}]')
            temp_path = temp_file.name

        try:
            deck = load_and_validate_deck(temp_path)
            assert isinstance(deck, FlashcardDeck)
            assert deck.size == 1
            assert deck.cards[0].front == "Q1"
        finally:
            Path(temp_path).unlink()

    def test_load_invalid_json(self):
        """Test loading invalid JSON."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write("invalid json")
            temp_path = temp_file.name

        try:
            with pytest.raises(CLIError) as exc_info:
                load_and_validate_deck(temp_path)

            assert "not valid JSON" in str(exc_info.value)
        finally:
            Path(temp_path).unlink()

    def test_load_invalid_structure(self):
        """Test loading JSON with invalid structure."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write('{"invalid": "structure"}')
            temp_path = temp_file.name

        try:
            with pytest.raises(CLIError) as exc_info:
                load_and_validate_deck(temp_path)

            # Should contain a user-friendly message
            assert isinstance(str(exc_info.value), str)
        finally:
            Path(temp_path).unlink()


class TestStatisticsDisplay:
    """Test cases for statistics display."""

    def test_show_deck_statistics(self, capsys):
        """Test deck statistics display."""
        cards = [
            Flashcard(front="Question 1", back="Answer 1"),
            Flashcard(front="Question 2", back="Answer 2"),
        ]
        deck = FlashcardDeck(cards=cards, name="Test Deck")

        show_deck_statistics(deck)

        captured = capsys.readouterr()
        assert "Test Deck" in captured.out
        assert "Total cards: 2" in captured.out
        assert "Question 1" in captured.out

    def test_show_empty_deck_statistics(self, capsys):
        """Test statistics for empty deck."""
        deck = FlashcardDeck(cards=[Flashcard(front="Q", back="A")], name="Empty Test")

        show_deck_statistics(deck)

        captured = capsys.readouterr()
        assert "Empty Test" in captured.out


class TestQuizEngineCreation:
    """Test cases for quiz engine creation."""

    def test_create_quiz_engine_sequential(self):
        """Test creating quiz engine with sequential mode."""
        cards = [Flashcard(front="Q1", back="A1")]
        deck = FlashcardDeck(cards=cards)

        engine = create_quiz_engine(deck, "sequential")
        assert isinstance(engine, QuizEngine)
        assert engine.mode is not None

    def test_create_quiz_engine_with_seed(self):
        """Test creating quiz engine with random seed."""
        cards = [Flashcard(front="Q1", back="A1")]
        deck = FlashcardDeck(cards=cards)

        engine = create_quiz_engine(deck, "random", random_seed=42)
        assert isinstance(engine, QuizEngine)
        assert engine.mode.random_seed == 42

    def test_create_quiz_engine_invalid_mode(self):
        """Test creating quiz engine with invalid mode."""
        cards = [Flashcard(front="Q1", back="A1")]
        deck = FlashcardDeck(cards=cards)

        with pytest.raises(CLIError):
            create_quiz_engine(deck, "invalid_mode")


class TestErrorHandling:
    """Test cases for error handling."""

    def test_cli_error_creation(self):
        """Test CLIError creation."""
        error = CLIError("Test error")
        assert str(error) == "Test error"
        assert error.exit_code == 1

        error = CLIError("Test error", exit_code=2)
        assert error.exit_code == 2

    def test_handle_cli_error(self, capsys):
        """Test CLI error handling."""
        error = CLIError("Test error message", exit_code=42)

        with pytest.raises(SystemExit) as exc_info:
            handle_cli_error(error)

        assert exc_info.value.code == 42

        captured = capsys.readouterr()
        assert "Test error message" in captured.err


class TestMainFunction:
    """Test cases for main CLI function."""

    def test_main_with_stats_flag(self, capsys):
        """Test main function with stats flag."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write('[{"front": "Q1", "back": "A1"}]')
            temp_path = temp_file.name

        try:
            exit_code = main(["-f", temp_path, "--stats"])
            assert exit_code == 0

            captured = capsys.readouterr()
            assert "Deck Statistics" in captured.out
        finally:
            Path(temp_path).unlink()

    def test_main_with_invalid_file(self, capsys):
        """Test main function with invalid file."""
        with pytest.raises(SystemExit) as exc_info:
            main(["-f", "nonexistent.json"])

        assert exc_info.value.code != 0

        captured = capsys.readouterr()
        assert "File not found" in captured.err

    def test_main_keyboard_interrupt(self):
        """Test main function handling KeyboardInterrupt."""
        with patch("cli.parse_arguments") as mock_parse:
            mock_parse.side_effect = KeyboardInterrupt()

            exit_code = main(["-f", "test.json"])
            assert exit_code == 130  # Standard Ctrl+C exit code

    @patch("interaction.run_interactive_quiz")
    def test_main_interactive_mode(self, mock_interactive):
        """Test main function in interactive mode."""
        mock_interactive.return_value = 0

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write('[{"front": "Q1", "back": "A1"}]')
            temp_path = temp_file.name

        try:
            exit_code = main(["-f", temp_path, "-m", "sequential"])
            assert exit_code == 0
            mock_interactive.assert_called_once()
        finally:
            Path(temp_path).unlink()


class TestParseArguments:
    """Test cases for parse_arguments wrapper."""

    def test_parse_arguments_valid(self):
        """Test successful argument parsing."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as temp_file:
            temp_file.write("[]")
            temp_path = temp_file.name

        try:
            args = parse_arguments(["-f", temp_path])
            assert args.file == temp_path
            assert args.mode == "sequential"
        finally:
            Path(temp_path).unlink()

    def test_parse_arguments_invalid(self):
        """Test argument parsing with invalid arguments."""
        with pytest.raises(CLIError):
            parse_arguments(["-f", "nonexistent.json"])
