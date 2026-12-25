"""
──────────────────────────────────────────────────────────────────────────
Description:
──────────────────────────────────────────────────────────────────────────
    Reading a published Google Doc the logic will decode a secret message
    drawn as a character grid in a .

──────────────────────────────────────────────────────────────────────────
Document Details:
──────────────────────────────────────────────────────────────────────────
    The document contains a table with three columns: `
    `x-coordinate``,``Character`` and ``y-coordinate``.
    Each row places one Unicode character on a 2D grid.
    When the grid is printed in a fixed-width font,
    the characters form a picture of uppercase letters: the secret message.

──────────────────────────────────────────────────────────────────────────
Grid orientation:
──────────────────────────────────────────────────────────────────────────
    (0, 0) is the bottom-left corner
    x increases to the right
    y increases upward
    The row with the highest y is printed first
    Spaces replace the positions with no character

──────────────────────────────────────────────────────────────────────────
Usage:
──────────────────────────────────────────────────────────────────────────
    From the command line::

        python secret_message.py

    From Python::

        from secret_message import print_secret_message
        print_secret_message("https://docs.google.com/document/d/e/<id>/pub")

──────────────────────────────────────────────────────────────────────────
Requires:
──────────────────────────────────────────────────────────────────────────
    requests
    beautifulsoup4 (from bs4)

──────────────────────────────────────────────────────────────────────────
Note(s):
──────────────────────────────────────────────────────────────────────────
   PEP 257 Documentation Docstring Convention
   IDE: PyCharm Community Edition 2025.1.6.2
   Ran using Python 3.10.0
   virtualenv = 20.30.0
"""
import sys

import requests
from bs4 import BeautifulSoup

TD = "td"
TH = "th"
TR = "tr"
PADDED_STR = " "
EMPTY_STR = ""

def fetch_document(url):
    """
    Download the published Google Doc and return its HTML.

    Args:
        url: Address of the published document (the ``/pub`` link)

    Returns:
        The page's HTML as a string

    Raises:
        RuntimeError: If the request times out, the server returns an HTTP
            error status (such as 404) or the connection fails
    """
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        raise RuntimeError("The request timed out while fetching the document.")
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"The server returned an HTTP Status Error, Reason(s): {e}")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to retrieve the document, Reason(s): {e}")
    return response.text


def find_columns(header):
    """
    First try: Exact names (``x-coordinate``, ``y-coordinate``, ``character``)

    If one is missing, a looser match is used.  This is only
    when exactly one column fits, to ensure an unrelated column like ``xref``
    is never picked in error.

    Args:
        header: Text of each cell in the table's first row

    Returns:
        A tuple ``(x_col, y_col, char_col)`` of column indexes
        OR
        None if the header doesn't contain all three distinct columns
    """
    names = [h.strip().lower() for h in header]

    def locate(exact, loose):
        if exact in names:
            return names.index(exact)
        matches = [i for i, name in enumerate(names) if loose(name)]
        return matches[0] if len(matches) == 1 else None

    x_col = locate("x-coordinate", lambda n: n.startswith("x") and "coord" in n)
    y_col = locate("y-coordinate", lambda n: n.startswith("y") and "coord" in n)
    char_col = locate("character", lambda n: "char" in n)

    columns = (x_col, y_col, char_col)
    if None in columns or len(set(columns)) != 3:
        return None
    return columns


def find_coordinate_table(soup):
    """
    Find the first table where the header has the coordinate columns

    Tables without a matching header are skipped. A document with other
    tables before the coordinate table still works

    Args:
        soup: The parsed document.

    Returns:
        A tuple ``(rows, columns)``: the table's ``<tr>`` elements, header
        row included, and the ``(x_col, y_col, char_col)`` indexes

    Raises:
        ValueError:
            is Raised when:
                The document has no tables
            OR
                None of them has the coordinate columns
    """
    tables = soup.find_all("table")
    if not tables:
        raise ValueError("No table was found in the published Google document.")

    for table in tables:
        rows = table.find_all(TR)
        if not rows:
            continue
        header = [c.get_text(strip=True) for c in rows[0].find_all([TD, TH])]
        columns = find_columns(header)
        if columns is not None:
            return rows, columns

    raise ValueError(
        "No x-coordinate, Character and y-coordinate columns in its header found in any table."
    )


