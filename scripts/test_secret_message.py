"""
Tests for secret_message.py.

The tests never touch the network: each one replaces ``requests.get`` with a
fake response, then checks what ``print_secret_message`` prints and returns.

Run with::
    pytest test_secret_message.py

Requires:
    pytest, requests, beautifulsoup4

Note(s):
    Tested with Python 3.10.0.
"""
from unittest import mock

import requests

from secret_message import print_secret_message

REQUESTS_GET = "secret_message.requests.get"
FAKE_GOOGLE_DOC_URL = "https://docs.google.com/document/d/e/fake/pub"
EXAMPLE_URL = "https://example.com/doc"

# The rows from the example Google Doc, which draw the letter F.
EXAMPLE_ROWS = [
    (0, "█", 0),
    (0, "█", 1),
    (0, "█", 2),
    (1, "▀", 1),
    (1, "▀", 2),
    (2, "▀", 1),
    (2, "▀", 2),
    (3, "▀", 2),
]
EXPECTED_F = "█▀▀▀\n█▀▀ \n█   \n"


def make_doc(rows, header=("x-coordinate", "Character", "y-coordinate")):
    """
    Build HTML shaped like a published Google Doc containing the coordinate table.
    """
    head = "".join(f"<td><p><span>{h}</span></p></td>" for h in header)
    body = "".join(
        "<tr>" + "".join(f"<td><p><span>{v}</span></p></td>" for v in row) + "</tr>"
        for row in rows
    )
    return (
        "<html><body><p>This is an example document.</p>"
        f"<table><tr>{head}</tr>{body}</table></body></html>"
    )


def run(html, capsys, expect_ok=True):
    """
    Call the function with requests.get patched to return the given HTML.
    """
    response = mock.Mock(text=html)
    response.raise_for_status = mock.Mock()
    with mock.patch(REQUESTS_GET, return_value=response) as fake_get:
        ok = print_secret_message(FAKE_GOOGLE_DOC_URL)
    fake_get.assert_called_once()
    assert ok is expect_ok
    return capsys.readouterr()


def test_example_doc_prints_upright_f(capsys):
    """The example doc prints an upright F, with the highest y row first.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    assert run(make_doc(EXAMPLE_ROWS), capsys).out == EXPECTED_F


def test_row_order_in_table_does_not_matter(capsys):
    """Shuffled table rows still produce the same F.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    assert run(make_doc(list(reversed(EXAMPLE_ROWS))), capsys).out == EXPECTED_F


def test_columns_found_by_header_not_position(capsys):
    """Columns are found by header name, so reordered columns still produce the F.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    header = ("y-coordinate", "x-coordinate", "Character")
    rows = [(y, x, c) for x, c, y in EXAMPLE_ROWS]
    assert run(make_doc(rows, header=header), capsys).out == EXPECTED_F


def test_unrelated_column_starting_with_x_is_not_used(capsys):
    """A column like 'xref' isn't mistaken for the x-coordinate column.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    header = ("xref", "x-coordinate", "Character", "y-coordinate")
    rows = [("note", x, c, y) for x, c, y in EXAMPLE_ROWS]
    assert run(make_doc(rows, header=header), capsys).out == EXPECTED_F


def test_bad_rows_are_skipped(capsys):
    """Rows with non-numeric or negative coordinates, or missing cells, are ignored.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    rows = EXAMPLE_ROWS + [("abc", "?", 1), (-1, "?", 0), (0, "?")]
    assert run(make_doc(rows), capsys).out == EXPECTED_F


def test_network_error_reports_error(capsys):
    """A connection failure makes the function return False and print 'Could not fetch'.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    with mock.patch(REQUESTS_GET, side_effect=requests.exceptions.ConnectionError("offline")):
        ok = print_secret_message(EXAMPLE_URL)
    assert ok is False
    assert "Could not fetch" in capsys.readouterr().err


def test_timeout_reports_error(capsys):
    """A request timeout makes the function return False and print 'timed out'.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    with mock.patch(REQUESTS_GET, side_effect=requests.exceptions.Timeout()):
        ok = print_secret_message(EXAMPLE_URL)
    assert ok is False
    assert "timed out" in capsys.readouterr().err


def test_http_error_reports_error(capsys):
    """An HTTP error status such as 404 makes the function return False and report it.

    :param capsys: pytest fixture that captures stdout and stderr.
    """
    response = mock.Mock()
    response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
    with mock.patch(REQUESTS_GET, return_value=response):
        ok = print_secret_message(EXAMPLE_URL)
    assert ok is False
    assert "404" in capsys.readouterr().err
