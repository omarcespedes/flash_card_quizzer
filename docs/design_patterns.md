# Design Patterns in CLI Flashcard Quizzer

This document details the design patterns implemented in our CLI Flashcard Quizzer project. These patterns were chosen to create a maintainable, extensible, and well-organized codebase that demonstrates software engineering best practices.

## 1. Strategy Pattern ⭐

The Strategy pattern is the core architectural pattern of our quiz system, allowing different quiz modes to use different algorithms for presenting flashcards while maintaining a common interface.

### Implementation: Quiz Mode Strategies

**Location**: `quiz_modes.py`

```python
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Set
from models import Flashcard

class QuizMode(ABC):
    """Abstract base class for quiz modes (Strategy interface)."""
    
    @abstractmethod
    def initialize_session(self) -> None:
        """Initialize the quiz session."""
        pass
    
    @abstractmethod 
    def next_card(self) -> Optional[Flashcard]:
        """Get the next card to present."""
        pass
    
    @abstractmethod
    def has_remaining_cards(self) -> bool:
        """Check if more cards remain."""
        pass
    
    @abstractmethod
    def record_result(self, card: Flashcard, user_answer: str, is_correct: bool) -> None:
        """Record the result of a card attempt."""
        pass

class SequentialMode(QuizMode):
    """Strategy: Present cards in original order."""
    
    def initialize_session(self) -> None:
        self.current_position = 0
        self.session_initialized = True
    
    def next_card(self) -> Optional[Flashcard]:
        if self.current_position >= len(self.cards):
            return None
        card = self.cards[self.current_position]
        self.current_position += 1
        return card

class RandomMode(QuizMode):
    """Strategy: Present cards in shuffled order."""
    
    def __init__(self, cards: List[Flashcard], random_seed: Optional[int] = None):
        super().__init__(cards)
        self.random_seed = random_seed
        self.shuffled_indices: List[int] = []
    
    def initialize_session(self) -> None:
        self.shuffled_indices = list(range(len(self.cards)))
        if self.random_seed is not None:
            rng = random.Random(self.random_seed)
            rng.shuffle(self.shuffled_indices)
        else:
            random.shuffle(self.shuffled_indices)

class AdaptiveMode(QuizMode):
    """Strategy: Prioritize incorrectly answered cards for review."""
    
    def __init__(self, cards: List[Flashcard]):
        super().__init__(cards)
        self.cards_to_review: List[int] = []  # Review queue for failed cards
        self.remaining_cards: Set[int] = set()
    
    def next_card(self) -> Optional[Flashcard]:
        # Prioritize cards in review queue
        if self.cards_to_review:
            card_index = self.cards_to_review.pop(0)
            return self.cards[card_index]
        
        # Get next unshown card
        if self.remaining_cards:
            card_index = min(self.remaining_cards)
            self.remaining_cards.remove(card_index)
            return self.cards[card_index]
        
        return None
    
    def _handle_card_result(self, result: CardResult) -> None:
        if not result.is_correct:
            # Add to review queue for immediate retry
            self.cards_to_review.append(result.card_index)
```

**Context Class (Quiz Engine)** - `quiz_engine.py`:
```python
class QuizEngine:
    """Context class that uses quiz mode strategies."""
    
    def __init__(self, cards: List[Flashcard]):
        self.cards = cards
        self.mode: Optional[QuizMode] = None  # Strategy reference
    
    def set_mode(self, mode_name: str, random_seed: Optional[int] = None) -> bool:
        """Set the quiz strategy at runtime."""
        result = create_quiz_mode(mode_name, self.cards, random_seed)
        if isinstance(result, str):
            return False
        self.mode = result
        return True
    
    def get_next_card(self) -> Optional[Flashcard]:
        """Delegate to current strategy."""
        if self.mode is None:
            raise RuntimeError("No quiz mode set")
        return self.mode.next_card()
```

### Why Strategy Pattern Here?
- **Multiple algorithms**: Three different ways to present flashcards
- **Runtime selection**: User chooses mode via command line
- **Easy extension**: Adding new modes requires only implementing the interface
- **No conditionals**: No giant if/else blocks for different behaviors

### Benefits Realized
1. **Extensibility**: New quiz modes can be added without modifying existing code
2. **Testability**: Each strategy can be tested independently
3. **Separation of Concerns**: Each mode focuses on its specific algorithm
4. **Runtime Flexibility**: Users can choose different study strategies

## 2. Factory Pattern ⭐

