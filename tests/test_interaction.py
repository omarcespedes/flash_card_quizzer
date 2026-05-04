"""
Tests for the interaction module.
"""

from unittest.mock import patch

import pytest

from interaction import (
    UserExit,
    display_card,
    display_feedback,
    display_progress,
    display_session_summary,
    get_user_input,
    handle_graceful_exit,
    handle_interrupt_exit,
    run_demo_quiz,
    run_interactive_quiz,
    run_quiz_loop,
)
from models import Flashcard
from quiz_engine import QuizEngine, QuizSession


class TestUserInput:
    """Test cases for user input handling."""

    @patch("builtins.input", return_value="test answer")
    def test_get_user_input_normal(self, mock_input):
        """Test normal user input."""
        result = get_user_input("Prompt: ")
        assert result == "test answer"
        mock_input.assert_called_once_with("Prompt: ")

    @patch("builtins.input", return_value="  test answer  ")
    def test_get_user_input_with_whitespace(self, mock_input):
        """Test user input with whitespace is stripped."""
        result = get_user_input()
        assert result == "test answer"

    @patch("builtins.input", return_value="exit")
    def test_get_user_input_exit_command(self, mock_input):
        """Test user input with exit command."""
        with pytest.raises(UserExit):
            get_user_input()

    @patch("builtins.input", return_value="EXIT")
    def test_get_user_input_exit_case_insensitive(self, mock_input):
        """Test exit command is case-insensitive."""
        with pytest.raises(UserExit):
            get_user_input()

    @patch("builtins.input", side_effect=EOFError())
    def test_get_user_input_eof(self, mock_input):
        """Test user input with EOF."""
        with pytest.raises(UserExit):
            get_user_input()

    @patch("builtins.input", side_effect=KeyboardInterrupt())
    def test_get_user_input_keyboard_interrupt(self, mock_input):
        """Test user input with KeyboardInterrupt."""
        with pytest.raises(KeyboardInterrupt):
            get_user_input()


class TestDisplayFunctions:
    """Test cases for display functions."""

    def test_display_card(self, capsys):
        """Test card display."""
        card = Flashcard(front="Test question?", back="Test answer")
        display_card(card, 2, 5)

        captured = capsys.readouterr()
        assert "Question 2/5:" in captured.out
        assert "Test question?" in captured.out

    def test_display_feedback_correct(self, capsys):
        """Test feedback display for correct answer."""
        display_feedback(True, "correct answer", "user answer")

        captured = capsys.readouterr()
        assert "Correct!" in captured.out

    def test_display_feedback_incorrect(self, capsys):
        """Test feedback display for incorrect answer."""
        display_feedback(False, "correct answer", "wrong answer")

        captured = capsys.readouterr()
        assert "Incorrect" in captured.out
        assert "wrong answer" in captured.out
        assert "correct answer" in captured.out

    def test_display_progress(self, capsys):
        """Test progress display."""
        display_progress(3, 5, 75.5)

        captured = capsys.readouterr()
        assert "Progress:" in captured.out
        assert "75.5%" in captured.out

    def test_display_session_summary_perfect(self, capsys):
        """Test session summary for perfect score."""
        session = QuizSession(
            mode_name="sequential",
            total_questions=5,
            accuracy_percentage=100.0,
            missed_terms=[],
        )

        display_session_summary(session)

        captured = capsys.readouterr()
        assert "Quiz Complete!" in captured.out
        assert "Sequential" in captured.out
        assert "100.0%" in captured.out
        assert "Perfect score!" in captured.out

    def test_display_session_summary_with_missed_terms(self, capsys):
        """Test session summary with missed terms."""
        session = QuizSession(
            mode_name="adaptive",
            total_questions=3,
            accuracy_percentage=66.7,
            missed_terms=["Question 1", "Question 3"],
        )

        display_session_summary(session)

        captured = capsys.readouterr()
        assert "Quiz Complete!" in captured.out
        assert "66.7%" in captured.out
        assert "Terms to Review:" in captured.out
        assert "Question 1" in captured.out
        assert "Question 3" in captured.out


