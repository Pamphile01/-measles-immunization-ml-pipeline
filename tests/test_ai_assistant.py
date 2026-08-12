"""
tests/test_ai_assistant.py
Phase 22 - Automated Testing

Tests for the SQL safety validator in ai_assistant.py.
This is the most important function to test automatically,
since it's the security boundary protecting the database.
"""

import sys
import os

# Make sure Python can find the src/ folder when running tests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ai_assistant import is_safe_select


def test_valid_select_is_allowed():
    assert is_safe_select("SELECT * FROM clean_measles_data") == True


def test_delete_is_rejected():
    assert is_safe_select("DELETE FROM clean_measles_data") == False


def test_drop_is_rejected():
    assert is_safe_select("DROP TABLE clean_measles_data") == False


def test_chained_statement_is_rejected():
    sql = "SELECT * FROM clean_measles_data; DROP TABLE clean_measles_data"
    assert is_safe_select(sql) == False


def test_update_is_rejected():
    assert is_safe_select("UPDATE clean_measles_data SET coverage_percent = 100") == False


def test_case_insensitivity():
    # Lowercase "select" should still be allowed - the check shouldn't
    # be fooled by case
    assert is_safe_select("select * from clean_measles_data") == True

    # Mixed-case dangerous keywords should still be caught
    assert is_safe_select("SeLeCt * FROM x; DrOp TABLE x") == False