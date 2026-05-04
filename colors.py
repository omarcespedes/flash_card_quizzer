"""
Terminal color utilities for cross-platform colored output.

This module provides color formatting functions that work across different
platforms and terminals, with graceful fallback for terminals that don't
support colors.
"""

import os
import sys


class Colors:
    """ANSI color codes for terminal output."""

    # Reset
    RESET = "\033[0m"

    # Regular colors
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bold colors
    BOLD_RED = "\033[1;31m"
    BOLD_GREEN = "\033[1;32m"
    BOLD_YELLOW = "\033[1;33m"
    BOLD_BLUE = "\033[1;34m"

    # Background colors
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"


def _supports_color() -> bool:
    """
    Check if the current terminal supports color output.

    Returns:
        True if colors are supported, False otherwise
    """
    # Check if we're in a CI environment or redirecting output
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False

    # Check environment variables
    if os.getenv("NO_COLOR"):
        return False

    if os.getenv("FORCE_COLOR"):
        return True

    # Check TERM environment variable
    term = os.getenv("TERM", "")
    if term in ("dumb", ""):
        return False

    # Check for common terminals that support color
    if any(
        term_type in term.lower() for term_type in ["color", "ansi", "xterm", "screen"]
    ):
        return True

    # Default to supporting colors on Unix-like systems
    return os.name != "nt" or "ANSICON" in os.environ


# Global flag for color support
_COLOR_SUPPORT = _supports_color()


def colorize(text: str, color: str, bold: bool = False) -> str:
    """
    Apply color formatting to text if terminal supports colors.

    Args:
        text: The text to colorize
        color: Color code from Colors class
        bold: Whether to make text bold

    Returns:
        Colored text if supported, plain text otherwise
    """
    if not _COLOR_SUPPORT:
        return text

    if bold and not color.startswith("\033[1;"):
        # Convert regular color to bold if requested
        color = color.replace("\033[", "\033[1;")

    return f"{color}{text}{Colors.RESET}"


def green(text: str, bold: bool = False) -> str:
    """
    Format text in green color.

    Args:
        text: Text to colorize
        bold: Whether to use bold green

    Returns:
        Green-colored text
    """
    color = Colors.BOLD_GREEN if bold else Colors.GREEN
    return colorize(text, color)


def red(text: str, bold: bool = False) -> str:
    """
    Format text in red color.

    Args:
        text: Text to colorize
        bold: Whether to use bold red

    Returns:
        Red-colored text
    """
    color = Colors.BOLD_RED if bold else Colors.RED
    return colorize(text, color)


def yellow(text: str, bold: bool = False) -> str:
    """
    Format text in yellow color.

    Args:
        text: Text to colorize
        bold: Whether to use bold yellow

    Returns:
        Yellow-colored text
    """
    color = Colors.BOLD_YELLOW if bold else Colors.YELLOW
    return colorize(text, color)


def blue(text: str, bold: bool = False) -> str:
    """
    Format text in blue color.

    Args:
        text: Text to colorize
        bold: Whether to use bold blue

    Returns:
        Blue-colored text
    """
    color = Colors.BOLD_BLUE if bold else Colors.BLUE
    return colorize(text, color)


def success(text: str) -> str:
    """
    Format text as a success message (bold green).

    Args:
        text: Success message text

    Returns:
        Success-formatted text
    """
    return green(text, bold=True)


def error(text: str) -> str:
    """
    Format text as an error message (bold red).

    Args:
        text: Error message text

    Returns:
        Error-formatted text
    """
    return red(text, bold=True)


def warning(text: str) -> str:
    """
    Format text as a warning message (bold yellow).

    Args:
        text: Warning message text

    Returns:
        Warning-formatted text
    """
    return yellow(text, bold=True)


def info(text: str) -> str:
    """
    Format text as an info message (bold blue).

    Args:
        text: Info message text

    Returns:
        Info-formatted text
    """
    return blue(text, bold=True)


def disable_colors() -> None:
    """Disable color output globally."""
    global _COLOR_SUPPORT
    _COLOR_SUPPORT = False


def enable_colors() -> None:
    """Enable color output if terminal supports it."""
    global _COLOR_SUPPORT
    _COLOR_SUPPORT = _supports_color()


def colors_enabled() -> bool:
    """
    Check if colors are currently enabled.

    Returns:
        True if colors are enabled, False otherwise
    """
    return _COLOR_SUPPORT
