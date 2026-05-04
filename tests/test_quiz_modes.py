"""
Tests for quiz mode strategies.
"""

import pytest

from models import Flashcard
from quiz_modes import AdaptiveMode, CardResult, QuizMode, RandomMode, SequentialMode


@pytest.fixture
def sample_cards():
    """Fixture providing a list of sample flashcards for testing."""
    return [
        Flashcard(front="Q1", back="A1"),
        Flashcard(front="Q2", back="A2"),
        Flashcard(front="Q3", back="A3"),
        Flashcard(front="Q4", back="A4"),
        Flashcard(front="Q5", back="A5"),
    ]


class TestQuizModeAbstractClass:
    """Test cases for the abstract QuizMode base class."""

    def test_cannot_instantiate_abstract_class(self):
        """Test that QuizMode cannot be instantiated directly."""
        with pytest.raises(TypeError):
            QuizMode([])  # type: ignore

    def test_empty_cards_raises_error(self, sample_cards):
        """Test that empty card list raises ValueError."""
        with pytest.raises(
            ValueError, match="Cannot create quiz mode with empty card list"
        ):
            SequentialMode([])


class TestSequentialMode:
    """Test cases for SequentialMode strategy."""

    def test_initialization(self, sample_cards):
        """Test SequentialMode initialization."""
        mode = SequentialMode(sample_cards)
        assert mode.cards == sample_cards
        assert mode.total_cards == 5
        assert mode.current_index == 0
        assert not mode.session_initialized

    def test_initialize_session(self, sample_cards):
        """Test session initialization."""
        mode = SequentialMode(sample_cards)
        mode.initialize_session()
        assert mode.session_initialized
        assert mode.current_index == 0

    def test_sequential_order(self, sample_cards):
        """Test that cards are returned in sequential order."""
        mode = SequentialMode(sample_cards)
        mode.initialize_session()

        # Test each card is returned in order
        for i in range(5):
            assert mode.has_remaining_cards()
            card = mode.next_card()
            assert card == sample_cards[i]
            assert mode.current_index == i + 1

        # Test no more cards after completion
        assert not mode.has_remaining_cards()
        assert mode.next_card() is None

    def test_next_card_without_initialization_raises_error(self, sample_cards):
        """Test that calling next_card before initialization raises error."""
        mode = SequentialMode(sample_cards)
        with pytest.raises(RuntimeError, match="Session must be initialized"):
            mode.next_card()

    def test_record_result(self, sample_cards):
        """Test recording results."""
        mode = SequentialMode(sample_cards)
        mode.initialize_session()

        card = mode.next_card()
        mode.record_result(card, "user answer", True)

        assert len(mode.results) == 1
        result = mode.results[0]
        assert result.card == card
        assert result.user_answer == "user answer"
        assert result.is_correct

    def test_record_result_without_initialization_raises_error(self, sample_cards):
        """Test that recording result before initialization raises error."""
        mode = SequentialMode(sample_cards)
        card = sample_cards[0]

        with pytest.raises(RuntimeError, match="Session must be initialized"):
            mode.record_result(card, "answer", True)

    def test_session_summary(self, sample_cards):
        """Test session summary calculation."""
        mode = SequentialMode(sample_cards)
        mode.initialize_session()

        # Test empty summary
        summary = mode.get_session_summary()
        assert summary["total_questions"] == 0
        assert summary["accuracy_percentage"] == 0.0
        assert summary["missed_terms"] == []

        # Record some results
        card1 = mode.next_card()
        mode.record_result(card1, "A1", True)  # Correct

        card2 = mode.next_card()
        mode.record_result(card2, "wrong", False)  # Incorrect

        # Test summary with results
        summary = mode.get_session_summary()
        assert summary["total_questions"] == 2
        assert summary["accuracy_percentage"] == 50.0
        assert summary["missed_terms"] == ["Q2"]


class TestRandomMode:
    """Test cases for RandomMode strategy."""

    def test_initialization_with_seed(self, sample_cards):
        """Test RandomMode initialization with seed."""
        mode = RandomMode(sample_cards, random_seed=42)
        assert mode.cards == sample_cards
        assert mode.total_cards == 5
        assert mode.random_seed == 42
        assert mode.current_position == 0
        assert not mode.session_initialized

    def test_initialize_session_with_seed(self, sample_cards):
        """Test session initialization with deterministic seed."""
        mode = RandomMode(sample_cards, random_seed=42)
        mode.initialize_session()

        assert mode.session_initialized
        assert len(mode.shuffled_indices) == 5
        assert set(mode.shuffled_indices) == {0, 1, 2, 3, 4}  # All indices present
        assert mode.current_position == 0

    def test_deterministic_behavior_with_seed(self, sample_cards):
        """Test that same seed produces same order."""
        mode1 = RandomMode(sample_cards, random_seed=42)
        mode1.initialize_session()

        mode2 = RandomMode(sample_cards, random_seed=42)
        mode2.initialize_session()

        # Same seed should produce same shuffle
        assert mode1.shuffled_indices == mode2.shuffled_indices

    def test_all_cards_presented_once(self, sample_cards):
        """Test that all cards are presented exactly once."""
        mode = RandomMode(sample_cards, random_seed=42)
        mode.initialize_session()

        presented_cards = []
        while mode.has_remaining_cards():
            card = mode.next_card()
            presented_cards.append(card)

        # All cards should be presented exactly once
        assert len(presented_cards) == 5
        assert set(presented_cards) == set(sample_cards)

        # No more cards after completion
        assert not mode.has_remaining_cards()
        assert mode.next_card() is None

    def test_random_order_different_from_sequential(self, sample_cards):
        """Test that random mode produces different order than sequential."""
        mode = RandomMode(sample_cards, random_seed=1)
        mode.initialize_session()

        random_order = []
        while mode.has_remaining_cards():
            card = mode.next_card()
            random_order.append(card)

        # With seed=1, order should be different from sequential
        # (this is probabilistic but seed=1 should shuffle)
        sequential_order = sample_cards
        assert random_order != sequential_order