class TestQuizLoop:
    """Test cases for quiz loop functionality."""

    def test_run_quiz_loop_complete_session(self):
        """Test running a complete quiz loop."""
        cards = [Flashcard(front="Q1", back="A1"), Flashcard(front="Q2", back="A2")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        # Mock user input
        answers = ["A1", "wrong answer"]
        answer_index = 0

        def mock_input(prompt):
            nonlocal answer_index
            if answer_index < len(answers):
                result = answers[answer_index]
                answer_index += 1
                return result
            return "default"

        with patch("builtins.input", side_effect=mock_input):
            session = run_quiz_loop(engine)

        assert session.total_questions == 2
        assert session.accuracy_percentage == 50.0
        assert "Q2" in session.missed_terms

    def test_run_quiz_loop_user_exit(self):
        """Test quiz loop with user exit."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        with patch("builtins.input", return_value="exit"):
            session = run_quiz_loop(engine)

        # Should get a session even with early exit
        assert isinstance(session, QuizSession)

    def test_run_quiz_loop_keyboard_interrupt(self):
        """Test quiz loop with KeyboardInterrupt."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        # KeyboardInterrupt should propagate up from run_quiz_loop
        with patch("builtins.input", side_effect=KeyboardInterrupt()):
            with patch("interaction.display_card"):
                with pytest.raises(KeyboardInterrupt):
                    run_quiz_loop(engine)


class TestInteractiveQuiz:
    """Test cases for interactive quiz functionality."""

    def test_run_interactive_quiz_success(self):
        """Test successful interactive quiz run."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        def mock_input(prompt):
            return "A1"

        def mock_print(*args, **kwargs):
            pass

        exit_code = run_interactive_quiz(engine, mock_input, mock_print)
        assert exit_code == 0

    def test_run_interactive_quiz_user_exit(self):
        """Test interactive quiz with user exit."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        def mock_input(prompt):
            return "exit"

        def mock_print(*args, **kwargs):
            pass

        exit_code = run_interactive_quiz(engine, mock_input, mock_print)
        assert exit_code == 0

    def test_run_interactive_quiz_keyboard_interrupt(self):
        """Test interactive quiz with KeyboardInterrupt."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        def mock_input(prompt):
            raise KeyboardInterrupt()

        def mock_print(*args, **kwargs):
            pass

        exit_code = run_interactive_quiz(engine, mock_input, mock_print)
        assert exit_code == 130

    def test_run_interactive_quiz_unexpected_error(self):
        """Test interactive quiz with unexpected error."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        def mock_input(prompt):
            raise RuntimeError("Unexpected error")

        def mock_print(*args, **kwargs):
            pass

        exit_code = run_interactive_quiz(engine, mock_input, mock_print)
        assert exit_code == 1


class TestDemoQuiz:
    """Test cases for demo quiz functionality."""

    def test_run_demo_quiz_with_answers(self):
        """Test demo quiz with provided answers."""
        cards = [Flashcard(front="Q1", back="A1"), Flashcard(front="Q2", back="A2")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        auto_answers = ["A1", "wrong answer"]

        with patch("builtins.print"):  # Suppress output
            session = run_demo_quiz(engine, auto_answers)

        assert session.total_questions == 2
        assert session.accuracy_percentage == 50.0

    def test_run_demo_quiz_without_answers(self):
        """Test demo quiz without provided answers."""
        cards = [Flashcard(front="Q1", back="A1")]
        engine = QuizEngine(cards)
        engine.set_mode("sequential")

        with patch("builtins.print"):  # Suppress output
            session = run_demo_quiz(engine)

        assert session.total_questions == 1
        assert session.accuracy_percentage == 0.0  # "demo answer" is wrong


class TestExitHandlers:
    """Test cases for exit handling functions."""

    def test_handle_graceful_exit(self, capsys):
        """Test graceful exit handler."""
        exit_code = handle_graceful_exit("Custom message")
        assert exit_code == 0

        captured = capsys.readouterr()
        assert "Custom message" in captured.out

    def test_handle_graceful_exit_default_message(self, capsys):
        """Test graceful exit handler with default message."""
        exit_code = handle_graceful_exit()
        assert exit_code == 0

        captured = capsys.readouterr()
        assert "Goodbye!" in captured.out

    def test_handle_interrupt_exit(self, capsys):
        """Test interrupt exit handler."""
        exit_code = handle_interrupt_exit()
        assert exit_code == 130

        captured = capsys.readouterr()
        assert "interrupted" in captured.out.lower()


class TestUserExitException:
    """Test cases for UserExit exception."""

    def test_user_exit_creation(self):
        """Test UserExit exception creation."""
        error = UserExit("Test message")
        assert str(error) == "Test message"

    def test_user_exit_inheritance(self):
        """Test UserExit inherits from Exception."""
        error = UserExit("Test")
        assert isinstance(error, Exception)
