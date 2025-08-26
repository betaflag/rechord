"""Tests for the tab formatter module."""

import pytest

from rechord.formatter import TabFormatter
from rechord.models import GuitarTab, TabMetadata


class TestTabFormatter:
    """Test cases for TabFormatter class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.formatter = TabFormatter()

        self.sample_tab = """---
title: "Test Song"
artist: "Test Artist"
capo: 2
---

    C              G
This is the verse content
    Am             F
With chords above the lyrics"""

        self.raw_tab = """Test Song by Test Artist

    C              G
This is the verse content
    Am             F
With chords above the lyrics"""

    def test_parse_tab_with_front_matter(self):
        """Test parsing a tab with YAML front matter."""
        result = self.formatter.parse_tab(self.sample_tab)

        assert result["metadata"]["title"] == "Test Song"
        assert result["metadata"]["artist"] == "Test Artist"
        assert result["metadata"]["capo"] == 2
        assert len(result["body"]) > 0

    def test_parse_tab_without_front_matter(self):
        """Test parsing a tab without front matter."""
        result = self.formatter.parse_tab(self.raw_tab)

        assert result["metadata"] == {}
        assert len(result["body"]) > 0
        assert "Test Song" in result["body"]

    def test_validate_format_valid(self):
        """Test validation of a properly formatted tab."""
        assert self.formatter.validate_format(self.sample_tab) is True

    def test_validate_format_missing_required(self):
        """Test validation fails when required fields are missing."""
        invalid_tab = """---
artist: "Test Artist"
---

Song content here"""

        assert self.formatter.validate_format(invalid_tab) is False

    def test_format_tab(self):
        """Test formatting parsed data back to markdown."""
        parsed_data = {
            "metadata": {"title": "Test Song", "artist": "Test Artist"},
            "body": "    C              G\nVerse content here",
        }

        result = self.formatter.format_tab(parsed_data)

        assert "title: Test Song" in result
        assert "artist: Test Artist" in result
        assert "C              G" in result
        assert "Verse content here" in result
        assert "# Test Song - Test Artist" not in result  # No title header in body


class TestModels:
    """Test cases for data models."""

    def test_tab_metadata_to_dict(self):
        """Test converting TabMetadata to dictionary."""
        metadata = TabMetadata(
            title="Test Song", artist="Test Artist", album="Test Album", year=2024
        )

        data = metadata.to_dict()

        assert data["title"] == "Test Song"
        assert data["artist"] == "Test Artist"
        assert data["album"] == "Test Album"
        assert data["year"] == 2024

    def test_tab_metadata_from_dict(self):
        """Test creating TabMetadata from dictionary."""
        data = {
            "title": "Test Song",
            "artist": "Test Artist",
            "capo": 3,
            "tags": ["rock", "acoustic"],
        }

        metadata = TabMetadata.from_dict(data)

        assert metadata.title == "Test Song"
        assert metadata.artist == "Test Artist"
        assert metadata.capo == 3
        assert "rock" in metadata.tags

    def test_guitar_tab_to_markdown(self):
        """Test converting GuitarTab to markdown."""
        tab = GuitarTab(
            metadata=TabMetadata(title="Test Song", artist="Test Artist"),
            body="    C              G\nVerse content here",
        )

        markdown = tab.to_markdown()

        assert "---" in markdown
        assert "Test Song" in markdown  # Title may be quoted in YAML
        assert "Test Artist" in markdown
        assert "# Test Song - Test Artist" not in markdown  # No title header in body
        assert "C              G" in markdown
        assert "Verse content here" in markdown


if __name__ == "__main__":
    pytest.main([__file__])