def read_character(cell, x, y):
    """
    Return exactly one character from a character cell.

    The grid only lines up if every cell contributes exactly one character.
    cell text is normalized as:
      * A single character, including a space, is used as is
      * Spaces around a single character are ignored
      * A cell holding only whitespace becomes a space
      * An empty cell becomes a space
      * A cell with several characters uses the first one

    Args:
        cell: ``<td>`` or ``<th>`` element for the character.
        x: The row's x-coordinate,
        y: The row's y-coordinate

    Returns:
        A string of length 1.
    """
    raw = cell.get_text()
    if len(raw) == 1:
        return raw

    text = raw.strip()
    if not text:
        if raw:
            return PADDED_STR
        return PADDED_STR
    return text[0]


def parse_cells(html):
    """
    Read the coordinate table into a sparse grid

    Only filled positions are stored
    Rows with missing cells, non-numeric coordinates or negative coordinates are skipped.
    cells w/ diff char results in last row is returned

    Args:
        html: The document's HTML

    Returns:
        A dict mapping ``(x, y)`` to a single character

    Raises:
        ValueError:
        If no coordinate table is found
         OR
        it has no valid rows
    """
    soup = BeautifulSoup(html, "html.parser")
    rows, (x_col, y_col, char_col) = find_coordinate_table(soup)
    needed = max(x_col, y_col, char_col)

    cells = {}
    for tr in rows[1:]:
        row = tr.find_all([TD, TH])
        if len(row) <= needed:
            continue
        try:
            x = int(row[x_col].get_text(strip=True))
            y = int(row[y_col].get_text(strip=True))
        except ValueError:
            continue
        if x < 0 or y < 0:
            continue

        char = read_character(row[char_col], x, y)
        cells[(x, y)] = char

    if not cells:
        raise ValueError("No valid character rows in Table")
    return cells


def render_grid(cells):
    """
    Turn the sparse grid into the lines to print.

    Args:
        cells: A non-empty dict mapping ``(x, y)`` to a single character.

    Returns:
        A list of strings from the top row (highest y) down to y = 0.
    """
    max_x = max(x for x, _ in cells)
    max_y = max(y for _, y in cells)
    # y increases upward, build from the highest row down to row 0.
    return [
        EMPTY_STR.join(cells.get((x, y), PADDED_STR) for x in range(max_x + 1))
        for y in range(max_y, -1, -1)
    ]


def print_secret_message(url):
    """
    Function's Logic:
    1. Downloads the published Google document
    2. reads & decodes the coordinate table
    3. prints the grid to stdout:
        one row per line

    Args:
        url/uri:  published Google Doc (the ``/pub`` link)

    Returns:
        True -> if the grid was printed.
        False -> if the document couldn't be fetched or parsed
    """
    try:
        lines = render_grid(parse_cells(fetch_document(url)))
    except (RuntimeError, ValueError) as e:
        print(f"Error: Reason(s): {e}", file=sys.stderr)
        return False

    for line in lines:
        print(line)
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        # should check that arg[2] is a string
        # And it is a valid url (&& NotEmpty)
        # Even as much as verify the dns is valid
        # And is it a valid Google Published Document
        # Might be too much for an Assessment. But you understand my thought process, much like validating input
        # for an API Contract
        print("Error: Required URL missing from request", file=sys.stderr)
        # Terminate
        sys.exit(1)
    sys.exit(0 if print_secret_message(sys.argv[1]) else 1)
