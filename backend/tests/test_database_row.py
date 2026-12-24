"""Checks for database row conversion."""

from certwatch.db.session import DatabaseRow

NOTES_COLUMN = "notes"
NAME_COLUMN = "name"
ID_COLUMN = "id"


def test_database_row_reads_text() -> None:
    row = DatabaseRow({NAME_COLUMN: "api.company.com TLS"})

    assert row.text(NAME_COLUMN) == "api.company.com TLS"


def test_database_row_reads_integer() -> None:
    row = DatabaseRow({ID_COLUMN: 3})

    assert row.integer(ID_COLUMN) == 3


def test_database_row_treats_missing_notes_as_empty_text() -> None:
    row = DatabaseRow({NOTES_COLUMN: None})

    assert row.optional_text(NOTES_COLUMN) == ""
