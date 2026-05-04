"""
Tests for quiz engine.
"""

from typing import List

import pytest

from models import Flashcard
from quiz_engine import QuizEngine, QuizSession
from quiz_modes import AdaptiveMode, RandomMode, SequentialMode


@pytest.fixture
def sample_cards():
    """Fixture providing a list of sample flashcards for testing."""
    return [
        Flashcard(front="Capital of France?", back="Paris"),
        Flashcard(front="2 + 2 = ?", back="4"),
        Flashcard(front="Color of the sky?", back="Blue"),
    ]


class TestQuizEngine:
    """Test cases for QuizEngine."""

    def test_initialization(self, sample_cards):
        """Test QuizEngine initialization."""
        engine = QuizEngine(sample_cards)
        assert engine.cards == sample_cards
        assert engine.mode is None
        assert engine.current_session is None

    def test_initialization_with_empty_cards_raises_error(self):
        """Test that empty cards list raises ValueError."""
        with pytest.raises(
            ValueError, match="Cannot create quiz engine with empty card list"
        ):
            QuizEngine([])

    def test_set_valid_mode(self, sample_cards):
        """Test setting a valid quiz mode."""
        engine = QuizEngine(sample_cards)

        assert engine.set_mode("sequential")
        assert isinstance(engine.mode, SequentialMode)

        assert engine.set_mode("random")
        assert isinstance(engine.mode, RandomMode)

        assert engine.set_mode("adaptive")
        assert isinstance(engine.mode, AdaptiveMode)

    def test_set_invalid_mode(self, sample_cards):
        """Test setting an invalid quiz mode."""
        engine = QuizEngine(sample_cards)

        assert not engine.set_mode("invalid_mode")
        assert engine.mode is None

    def test_get_mode_error(self, sample_cards):
        """Test getting error message for invalid mode."""
        engine = QuizEngine(sample_cards)
        error_message = engine.get_mode_error("invalid_mode")

        assert isinstance(error_message, str)
        assert "Invalid quiz mode" in error_message
        assert "Available modes:" in error_message

    def test_set_random_mode_with_seed(self, sample_cards):
        """Test setting random mode with seed."""
        engine = QuizEngine(sample_cards)

        assert engine.set_mode("random", random_seed=42)
        assert isinstance(engine.mode, RandomMode)
        assert engine.mode.random_seed == 42

    def test_start_session_without_mode(self, sample_cards):
        """Test starting session without setting mode."""
        engine = QuizEngine(sample_cards)
        assert not engine.start_session()

    def test_start_session_with_mode(self, sample_cards):
        """Test starting session with mode set."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")

        assert engine.start_session()
        assert engine.mode.session_initialized

    def test_get_next_card_without_mode(self, sample_cards):
        """Test getting next card without mode set."""
        engine = QuizEngine(sample_cards)

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.get_next_card()

    def test_get_next_card_with_mode(self, sample_cards):
        """Test getting next card with mode set."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        card = engine.get_next_card()
        assert card == sample_cards[0]

    def test_has_more_cards_without_mode(self, sample_cards):
        """Test has_more_cards without mode set."""
        engine = QuizEngine(sample_cards)

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.has_more_cards()

    def test_has_more_cards_with_mode(self, sample_cards):
        """Test has_more_cards with mode set."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        assert engine.has_more_cards()

        # Get all cards
        while engine.has_more_cards():
            engine.get_next_card()

        assert not engine.has_more_cards()

    def test_submit_answer_case_insensitive(self, sample_cards):
        """Test case-insensitive answer checking."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        card = engine.get_next_card()  # "Capital of France?" -> "Paris"

        # Test exact match
        assert engine.submit_answer(card, "Paris")

        # Reset for next test
        engine.start_session()
        card = engine.get_next_card()

        # Test case insensitive
        assert engine.submit_answer(card, "paris")

        # Reset for next test
        engine.start_session()
        card = engine.get_next_card()

        # Test with different case
        assert engine.submit_answer(card, "PARIS")

        # Reset for next test
        engine.start_session()
        card = engine.get_next_card()

        # Test incorrect answer
        assert not engine.submit_answer(card, "London")

    def test_submit_answer_whitespace_handling(self, sample_cards):
        """Test answer whitespace handling."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        card = engine.get_next_card()  # "Capital of France?" -> "Paris"

        # Test with whitespace
        assert engine.submit_answer(card, "  Paris  ")

    def test_submit_answer_without_mode(self, sample_cards):
        """Test submitting answer without mode set."""
        engine = QuizEngine(sample_cards)
        card = sample_cards[0]

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.submit_answer(card, "answer")

    def test_get_session_summary_without_mode(self, sample_cards):
        """Test getting session summary without mode set."""
        engine = QuizEngine(sample_cards)

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.get_session_summary()

    def test_get_session_summary_with_results(self, sample_cards):
        """Test getting session summary with results."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        # Answer first card correctly
        card1 = engine.get_next_card()
        engine.submit_answer(card1, "Paris")

        # Answer second card incorrectly
        card2 = engine.get_next_card()
        engine.submit_answer(card2, "wrong")

        summary = engine.get_session_summary()
        assert summary["total_questions"] == 2
        assert summary["accuracy_percentage"] == 50.0
        assert "2 + 2 = ?" in summary["missed_terms"]
        assert "Capital of France?" not in summary["missed_terms"]

    def test_end_session_without_mode(self, sample_cards):
        """Test ending session without mode set."""
        engine = QuizEngine(sample_cards)

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.end_session()

    def test_end_session_creates_quiz_session(self, sample_cards):
        """Test that ending session creates QuizSession object."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")
        engine.start_session()

        # Answer one card
        card = engine.get_next_card()
        engine.submit_answer(card, "Paris")

        session = engine.end_session()

        assert isinstance(session, QuizSession)
        assert session.mode_name == "sequential"
        assert session.total_questions == 1
        assert session.accuracy_percentage == 100.0
        assert session.completed
        assert len(session.missed_terms) == 0

    def test_get_available_modes(self, sample_cards):
        """Test getting available modes."""
        engine = QuizEngine(sample_cards)
        modes = engine.get_available_modes()

        assert "sequential" in modes
        assert "random" in modes
        assert "adaptive" in modes


class TestQuizEngineInteractiveSession:
    """Test cases for interactive quiz session functionality."""

    def test_run_interactive_session_without_mode(self, sample_cards):
        """Test running interactive session without mode set."""
        engine = QuizEngine(sample_cards)

        with pytest.raises(RuntimeError, match="No quiz mode set"):
            engine.run_interactive_session()

    def test_run_interactive_session_mock_io(self, sample_cards):
        """Test running interactive session with mocked I/O."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")

        # Mock input/output
        user_answers = ["Paris", "4", "wrong_answer"]
        answer_index = 0

        def mock_input(prompt: str) -> str:
            nonlocal answer_index
            answer = user_answers[answer_index]
            answer_index += 1
            return answer

        output_lines: List[str] = []

        def mock_print(text: str) -> None:
            output_lines.append(text)

        # Run session
        session = engine.run_interactive_session(mock_input, mock_print)

        # Verify session results
        assert isinstance(session, QuizSession)
        assert session.mode_name == "sequential"
        assert session.total_questions == 3
        assert session.accuracy_percentage == 66.7  # 2 out of 3 correct
        assert "Color of the sky?" in session.missed_terms

        # Verify output contains expected elements
        output_text = "\n".join(output_lines)
        assert "Starting Sequential mode quiz!" in output_text
        assert "Total cards: 3" in output_text
        assert "QUIZ COMPLETE!" in output_text
        assert "Accuracy: 66.7%" in output_text

    def test_interactive_session_perfect_score(self, sample_cards):
        """Test interactive session with perfect score."""
        engine = QuizEngine(sample_cards)
        engine.set_mode("sequential")

        # Mock all correct answers
        user_answers = ["Paris", "4", "Blue"]
        answer_index = 0

        def mock_input(prompt: str) -> str:
            nonlocal answer_index
            answer = user_answers[answer_index]
            answer_index += 1
            return answer

        output_lines: List[str] = []

        def mock_print(text: str) -> None:
            output_lines.append(text)

        session = engine.run_interactive_session(mock_input, mock_print)

        assert session.accuracy_percentage == 100.0
        assert len(session.missed_terms) == 0

        # Check for perfect score message
        output_text = "\n".join(output_lines)
        assert "Perfect score!" in output_text


class TestQuizSession:
    """Test cases for QuizSession dataclass."""

    def test_quiz_session_creation(self):
        """Test QuizSession creation."""
        session = QuizSession(
            mode_name="sequential",
            total_questions=5,
            accuracy_percentage=80.0,
            missed_terms=["term1", "term2"],
        )

        assert session.mode_name == "sequential"
        assert session.total_questions == 5
        assert session.accuracy_percentage == 80.0
        assert session.missed_terms == ["term1", "term2"]
        assert session.completed  # Default value

    def test_quiz_session_incomplete(self):
        """Test QuizSession with incomplete status."""
        session = QuizSession(
            mode_name="adaptive",
            total_questions=3,
            accuracy_percentage=66.7,
            missed_terms=["term1"],
            completed=False,
        )

        assert not session.completed