class TestAdaptiveMode:
    """Test cases for AdaptiveMode strategy."""

    def test_initialization(self, sample_cards):
        """Test AdaptiveMode initialization."""
        mode = AdaptiveMode(sample_cards)
        assert mode.cards == sample_cards
        assert mode.total_cards == 5
        assert len(mode.incorrect_cards) == 0
        assert len(mode.remaining_cards) == 0
        assert len(mode.cards_to_review) == 0
        assert not mode.session_initialized

    def test_initialize_session(self, sample_cards):
        """Test session initialization."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        assert mode.session_initialized
        assert mode.remaining_cards == {0, 1, 2, 3, 4}
        assert len(mode.incorrect_cards) == 0
        assert len(mode.cards_to_review) == 0

    def test_initial_card_order(self, sample_cards):
        """Test initial card presentation order."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # First few cards should be in order (using min for deterministic behavior)
        card1 = mode.next_card()
        assert card1 == sample_cards[0]  # Index 0 (minimum)

        card2 = mode.next_card()
        assert card2 == sample_cards[1]  # Index 1 (next minimum)

    def test_incorrect_answer_prioritization(self, sample_cards):
        """Test that incorrect cards are prioritized for review."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Get first card and mark as incorrect
        card1 = mode.next_card()
        assert card1 == sample_cards[0]  # Should be first card (index 0)
        mode.record_result(card1, "wrong", False)

        # The incorrect card should be tracked and queued for review
        assert 0 in mode.incorrect_cards  # Card 1 index
        assert 0 in mode.cards_to_review  # Card 1 queued for review

        # Get second card and mark as correct
        card2 = mode.next_card()
        mode.record_result(card2, "A2", True)

    def test_review_card_presentation(self, sample_cards):
        """Test that review cards are presented before new cards."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Get first card and mark incorrect
        card1 = mode.next_card()  # Index 0 (Q1)
        assert card1 == sample_cards[0]
        mode.record_result(card1, "wrong", False)

        # The next card should be the review card (Q1 again) because it has priority
        card2 = mode.next_card()
        assert card2 == sample_cards[0]  # Same card for review
        mode.record_result(card2, "A1", True)  # Get it right this time

        # Now get the next new card
        card3 = mode.next_card()
        assert card3 == sample_cards[1]  # Q2 - next new card

    def test_has_remaining_cards_with_review_queue(self, sample_cards):
        """Test has_remaining_cards considers both new and review cards."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Process all cards
        all_cards = []
        while mode.has_remaining_cards():
            card = mode.next_card()
            all_cards.append(card)
            # Mark first two as incorrect to test review mechanism
            is_correct = len(all_cards) > 2
            mode.record_result(card, "answer", is_correct)

        # Should have processed more cards due to reviews
        assert len(all_cards) > 5  # More than original 5 due to reviews

    def test_session_summary_with_adaptive_results(self, sample_cards):
        """Test session summary calculation with adaptive mode results."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Process some cards with mixed results
        card1 = mode.next_card()
        mode.record_result(card1, "wrong", False)

        # card2 is actually the retry of card1 (adaptive mode shows failed cards)
        card2 = mode.next_card()
        assert card2.front == card1.front  # Same card being retried
        mode.record_result(card2, card2.back, True)  # Answer correctly this time

        summary = mode.get_session_summary()
        assert summary["total_questions"] == 2
        assert summary["accuracy_percentage"] == 50.0
        # Q1 should NOT be in missed terms since it was eventually answered correctly
        assert "Q1" not in summary["missed_terms"]
        assert len(summary["missed_terms"]) == 0


class TestCardResult:
    """Test cases for CardResult dataclass."""

    def test_card_result_creation(self, sample_cards):
        """Test CardResult creation."""
        card = sample_cards[0]
        result = CardResult(
            card_index=0,
            card=card,
            user_answer="test answer",
            correct_answer="A1",
            is_correct=True,
        )

        assert result.card_index == 0
        assert result.card == card
        assert result.user_answer == "test answer"
        assert result.correct_answer == "A1"
        assert result.is_correct


