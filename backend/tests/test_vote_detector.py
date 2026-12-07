"""Unit tests for the ClassPulse vote detection engine."""
import pytest

from app.services.vote_detector import AIVoteDetector, RegexVoteDetector


@pytest.fixture
def detector() -> RegexVoteDetector:
    return RegexVoteDetector()


OPTIONS_ALPHA = ["A", "B", "C", "D"]
OPTIONS_NUM = ["1", "2", "3", "4"]


@pytest.mark.parametrize(
    "message,expected",
    [
        ("A", "A"),
        ("b", "B"),
        ("  C  ", "C"),
        ("A.", "A"),
        ("(B)", "B"),
        ("C)", "C"),
        ("aaa", "A"),
        ("BBBB", "B"),
        ("Option A", "A"),
        ("opt: c", "C"),
        ("Ans - D", "D"),
        ("Answer is B", "B"),
        ("I choose A", "A"),
        ("I pick d", "D"),
        ("My answer is C", "C"),
        ("I think B is correct", "B"),
        ("I think D is the answer", "D"),
    ],
)
def test_regex_vote_detector_valid_alpha_votes(detector, message, expected):
    assert detector.detect_vote(message, OPTIONS_ALPHA) == expected


@pytest.mark.parametrize(
    "message,expected",
    [
        ("1", "1"),
        ("2)", "2"),
        ("Option 3", "3"),
        ("I vote 4", "4"),
        ("Answer is 2", "2"),
    ],
)
def test_regex_vote_detector_valid_numeric_votes(detector, message, expected):
    assert detector.detect_vote(message, OPTIONS_NUM) == expected


@pytest.mark.parametrize(
    "message",
    [
        "",
        "   ",
        "Hello teacher!",
        "Can you explain that again?",
        "Option Z",
        "E",
        "5",
    ],
)
def test_regex_vote_detector_ignores_non_votes(detector, message):
    assert detector.detect_vote(message, OPTIONS_ALPHA) is None


def test_empty_options_returns_none(detector):
    assert detector.detect_vote("A", []) is None


def test_ai_vote_detector_falls_back_to_regex():
    ai_detector = AIVoteDetector()
    assert ai_detector.detect_vote("I choose B", OPTIONS_ALPHA) == "B"
    assert ai_detector.detect_vote("Good morning everyone", OPTIONS_ALPHA) is None
