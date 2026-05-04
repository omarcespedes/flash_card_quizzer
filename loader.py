"""
JSON file loading module for flashcard data.

This module handles reading and parsing JSON files containing flashcard data,
supporting both array and object formats as specified in the requirements.
"""

import json
from pathlib import Path
from typing import Any, Dict, List

from errors import FileNotFoundError, InvalidJSONError, InvalidStructureError


def load_json_file(file_path: str) -> Any:
    """
    Load and parse a JSON file.

    Args:
        file_path: Path to the JSON file

    Returns:
        Parsed JSON data

    Raises:
        FileNotFoundError: If the file doesn't exist
        InvalidJSONError: If the file contains malformed JSON
    """
    path = Path(file_path)

    # Check if file exists
    if not path.exists():
        raise FileNotFoundError(file_path)

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as e:
        raise InvalidJSONError(file_path, str(e)) from e
    except (OSError, IOError) as e:
        raise FileNotFoundError(file_path) from e


def normalize_json_structure(data: Any) -> List[Dict[str, Any]]:
    """
    Normalize JSON data to a standard list of card dictionaries.

    Supports two input formats:
    1. Array format: [{"front": "...", "back": "..."}, ...]
    2. Object format: {"cards": [{"front": "...", "back": "..."}, ...]}

    Args:
        data: Raw JSON data

    Returns:
        List of card dictionaries

    Raises:
        InvalidStructureError: If the JSON structure is not supported
    """
    # Handle array format: [{"front": "...", "back": "..."}, ...]
    if isinstance(data, list):
        return data

    # Handle object format: {"cards": [{"front": "...", "back": "..."}, ...]}
    if isinstance(data, dict):
        if "cards" in data:
            cards_data = data["cards"]
            if isinstance(cards_data, list):
                return cards_data
            else:
                raise InvalidStructureError(
                    f"'cards' field must be a list, got {type(cards_data).__name__}"
                )
        else:
            raise InvalidStructureError("Object format must contain a 'cards' key")

    # Unsupported structure
    raise InvalidStructureError(
        f"Top-level JSON must be an array or object, got {type(data).__name__}"
    )


def load_flashcard_data(file_path: str) -> List[Dict[str, Any]]:
    """
    Load flashcard data from a JSON file and normalize it to a standard format.

    This is the main entry point for loading flashcard data. It handles both
    supported JSON formats and returns a normalized list of card dictionaries.

    Args:
        file_path: Path to the JSON file containing flashcard data

    Returns:
        List of card dictionaries, each containing 'front' and 'back' keys

    Raises:
        FileNotFoundError: If the file doesn't exist or can't be read
        InvalidJSONError: If the file contains malformed JSON
        InvalidStructureError: If the JSON structure is not supported
    """
    # Load the raw JSON data
    raw_data = load_json_file(file_path)

    # Normalize to standard format
    normalized_data = normalize_json_structure(raw_data)

    return normalized_data