class TestAdaptiveModeProgressTracking:
    """Test adaptive mode progress tracking and session statistics."""

    def test_question_counter_with_repeated_cards(self, sample_cards):
        """Test question counter behavior when cards are repeated for review."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Get first card and answer incorrectly
        card1 = mode.next_card()
        assert card1 is not None
        original_front = card1.front
        mode.record_result(card1, "wrong", False)

        # Adaptive mode immediately shows failed card again
        repeated_card = mode.next_card()
        assert repeated_card is not None
        assert repeated_card.front == original_front  # Same card appears immediately

        # Answer correctly this time
        mode.record_result(repeated_card, repeated_card.back, True)

        # Get next new card
        card2 = mode.next_card()
        assert card2 is not None
        assert card2.front != original_front  # Different card
        mode.record_result(card2, card2.back, True)

        # Check session summary
        summary = mode.get_session_summary()

        # Fixed: tracks all attempts as separate questions (3 total attempts)
        assert summary["total_questions"] == 3  # 3 total attempts

        # Fixed: progress display shows unique card progress in adaptive mode
        # User sees "Question 1/3", "Question 1/3" (retry), "Question 2/3"

    def test_missed_terms_with_multiple_attempts(self, sample_cards):
        """Test missed terms tracking when same card is failed multiple times."""
        mode = AdaptiveMode(sample_cards)
        mode.initialize_session()

        # Get first card and fail it
        card1 = mode.next_card()
        assert card1 is not None
        original_front = card1.front
        mode.record_result(card1, "wrong1", False)

        # Adaptive mode immediately shows same card again - fail it again
        repeated_card = mode.next_card()
        assert repeated_card.front == original_front
        mode.record_result(repeated_card, "wrong2", False)

        # Try the card a third time - succeed this time
        repeated_card2 = mode.next_card()
        assert repeated_card2.front == original_front
        mode.record_result(repeated_card2, repeated_card2.back, True)

        # Check session summary
        summary = mode.get_session_summary()

        # Fixed behavior: missed terms now only includes cards never answered correctly
        missed_terms = summary["missed_terms"]
        assert (
            len(missed_terms) == 0
        )  # Empty since card was ultimately answered correctly

        # Fixed: Eventually correct cards don't appear in missed terms

    def test_adaptive_mode_complete_session_flow(self, sample_cards):
        """Test complete adaptive mode session with retries and final outcomes."""
        mode = AdaptiveMode(sample_cards[:3])  # Use only 3 cards for cleaner test
        mode.initialize_session()

        # Answer first card incorrectly, then correctly
        card1 = mode.next_card()
        original_front = card1.front
        mode.record_result(card1, "wrong", False)

        # Same card appears immediately for retry
        repeated_card = mode.next_card()
        assert repeated_card.front == original_front
        mode.record_result(repeated_card, repeated_card.back, True)

        # Answer remaining cards correctly
        card2 = mode.next_card()
        mode.record_result(card2, card2.back, True)

        card3 = mode.next_card()
        mode.record_result(card3, card3.back, True)

        # Session should be complete now
        assert not mode.has_remaining_cards()

        # Verify final session statistics
        summary = mode.get_session_summary()
        assert summary["total_questions"] == 4  # 4 total attempts (1 retry)

        # Check that accuracy reflects all attempts
        correct_attempts = sum(1 for result in mode.results if result.is_correct)
        assert correct_attempts == 3  # 3 out of 4 attempts were correct
        assert summary["accuracy_percentage"] == 75.0

        # Check missed terms - empty since all cards eventually answered correctly
        missed_terms = summary["missed_terms"]
        assert (
            len(missed_terms) == 0
        )  # Empty since card was eventually answered correctly

    def test_missed_terms_for_permanently_failed_cards(self, sample_cards):
        """Test that cards never answered correctly appear in missed terms."""
        mode = AdaptiveMode(sample_cards[:2])  # Use only 2 cards
        mode.initialize_session()

        # First card - fail it multiple times, then succeed to move on
        card1 = mode.next_card()
        card1_front = card1.front
        mode.record_result(card1, "wrong1", False)

        # Retry card1 - fail again
        repeated_card1 = mode.next_card()
        assert repeated_card1.front == card1_front
        mode.record_result(repeated_card1, "wrong2", False)

        # Retry card1 again - succeed to move on
        repeated_card1_again = mode.next_card()
        assert repeated_card1_again.front == card1_front
        mode.record_result(repeated_card1_again, repeated_card1_again.back, True)

        # Get second card and fail it (final state)
        card2 = mode.next_card()
        card2_front = card2.front
        mode.record_result(card2, "wrong", False)

        # Try to continue but should be done
        # (in a real scenario, user might exit here)

        # Check session summary
        summary = mode.get_session_summary()

        # Only card2 should appear in missed terms since it was never answered correctly
        missed_terms = summary["missed_terms"]
        assert len(missed_terms) == 1
        assert missed_terms[0] == card2_front  # card2 was never answered correctly