The Factory pattern encapsulates object creation logic, allowing our quiz system to create different quiz mode instances based on string names without the client needing to know the concrete classes.

### Implementation: Quiz Mode Factory

**Location**: `quiz_factory.py`

```python
from typing import List, Optional, Union
from models import Flashcard
from quiz_modes import QuizMode, SequentialMode, RandomMode, AdaptiveMode
from errors import FlashcardError

class InvalidQuizModeError(FlashcardError):
    """Raised when an invalid quiz mode is requested."""
    
    def __init__(self, mode: str, available_modes: List[str]):
        available_str = ", ".join(available_modes)
        technical_msg = f"Invalid quiz mode: '{mode}'"
        user_msg = f"Invalid quiz mode '{mode}'. Available modes: {available_str}"
        super().__init__(technical_msg, user_msg)

class QuizModeFactory:
    """Factory class for creating QuizMode instances."""
    
    # Registry of available modes
    _mode_registry = {
        "sequential": SequentialMode,
        "random": RandomMode, 
        "adaptive": AdaptiveMode
    }
    
    @classmethod
    def create_mode(
        cls, 
        mode_name: str, 
        cards: List[Flashcard], 
        random_seed: Optional[int] = None
    ) -> QuizMode:
        """Create a quiz mode instance by name."""
        
        # Normalize mode name
        normalized_mode = mode_name.strip().lower()
        
        # Validate mode name
        if normalized_mode not in cls._mode_registry:
            available_modes = list(cls._mode_registry.keys())
            raise InvalidQuizModeError(mode_name, available_modes)
        
        # Validate cards
        if not cards:
            raise ValueError("Cannot create quiz mode with empty card list")
        
        # Get the mode class
        mode_class = cls._mode_registry[normalized_mode]
        
        # Create instance with appropriate parameters
        if normalized_mode == "random" and random_seed is not None:
            return mode_class(cards, random_seed)
        else:
            return mode_class(cards)
    
    @classmethod
    def get_available_modes(cls) -> List[str]:
        """Get list of available mode names."""
        return list(cls._mode_registry.keys())
    
    @classmethod
    def is_valid_mode(cls, mode_name: str) -> bool:
        """Check if a mode name is valid."""
        return mode_name.strip().lower() in cls._mode_registry

# Convenience function for easy access
def create_quiz_mode(
    mode_name: str, 
    cards: List[Flashcard], 
    random_seed: Optional[int] = None
) -> Union[QuizMode, str]:
    """
    Create a quiz mode instance. Returns QuizMode on success, error message on failure.
    """
    try:
        return QuizModeFactory.create_mode(mode_name, cards, random_seed)
    except (InvalidQuizModeError, ValueError) as e:
        return e.user_message if hasattr(e, 'user_message') else str(e)
```

**Usage in Quiz Engine** - `quiz_engine.py`:
```python
def set_mode(self, mode_name: str, random_seed: Optional[int] = None) -> bool:
    """Set the quiz mode using the factory."""
    result = create_quiz_mode(mode_name, self.cards, random_seed)
    
    if isinstance(result, str):
        # Error occurred, result is error message
        return False
    
    self.mode = result  # QuizMode instance
    return True
```

### Why Factory Pattern Here?
- **Encapsulation**: Object creation logic is centralized and hidden from clients
- **Validation**: Factory validates mode names and parameters before creation
- **Flexibility**: Easy to add new modes by updating the registry
- **Error Handling**: Consistent error handling for invalid inputs
- **User-Friendly**: CLI users just pass string names, not class references

### Benefits Realized
1. **Clean CLI Interface**: Users can specify modes with simple strings like "adaptive"
2. **Centralized Validation**: All mode validation happens in one place
3. **Easy Extension**: New modes added by updating the registry dictionary
4. **Type Safety**: Returns either QuizMode instance or error message
5. **Consistent Error Messages**: Standardized user-friendly error messages

## 3. Immutable Data Objects Pattern (Dataclasses) ⭐

While not a traditional GoF pattern, immutability is a crucial design principle implemented throughout our project to ensure data integrity and prevent accidental mutations.

### Implementation: Immutable Flashcards

**Location**: `models.py`

