"""
Unit tests for Course model validators.

Tests model-level validation logic for courses including field constraints.
"""

import pytest
from datetime import datetime
from uuid import uuid4

from app.models.course import Course


class TestCourseModelValidators:
    """Test Course model field validators."""

    def test_course_creation_with_valid_data(self):
        """Test creating a course with valid data succeeds."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="Computer Science 101",
            color_hex="#3B82F6",
        )

        assert course.name == "Computer Science 101"
        assert course.color_hex == "#3B82F6"

    def test_course_name_validation_empty_string(self):
        """Test that empty name after stripping raises ValueError."""
        user_id = uuid4()

        with pytest.raises(ValueError, match="Course name cannot be empty"):
            Course(
                user_id=user_id,
                name="   ",  # Only whitespace
                color_hex="#3B82F6",
            )

    def test_course_name_validation_strips_whitespace(self):
        """Test that name is stripped of leading/trailing whitespace."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="  CS 101  ",
            color_hex="#3B82F6",
        )

        assert course.name == "CS 101"

    def test_course_name_max_length_validation(self):
        """Test that name exceeding 100 characters raises ValueError."""
        user_id = uuid4()
        long_name = "A" * 101

        with pytest.raises(ValueError, match="Course name cannot exceed 100 characters"):
            Course(
                user_id=user_id,
                name=long_name,
                color_hex="#3B82F6",
            )

    def test_course_color_hex_validation_valid_formats(self):
        """Test that valid hex colors are accepted."""
        user_id = uuid4()

        valid_colors = [
            "#000000",  # Black
            "#FFFFFF",  # White
            "#3B82F6",  # Blue
            "#10B981",  # Green
            "#EF4444",  # Red
            "#F59E0B",  # Amber
            "#8B5CF6",  # Violet
        ]

        for color in valid_colors:
            course = Course(
                user_id=user_id,
                name="Test Course",
                color_hex=color,
            )
            assert course.color_hex == color.upper()

    def test_course_color_hex_validation_lowercase_converted_to_uppercase(self):
        """Test that lowercase hex colors are converted to uppercase."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="Test Course",
            color_hex="#3b82f6",
        )

        assert course.color_hex == "#3B82F6"

    def test_course_color_hex_validation_invalid_formats(self):
        """Test that invalid hex color formats raise ValueError."""
        user_id = uuid4()

        invalid_colors = [
            "#FFF",  # Too short
            "#FFFFFFF",  # Too long
            "3B82F6",  # Missing #
            "#GGGGGG",  # Invalid hex characters
            "#3B82F",  # Too short
            "",  # Empty
            "blue",  # Color name (not hex)
        ]

        for color in invalid_colors:
            with pytest.raises(ValueError, match="Color must be in #RRGGBB format"):
                Course(
                    user_id=user_id,
                    name="Test Course",
                    color_hex=color,
                )

    def test_course_color_hex_validation_strips_whitespace(self):
        """Test that color hex is stripped of whitespace before validation."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="Test Course",
            color_hex="  #3B82F6  ",
        )

        assert course.color_hex == "#3B82F6"

    def test_course_default_color_hex(self):
        """Test that default color is set if not provided."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="Test Course",
        )

        assert course.color_hex == "#3B82F6"  # Default blue

    def test_course_timestamps_are_set(self):
        """Test that created_at and updated_at are set automatically."""
        user_id = uuid4()

        course = Course(
            user_id=user_id,
            name="Test Course",
            color_hex="#3B82F6",
        )

        assert course.created_at is not None
        assert course.updated_at is not None
        assert isinstance(course.created_at, datetime)
        assert isinstance(course.updated_at, datetime)
