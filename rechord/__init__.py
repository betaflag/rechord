"""Rechord - AI-powered guitar tablature enhancement tool."""

__version__ = "0.1.0"
__author__ = "Your Name"

from .formatter import TabFormatter
from .gemini_client import GeminiClient

__all__ = ["TabFormatter", "GeminiClient"]