```python
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)  # Makes instances immutable
class Flashcard:
    """Immutable flashcard with question and answer."""
    front: str
    back: str
    
    def __post_init__(self):
        """Validate data after initialization."""
        if not isinstance(self.front, str) or not self.front.strip():
            raise ValueError("Front must be a non-empty string")
        if not isinstance(self.back, str) or not self.back.strip():
            raise ValueError("Back must be a non-empty string")
        
        # Normalize whitespace (using object.__setattr__ due to frozen=True)
        object.__setattr__(self, 'front', self.front.strip())
        object.__setattr__(self, 'back', self.back.strip())

@dataclass(frozen=True)
class FlashcardDeck:
    """Immutable collection of flashcards."""
    cards: List[Flashcard]
    name: str = "Untitled Deck"
    
    def __post_init__(self):
        """Validate deck data."""
        if not isinstance(self.cards, list):
            raise ValueError("Cards must be a list")
        if not self.cards:
            raise ValueError("Deck cannot be empty")
        if not isinstance(self.name, str):
            raise ValueError("Name must be a string")
    
    @property
    def size(self) -> int:
        """Get the number of cards in the deck."""
        return len(self.cards)

@dataclass
class QuizSession:
    """Represents a completed quiz session with results (mutable for building results)."""
    mode_name: str
    total_questions: int
    accuracy_percentage: float
    missed_terms: List[str]
    completed: bool = True

@dataclass(frozen=True)
class CardResult:
    """Immutable record of a card attempt."""
    card_index: int
    card: Flashcard
    user_answer: str
    correct_answer: str
    is_correct: bool
```

### Why Immutable Objects?
- **Thread Safety**: Immutable objects are inherently thread-safe
- **Predictability**: Objects can't be accidentally modified after creation
- **Hashability**: Can be used as dictionary keys or in sets
- **Debugging**: Easier to reason about state changes
- **Functional Programming**: Supports functional programming principles

### Benefits Realized
1. **Data Integrity**: Flashcards can't be accidentally modified during quiz sessions
2. **Simplified Testing**: Test data remains constant across test runs
3. **Memory Efficiency**: Python can optimize immutable objects
4. **Clear Contracts**: APIs clearly indicate what can and cannot be modified
5. **Easier Reasoning**: No hidden state mutations to track

## 4. Error Hierarchy Pattern ⭐

A well-designed exception hierarchy provides clear, user-friendly error handling while maintaining technical details for debugging.

### Implementation: Custom Exception Hierarchy

**Location**: `errors.py`

```python
class FlashcardError(Exception):
    """Base exception class for all flashcard-related errors."""
    
    def __init__(self, message: str, user_message: str = None):
        """
        Initialize flashcard error.
        
        Args:
            message: Technical error message for developers/logs
            user_message: User-friendly message for end users
        """
        super().__init__(message)
        self.user_message = user_message or message

class FileNotFoundError(FlashcardError):
    """Raised when a flashcard file cannot be found."""
    
    def __init__(self, file_path: str):
        technical_msg = f"File not found: {file_path}"
        user_msg = "Could not find the JSON file. Please verify the path and try again."
        super().__init__(technical_msg, user_msg)
        self.file_path = file_path

class InvalidJSONError(FlashcardError):
    """Raised when a file contains invalid JSON."""
    
    def __init__(self, file_path: str, json_error: str):
        technical_msg = f"Invalid JSON in {file_path}: {json_error}"
        user_msg = "The file is not valid JSON. Please fix formatting and try again."
        super().__init__(technical_msg, user_msg)
        self.file_path = file_path
        self.json_error = json_error

class InvalidStructureError(FlashcardError):
    """Raised when JSON has unsupported structure."""
    
    def __init__(self, structure_type: str):
        technical_msg = f"Invalid JSON structure: {structure_type}"
        user_msg = 'Unsupported JSON structure. Use either a card array or an object with a "cards" array.'
        super().__init__(technical_msg, user_msg)

class MissingFieldsError(FlashcardError):
    """Raised when flashcards are missing required fields."""
    
    def __init__(self, missing_fields: List[str], card_index: Optional[int] = None):
        fields_str = '", "'.join(missing_fields)
        
        if card_index is not None:
            technical_msg = f'Card {card_index} missing required fields: "{fields_str}"'
        else:
            technical_msg = f'Missing required fields: "{fields_str}"'
        
        user_msg = 'One or more cards are missing required fields: "front" and "back".'
        super().__init__(technical_msg, user_msg)
        self.missing_fields = missing_fields

class InvalidFieldTypeError(FlashcardError):
    """Raised when card fields have invalid types."""
    
    def __init__(self, field_name: str, actual_type: str, card_index: Optional[int] = None):
        if card_index is not None:
            technical_msg = f'Card {card_index} field "{field_name}" has invalid type: {actual_type}'
        else:
            technical_msg = f'Field "{field_name}" has invalid type: {actual_type}'
        
        user_msg = 'Card fields "front" and "back" must be non-empty strings.'
        super().__init__(technical_msg, user_msg)
```

