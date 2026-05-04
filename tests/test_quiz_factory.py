"""
Tests for quiz factory.
"""

import pytest

from models import Flashcard
from quiz_factory import InvalidQuizModeError, QuizModeFactory, create_quiz_mode
from quiz_modes import AdaptiveMode, RandomMode, SequentialMode


@pytest.fixture
def sample_cards():
    """Fixture providing a list of sample flashcards for testing."""
    return [
        Flashcard(front="Q1", back="A1"),
        Flashcard(front="Q2", back="A2"),
        Flashcard(front="Q3", back="A3"),
    ]


class TestQuizModeFactory:
    """Test cases for QuizModeFactory."""

    def test_create_sequential_mode(self, sample_cards):
        """Test creating sequential mode."""
        mode = QuizModeFactory.create_mode("sequential", sample_cards)
        assert isinstance(mode, SequentialMode)
        assert mode.cards == sample_cards

    def test_create_random_mode(self, sample_cards):
        """Test creating random mode."""
        mode = QuizModeFactory.create_mode("random", sample_cards)
        assert isinstance(mode, RandomMode)
        assert mode.cards == sample_cards
        assert mode.random_seed is None

    def test_create_random_mode_with_seed(self, sample_cards):
        """Test creating random mode with seed."""
        mode = QuizModeFactory.create_mode("random", sample_cards, random_seed=42)
        assert isinstance(mode, RandomMode)
        assert mode.random_seed == 42

    def test_create_adaptive_mode(self, sample_cards):
        """Test creating adaptive mode."""
        mode = QuizModeFactory.create_mode("adaptive", sample_cards)
        assert isinstance(mode, AdaptiveMode)
        assert mode.cards == sample_cards

    def test_case_insensitive_mode_names(self, sample_cards):
        """Test that mode names are case-insensitive."""
        mode1 = QuizModeFactory.create_mode("SEQUENTIAL", sample_cards)
        mode2 = QuizModeFactory.create_mode("Sequential", sample_cards)
        mode3 = QuizModeFactory.create_mode("sequential", sample_cards)

        assert isinstance(mode1, SequentialMode)
        assert isinstance(mode2, SequentialMode)
        assert isinstance(mode3, SequentialMode)

    def test_whitespace_handling(self, sample_cards):
        """Test that whitespace in mode names is handled."""
        mode = QuizModeFactory.create_mode("  random  ", sample_cards)
        assert isinstance(mode, RandomMode)

    def test_invalid_mode_raises_error(self, sample_cards):
        """Test that invalid mode name raises InvalidQuizModeError."""
        with pytest.raises(InvalidQuizModeError) as exc_info:
            QuizModeFactory.create_mode("invalid_mode", sample_cards)

        error = exc_info.value
        assert error.mode == "invalid_mode"
        assert "sequential" in error.available_modes
        assert "random" in error.available_modes
        assert "adaptive" in error.available_modes
        assert "Available modes:" in error.user_message

    def test_empty_cards_raises_error(self):
        """Test that empty cards list raises ValueError."""
        with pytest.raises(
            ValueError, match="Cannot create quiz mode with empty card list"
        ):
            QuizModeFactory.create_mode("sequential", [])

    def test_get_available_modes(self):
        """Test getting list of available modes."""
        modes = QuizModeFactory.get_available_modes()
        assert "sequential" in modes
        assert "random" in modes
        assert "adaptive" in modes
        assert len(modes) == 3

    def test_is_valid_mode(self):
        """Test mode validation."""
        assert QuizModeFactory.is_valid_mode("sequential")
        assert QuizModeFactory.is_valid_mode("RANDOM")
        assert QuizModeFactory.is_valid_mode("  adaptive  ")
        assert not QuizModeFactory.is_valid_mode("invalid")
        assert not QuizModeFactory.is_valid_mode("")


class TestInvalidQuizModeError:
    """Test cases for InvalidQuizModeError."""

    def test_error_creation(self):
        """Test InvalidQuizModeError creation."""
        available_modes = ["sequential", "random", "adaptive"]
        error = InvalidQuizModeError("invalid", available_modes)

        assert error.mode == "invalid"
        assert error.available_modes == available_modes
        assert "Invalid quiz mode" in str(error)
        assert "'invalid'" in str(error)
        assert "Available modes: sequential, random, adaptive" in error.user_message

    def test_inheritance_from_flashcard_error(self):
        """Test that InvalidQuizModeError inherits from FlashcardError."""
        from errors import FlashcardError

        error = InvalidQuizModeError("test", ["mode1"])
        assert isinstance(error, FlashcardError)


class TestCreateQuizModeConvenience:
    """Test cases for create_quiz_mode convenience function."""

    def test_successful_creation(self, sample_cards):
        """Test successful mode creation returns QuizMode instance."""
        result = create_quiz_mode("sequential", sample_cards)
        assert isinstance(result, SequentialMode)

    def test_invalid_mode_returns_error_message(self, sample_cards):
        """Test that invalid mode returns error message string."""
        result = create_quiz_mode("invalid", sample_cards)
        assert isinstance(result, str)
        assert "Invalid quiz mode" in result
        assert "Available modes:" in result

    def test_empty_cards_returns_error_message(self):
        """Test that empty cards returns error message string."""
        result = create_quiz_mode("sequential", [])
        assert isinstance(result, str)
        assert "Cannot create quiz mode with empty card list" in result

    def test_random_mode_with_seed(self, sample_cards):
        """Test creating random mode with seed through convenience function."""
        result = create_quiz_mode("random", sample_cards, random_seed=42)
        assert isinstance(result, RandomMode)
        assert result.random_seed == 42
