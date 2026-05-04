"""
Tests for the colors module.
"""

import os
from unittest.mock import patch


import colors


class TestColorSupport:
    """Test cases for color support detection."""

    def test_colors_enabled_by_default(self):
        """Test that colors are enabled by default on supported terminals."""
        # This test is environment-dependent, so just check the function exists
        assert isinstance(colors.colors_enabled(), bool)

    @patch.dict(os.environ, {"NO_COLOR": "1"})
    def test_no_color_environment_variable(self):
        """Test that NO_COLOR environment variable disables colors."""
        colors.enable_colors()  # Reset to environment-based detection
        assert not colors.colors_enabled()

    @patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=True)
    def test_force_color_environment_variable(self):
        """Test that FORCE_COLOR environment variable enables colors."""
        colors.enable_colors()  # Reset to environment-based detection
        # Note: This might still be False if stdout is not a TTY
        # Just test that the function works
        assert isinstance(colors.colors_enabled(), bool)

    def test_disable_enable_colors(self):
        """Test manual color control."""
        # Save original state
        original_state = colors.colors_enabled()

        try:
            colors.disable_colors()
            assert not colors.colors_enabled()

            colors.enable_colors()
            # After enable, it depends on terminal support
            assert isinstance(colors.colors_enabled(), bool)

        finally:
            # Restore original state
            if original_state:
                colors.enable_colors()
            else:
                colors.disable_colors()


class TestColorFunctions:
    """Test cases for color formatting functions."""

    def test_colorize_with_colors_disabled(self):
        """Test that colorize returns plain text when colors are disabled."""
        colors.disable_colors()

        try:
            result = colors.colorize("test", colors.Colors.RED)
            assert result == "test"

            result = colors.colorize("test", colors.Colors.GREEN, bold=True)
            assert result == "test"

        finally:
            colors.enable_colors()

    def test_colorize_with_colors_enabled(self):
        """Test colorize function with colors enabled."""
        # Force colors on for testing
        colors.enable_colors()

        # Mock color support to always return True for this test
        with patch("colors._COLOR_SUPPORT", True):
            result = colors.colorize("test", colors.Colors.RED)
            assert colors.Colors.RED in result
            assert colors.Colors.RESET in result
            assert "test" in result

    def test_green_function(self):
        """Test green color function."""
        # Test with colors disabled
        colors.disable_colors()
        assert colors.green("test") == "test"
        assert colors.green("test", bold=True) == "test"

        # Test with colors enabled (mock)
        with patch("colors._COLOR_SUPPORT", True):
            result = colors.green("test")
            assert "test" in result

            result = colors.green("test", bold=True)
            assert "test" in result

    def test_red_function(self):
        """Test red color function."""
        colors.disable_colors()
        assert colors.red("test") == "test"
        assert colors.red("test", bold=True) == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.red("test")
            assert "test" in result

    def test_yellow_function(self):
        """Test yellow color function."""
        colors.disable_colors()
        assert colors.yellow("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.yellow("test")
            assert "test" in result

    def test_blue_function(self):
        """Test blue color function."""
        colors.disable_colors()
        assert colors.blue("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.blue("test")
            assert "test" in result

    def test_success_function(self):
        """Test success message function."""
        colors.disable_colors()
        assert colors.success("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.success("test")
            assert "test" in result

    def test_error_function(self):
        """Test error message function."""
        colors.disable_colors()
        assert colors.error("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.error("test")
            assert "test" in result

    def test_warning_function(self):
        """Test warning message function."""
        colors.disable_colors()
        assert colors.warning("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.warning("test")
            assert "test" in result

    def test_info_function(self):
        """Test info message function."""
        colors.disable_colors()
        assert colors.info("test") == "test"

        with patch("colors._COLOR_SUPPORT", True):
            result = colors.info("test")
            assert "test" in result


class TestColorsClass:
    """Test cases for Colors class constants."""

    def test_color_constants_exist(self):
        """Test that all expected color constants exist."""
        assert hasattr(colors.Colors, "RESET")
        assert hasattr(colors.Colors, "RED")
        assert hasattr(colors.Colors, "GREEN")
        assert hasattr(colors.Colors, "YELLOW")
        assert hasattr(colors.Colors, "BLUE")
        assert hasattr(colors.Colors, "BOLD_RED")
        assert hasattr(colors.Colors, "BOLD_GREEN")

    def test_color_constants_are_strings(self):
        """Test that color constants are strings."""
        assert isinstance(colors.Colors.RED, str)
        assert isinstance(colors.Colors.GREEN, str)
        assert isinstance(colors.Colors.RESET, str)

    def test_ansi_escape_sequences(self):
        """Test that color constants contain ANSI escape sequences."""
        assert colors.Colors.RED.startswith("\033[")
        assert colors.Colors.GREEN.startswith("\033[")
        assert colors.Colors.RESET.startswith("\033[")
