# How to Play - CLI Flashcard Quizzer

Welcome to the CLI Flashcard Quizzer! This interactive command-line application helps you study and memorize flashcards with different quiz modes designed to optimize your learning experience.

## 🎮 Getting Started

### Basic Command Structure
```bash
python main.py -f <flashcard_file> -m <mode> [options]
```

### Required Arguments
- `-f, --file`: Path to your JSON flashcard file
- `-m, --mode`: Quiz mode (sequential, random, adaptive)

### Optional Arguments
- `--stats`: Show deck statistics without starting the quiz
- `--seed`: Random seed for reproducible random mode (for testing)

## 📁 Flashcard File Format

Your flashcard file should be a JSON file in one of these formats:

### Array Format
```json
[
    {
        "front": "What keyword is used to define a function in Python?",
        "back": "def"
    },
    {
        "front": "What built-in function returns the length of a sequence?", 
        "back": "len()"
    }
]
```

### Object Format
```json
{
    "cards": [
        {
            "front": "What keyword is used to define a function in Python?",
            "back": "def"
        },
        {
            "front": "What built-in function returns the length of a sequence?",
            "back": "len()"
        }
    ]
}
```

## 🎯 Quiz Modes

### Sequential Mode (`-m sequential`)
**Best for**: First-time study, systematic review

- **How it works**: Cards are presented in the exact order they appear in your file
- **Behavior**: Each card is shown once, from first to last
- **Progress**: Shows linear progression (Question 1/5, Question 2/5, etc.)
- **Use case**: When you want to study cards in a specific order or review material systematically

**Example:**
```bash
python main.py -f data/python_basics.json -m sequential
```

### Random Mode (`-m random`)
**Best for**: Testing knowledge, avoiding pattern memorization

- **How it works**: Cards are shuffled randomly at the start of each session
- **Behavior**: Each card is shown exactly once in random order
- **Progress**: Shows linear progression through randomized deck
- **Use case**: When you want to test your knowledge without relying on card order

**Example:**
```bash
python main.py -f data/python_basics.json -m random
```

**With reproducible seed (for testing):**
```bash
python main.py -f data/python_basics.json -m random --seed 42
```

### Adaptive Mode (`-m adaptive`) 🧠
**Best for**: Efficient learning, focusing on difficult cards

- **How it works**: Cards you get wrong are immediately shown again for review
- **Behavior**: 
  - Cards are initially presented in random order
  - When you answer incorrectly, the card goes into a review queue
  - Incorrect cards are shown immediately for retry
  - Correct cards are removed from rotation
  - Session continues until all cards are answered correctly at least once
- **Progress**: Shows unique cards attempted vs total cards (handles retries intelligently)
- **Use case**: When you want to focus extra practice on challenging material

**Example:**
```bash
python main.py -f data/python_basics.json -m adaptive
```

## 🎮 Playing the Game

### During a Quiz Session

1. **Question Display**: Each question shows:
   ```
   Question 2/5:
   📝 What keyword is used to define a function in Python?
   
   Your answer: 
   ```

2. **Answer Input**: 
   - Type your answer and press Enter
   - Answers are case-insensitive
   - Leading/trailing spaces are automatically trimmed

3. **Immediate Feedback**:
   - ✅ **Correct**: `✓ Correct!`
   - ❌ **Incorrect**: `✗ Incorrect. The correct answer is: def`

4. **Progress Updates**: Periodic progress bars show your current accuracy:
   ```
   Progress: [████████████████████] 75.0% correct
   ```

### Exiting the Quiz

You can exit the quiz at any time using:
- Type `exit` (case-insensitive) when prompted for an answer
- Press `Ctrl+C` to interrupt
- The game will show your current progress before exiting

## 📊 Session Results

At the end of each quiz session, you'll see:

```
==================================================
QUIZ COMPLETE!
==================================================
Mode: Adaptive
Total Questions: 8
Accuracy: 75.0%

Terms to review (2):
  • What function returns the length?
  • What operator is used for string formatting?
```

### Statistics Explained

- **Mode**: Which quiz mode was used
- **Total Questions**: Number of question attempts (includes retries in adaptive mode)
- **Accuracy**: Percentage of correct answers out of total attempts
- **Terms to review**: Cards that were never answered correctly during the session

## 🏆 Learning Tips

### For Sequential Mode
- Use for initial learning of new material
- Good for reviewing organized content in logical order
- Helps build understanding of related concepts presented together

### For Random Mode  
- Use to test retention without relying on context clues
- Great for final review before exams
- Helps identify knowledge gaps across different topics

### For Adaptive Mode
- Most efficient for learning - focuses time on difficult cards
- Excellent for review sessions where you want to strengthen weak areas
- Automatically provides spaced repetition for incorrect answers
- Progress tracking shows unique cards mastered, not just attempts

## ⚙️ Advanced Features

### Deck Statistics
View information about your flashcard deck without starting a quiz:

```bash
python main.py -f data/python_basics.json --stats
```

Output:
```
📊 Flashcard Deck Statistics
==================================================
File: data/python_basics.json
Total Cards: 25
Deck Name: Python Basics

Sample Cards:
1. What keyword is used to define a function in Python?
2. What built-in function returns the length of a sequence?
3. What data type is used to store key-value pairs?
```

### Reproducible Random Sessions
For testing or sharing specific quiz sequences:

```bash
python main.py -f data/python_basics.json -m random --seed 12345
```

## 🛠️ Troubleshooting

### Common Issues

**"Could not find the JSON file"**
- Check that the file path is correct
- Verify the file exists and is readable

**"The file is not valid JSON"**  
- Check for syntax errors in your JSON file
- Ensure proper quotes and comma placement

**"Unsupported JSON structure"**
- Use either array format `[{...}]` or object format `{"cards": [{...}]}`
- Each card must have "front" and "back" fields

**"Missing required fields"**
- Every card must have both "front" and "back" fields
- Both fields must be non-empty strings

## 🎯 Example Session

```bash
$ python main.py -f data/python_basics.json -m adaptive

🎓 Flashcard Quiz
==================================================
Deck: Python Basics
Cards: 5
Mode: Adaptive

Instructions:
• Type your answer and press Enter
• Type 'exit' at any time to quit  
• Press Ctrl+C to interrupt
==================================================

Question 1/5:
📝 What keyword is used to define a function in Python?

Your answer: function
✗ Incorrect. The correct answer is: def

Question 1/5:
📝 What keyword is used to define a function in Python?

Your answer: def
✓ Correct!

Question 2/5:
📝 What built-in function returns the length of a sequence?

Your answer: len()
✓ Correct!

...

==================================================
QUIZ COMPLETE!
==================================================
Mode: Adaptive
Total Questions: 6
Accuracy: 83.3%

🎉 Perfect score! You got all questions correct!
```

Enjoy studying with your CLI Flashcard Quizzer! 📚✨