### Why Custom Error Hierarchy?
- **User Experience**: Technical errors become user-friendly messages
- **Debugging**: Detailed technical information preserved for developers
- **Specific Handling**: Different error types can be handled differently
- **Internationalization**: Easy to translate user messages
- **Logging**: Technical details can be logged while users see friendly messages

### Benefits Realized
1. **No Raw Tracebacks**: Users never see Python stack traces
2. **Actionable Messages**: Error messages tell users what to do
3. **Developer-Friendly**: Technical details preserved for debugging
4. **Hierarchical**: Can catch all flashcard errors or specific types
5. **Consistent Experience**: All errors follow the same pattern

## 5. Composition Over Inheritance ⭐

Rather than complex inheritance hierarchies, our project uses composition to build functionality by combining simpler objects.

### Implementation: Quiz Engine Composition

**Location**: `quiz_engine.py`

```python
class QuizEngine:
    """
    Orchestrates quiz sessions using composition instead of inheritance.
    
    Instead of creating a complex inheritance hierarchy like:
    - BaseQuizEngine -> SequentialQuizEngine -> AdaptiveSequentialQuizEngine
    
    We use composition:
    - QuizEngine HAS-A QuizMode (Strategy)
    - QuizEngine HAS-A List of Flashcards
    - QuizEngine HAS-A QuizSession (results)
    """
    
    def __init__(self, cards: List[Flashcard]):
        # Composition: Quiz engine contains flashcards
        self.cards = cards
        
        # Composition: Quiz engine uses a quiz mode strategy
        self.mode: Optional[QuizMode] = None
        
        # Composition: Quiz engine produces a session
        self.current_session: Optional[QuizSession] = None
    
    def set_mode(self, mode_name: str, random_seed: Optional[int] = None) -> bool:
        """Delegate mode creation to factory (composition)."""
        result = create_quiz_mode(mode_name, self.cards, random_seed)
        
        if isinstance(result, str):
            return False
        
        self.mode = result  # Composition: engine contains mode
        return True
    
    def get_next_card(self) -> Optional[Flashcard]:
        """Delegate to contained strategy."""
        if self.mode is None:
            raise RuntimeError("No quiz mode set")
        return self.mode.next_card()  # Delegation
    
    def submit_answer(self, card: Flashcard, user_answer: str) -> bool:
        """Engine orchestrates, but delegates specifics to mode."""
        if self.mode is None:
            raise RuntimeError("No quiz mode set")
        
        # Engine handles answer comparison
        is_correct = card.back.strip().lower() == user_answer.strip().lower()
        
        # Delegate result recording to mode
        self.mode.record_result(card, user_answer, is_correct)
        
        return is_correct
```

**Contrast with inheritance approach:**
```python
# What we DIDN'T do (inheritance hierarchy)
class BaseQuizEngine(ABC):
    @abstractmethod
    def get_next_card(self): pass

class SequentialQuizEngine(BaseQuizEngine):
    def get_next_card(self): 
        # Sequential logic here
        pass

class RandomQuizEngine(BaseQuizEngine):
    def get_next_card(self):
        # Random logic here  
        pass

class AdaptiveSequentialQuizEngine(SequentialQuizEngine):
    # Complex multiple inheritance problems...
    pass
```

### Why Composition Over Inheritance?
- **Flexibility**: Can change behavior at runtime by swapping composed objects
- **Simpler**: Avoids complex inheritance hierarchies and multiple inheritance
- **Testability**: Each component can be mocked and tested independently
- **Single Responsibility**: Each class has one clear purpose
- **Dependency Injection**: Easy to inject different implementations

### Benefits Realized
1. **Runtime Flexibility**: Quiz modes can be changed without recreating the engine
2. **Easier Testing**: Can mock individual components (mode, cards, session)
3. **Clear Separation**: Engine orchestrates, modes handle algorithms, models hold data
4. **Extensibility**: New modes integrate seamlessly without engine changes
5. **Maintainability**: Simple relationships, no complex inheritance chains

---

## Pattern Implementation Summary

### Design Patterns Successfully Applied

