"""
──────────────────────────────────────────────────────────────────────────
Description:
──────────────────────────────────────────────────────────────────────────
Decode a secret message drawn as a character grid in a published Google Doc.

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
    (0, 0) is the bottom-left corner. x increases to the right and y
    increases upward, the row with the highest y is printed first.
    Positions with no character are printed as spaces.

──────────────────────────────────────────────────────────────────────────
Error handling:
──────────────────────────────────────────────────────────────────────────
    Fatal problems (network failures, no usable table, no valid rows) are
    reported as ``Error: ...`` on stderr, and the function returns False.
    Recoverable problems (empty or multi-character cells, duplicate
    coordinates) are reported as ``Warning: ...`` on stderr and processing
    continues. Rows with missing cells, non-numeric coordinates or negative
    coordinates are skipped. The grid itself is the only thing written to
    stdout.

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


def warn(message):
    """
    Print a non-fatal warning to stderr , then it never mixes with the grid.

    Args:
        message: Text describing the problem.
    """
    print(f"Warning: {message}", file=sys.stderr)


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
        raise ValueError("No table was found in the document.")

    for table in tables:
        rows = table.find_all("tr")
        if not rows:
            continue
        header = [c.get_text(strip=True) for c in rows[0].find_all(["td", "th"])]
        columns = find_columns(header)
        if columns is not None:
            return rows, columns

    raise ValueError(
        "No table has x-coordinate, Character and y-coordinate columns in its header."
    )


def read_character(cell, x, y):
    """
    Return exactly one character from a character cell.

    The grid only lines up if every cell contributes exactly one character,
    the cell text is normalized:

    * A single character, including a space, is used as-is.
    * Spaces around a single character are ignored.
    * A cell holding only whitespace becomes a space.
    * An empty cell becomes a space, with a warning.
    * A cell with several characters uses the first one, with a warning.

    Args:
        cell: The ``<td>`` or ``<th>`` element for the character.
        x: The row's x-coordinate, used in warning messages.
        y: The row's y-coordinate, used in warning messages.

    Returns:
        A string of length 1.
    """
    raw = cell.get_text()
    if len(raw) == 1:
        return raw  # a single character, even a space, is used as-is

    text = raw.strip()
    if not text:
        if raw:
            return " "  # the cell only holds whitespace
        warn(f"Empty character cell at ({x}, {y}); using a space.")
        return " "
    if len(text) > 1:
        warn(f"Cell at ({x}, {y}) has {len(text)} characters {text!r}; using {text[0]!r}.")
    return text[0]


def parse_cells(html):
    """
    Read the coordinate table into a sparse grid.

    Only filled positions are stored, the memory use depends on the number
    of characters, not on the size of the grid. Rows with missing cells,
    non-numeric coordinates or negative coordinates are skipped.
    If two rows give different characters for the same position, the later row
    wins and a warning is printed.

    Args:
        html: The document's HTML.

    Returns:
        A dict mapping ``(x, y)`` to a single character.

    Raises:
        ValueError:
        If no coordinate table is found
         OR
        it has no valid rows.
    """
    soup = BeautifulSoup(html, "html.parser")
    rows, (x_col, y_col, char_col) = find_coordinate_table(soup)
    needed = max(x_col, y_col, char_col)

    cells = {}
    for tr in rows[1:]:
        row = tr.find_all(["td", "th"])
        if len(row) <= needed:
            continue  # skip incomplete rows
        try:
            x = int(row[x_col].get_text(strip=True))
            y = int(row[y_col].get_text(strip=True))
        except ValueError:
            continue  # skip rows whose coordinates aren't whole numbers
        if x < 0 or y < 0:
            continue  # coordinates can't be negative

        char = read_character(row[char_col], x, y)
        if (x, y) in cells and cells[(x, y)] != char:
            warn(
                f"Duplicate coordinate ({x}, {y}): replacing "
                f"{cells[(x, y)]!r} with {char!r}."
            )
        cells[(x, y)] = char

    if not cells:
        raise ValueError("The table has no valid character rows.")
    return cells


def render_grid(cells):
    """
    Turn the sparse grid into the lines to print.

    Every line is padded to the full grid width with spaces, the columns
    line up in a fixed-width font.

    Args:
        cells: A non-empty dict mapping ``(x, y)`` to a single character.

    Returns:
        A list of strings, one per row, from the top row (highest y) down
        to y = 0.
    """
    max_x = max(x for x, _ in cells)
    max_y = max(y for _, y in cells)
    # y increases upward, build from the highest row down to row 0.
    return [
        "".join(cells.get((x, y), " ") for x in range(max_x + 1))
        for y in range(max_y, -1, -1)
    ]


def print_secret_message(url):
    """Fetch a published Google Doc, decode its grid and print the message.

    This is the main entry point. It downloads the document, reads the
    coordinate table and prints the grid to stdout, one row per line.

    Args:
        url: Address of the published Google Doc (the ``/pub`` link).

    Returns:
        True if the grid was printed.
        False if the document couldn't be fetched or parsed; the reason is printed to stderr and nothing is
        printed to stdout.

    Example:
        For the example document, which draws the letter F::

            >>> print_secret_message(url)  # doctest: +SKIP
            █▀▀▀
            █▀▀
            █
            True
    """
    try:
        html = fetch_document(url)
        cells = parse_cells(html)
        lines = render_grid(cells)
    except (RuntimeError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return False

    for line in lines:
        print(line)
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python secret_messasge.py <google-doc-url>", file=sys.stderr)
        sys.exit(1)
    sys.exit(0 if print_secret_message(sys.argv[1]) else 1)