| Pattern | Files | Purpose | Benefits |
|---------|-------|---------|----------|
| **Strategy** | `quiz_modes.py`, `quiz_engine.py` | Different quiz algorithms | Runtime algorithm selection, easy extension |
| **Factory** | `quiz_factory.py` | Quiz mode creation | Centralized validation, user-friendly interface |
| **Immutable Objects** | `models.py` | Data integrity | Thread safety, predictable state |
| **Error Hierarchy** | `errors.py` | User-friendly error handling | No raw tracebacks, actionable messages |
| **Composition** | `quiz_engine.py` | System architecture | Flexibility, testability, maintainability |

### Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   CLI Layer     │    │  Quiz Engine     │    │   Quiz Modes    │
│                 │    │  (Composition)   │    │   (Strategy)    │
│ • cli.py        │────│ • Orchestrates   │────│ • Sequential    │
│ • interaction.py│    │ • Delegates      │    │ • Random        │
│ • colors.py     │    │ • Validates      │    │ • Adaptive      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │ Quiz Factory    │              │
         │              │ (Factory)       │◄─────────────┘
         │              │ • Creates modes │
         │              │ • Validates     │
         │              └─────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Data Layer    │    │     Models       │    │     Errors      │
│                 │    │  (Immutable)     │    │  (Hierarchy)    │
│ • loader.py     │────│ • Flashcard      │    │ • User-friendly │
│ • validator.py  │    │ • FlashcardDeck  │    │ • Technical     │
└─────────────────┘    │ • QuizSession    │    │ • Specific      │
                       └──────────────────┘    └─────────────────┘
```

## Implementation Best Practices Demonstrated

### 1. **Clear Separation of Concerns**
- **Data Layer**: Loading and validation (`loader.py`, `validator.py`, `models.py`)
- **Business Logic**: Quiz algorithms and orchestration (`quiz_modes.py`, `quiz_engine.py`)  
- **User Interface**: CLI and interaction (`cli.py`, `interaction.py`, `colors.py`)
- **Infrastructure**: Error handling and utilities (`errors.py`, factories)

### 2. **Type Safety Throughout**
- Every function has type hints for parameters and return values
- Immutable dataclasses provide compile-time safety
- Factory pattern ensures type-safe object creation

### 3. **Comprehensive Error Handling**
- Custom exception hierarchy separates technical and user messages
- No raw Python tracebacks exposed to users
- Validation at every layer with actionable feedback

### 4. **Testability by Design**
- Strategy pattern allows isolated testing of quiz algorithms
- Composition enables easy mocking of components
- Immutable objects provide consistent test data
- Factory pattern enables test-specific configurations

### 5. **Professional User Experience**
- Command-line interface with proper argument validation
- Cross-platform color support with graceful fallbacks
- Progress tracking and session statistics
- Graceful exit handling (Ctrl+C, 'exit' commands)

## Lessons Learned

### What Worked Well
1. **Strategy + Factory Combination**: Made the system highly extensible
2. **Immutable Data Objects**: Eliminated many categories of bugs
3. **Composition**: Kept the architecture simple and flexible
4. **Error Hierarchy**: Provided excellent user experience
5. **Type Hints**: Caught errors early and improved code clarity

### What We'd Do Differently
1. **Observer Pattern**: Could add for real-time progress notifications
2. **Command Pattern**: For implementing undo/redo in interactive sessions
3. **State Machine**: For more complex quiz flow management
4. **Plugin System**: For user-defined quiz modes

### Performance Considerations
- **Immutable objects**: Small memory overhead, but worth it for safety
- **Strategy pattern**: Minimal runtime overhead
- **Factory validation**: One-time cost at mode creation
- **Composition**: No performance penalty vs inheritance

## Extending the System

### Adding a New Quiz Mode
1. **Implement Strategy Interface**: Create new class inheriting from `QuizMode`
2. **Register in Factory**: Add to `QuizModeFactory._mode_registry`  
3. **Add Tests**: Create comprehensive test suite
4. **Update CLI**: Mode automatically available via factory

### Adding New Error Types
1. **Inherit from Base**: Extend `FlashcardError` with specific error
2. **Dual Messages**: Provide both technical and user-friendly messages
3. **Context Information**: Include relevant data for debugging
4. **Update Handlers**: Ensure error is caught and handled appropriately

This pattern-driven architecture has proven to create maintainable, extensible, and user-friendly software that demonstrates professional software engineering practices.
