# Secret Message Decoder

Decodes a secret message drawn as a grid of Unicode characters for a published Google Doc.

The document contains this table:

| x-coordinate | Character | y-coordinate |
|---|---|---|
| 0 | █ | 0 |
| 0 | █ | 1 |
| 0 | █ | 2 |
| 1 | ▀ | 1 |
| 1 | ▀ | 2 |
| 2 | ▀ | 1 |
| 2 | ▀ | 2 |
| 3 | ▀ | 2 |

Each row places one character on a grid. 
Printed in a fixed-width font, the grid shows uppercase letters. 
The table above draws an F:

```
█▀▀▀
█▀▀
█
```

## Grid orientation

(0, 0) is the **bottom-left** corner. 
x increases to the right and y increases **upward**, the row with the highest y is printed first. Positions with no character are printed as spaces.

## Files

| Python Script            | What it does                                              |
|--------------------------|-----------------------------------------------------------|
| `test_secret_message.py` | Unit Tests using pytest. Mock'd network connections.      |
| `run_secret.py`          | Command-line runner. hard coded url (could be inputed)    |
| `secret_message.py`      | The decoder main function is: `print_secret_message(url)` |
|--------------------------|-----------------------------------------------------------|

## Setup

Requires Python 3.8 or later.

### Setting up environment:

#### Installing Python 3.10.16

**Debian**: 
1. sudo apt update
2. sudo apt install -y build-essential zlib1g-dev libncurses5-dev libgdbm-dev \
3. libnss3-dev libssl-dev libreadline-dev libffi-dev libsqlite3-dev wget libbz2-dev
4. 
5. wget https://python.org
6. tar -xvf Python-3.10.16.tgz
7. cd Python-3.10.16
8. 
9. ./configure --enable-optimizations
10. make -j $(nproc)
11. 
12. sudo make altinstall
13. In a terminal window: type "python3.10 --version"

**WINDOWS**
1. goto: https://www.python.org/downloads/release/python-3100/
2. Download the 64 bit windows installer
3. Launch the exe file
4. You may have manually add "Python" to PATH (in environment)
5. You may have to add "python.exe" to the PATH
6. Open "CMD", type in: python --version 
7. Verify it matches the version you downloaded (i.e. 3.10.11)

### Install Required Python Packages:
Run the following command:
```
pip install requests beautifulsoup4 pytest
```

## Usage

```
python run_secret.py
```

or run the module directly:

```
python secret_message.py "https://docs.google.com/document/d/e/<id>/pub"
```

From Python:

```python
from secret_message import print_secret_message

ok = print_secret_message("https://docs.google.com/document/d/e/<id>/pub")
```

Use the **published** link (File > Share > Publish to web), which ends in `/pub`, not the `/edit` link.

## Output and error handling

- **stdout:** only the grid, one row per line, each padded with spaces to the full width.
- **stderr, `Error: ...`:** fatal problems. The function returns `False` and prints no grid. Examples: a timeout, a 404, a connection failure, no table with the coordinate columns, no valid rows.
- **stderr, `Warning: ...`:** recoverable problems. The grid is still printed. Examples: an empty character cell (printed as a space), a cell with several characters (the first is used), two different characters at the same position (the later one wins).
- **Skipped silently:** rows with missing cells, non-numeric coordinates or negative coordinates.

The exit code from `run_secret.py` and `secret_message.py` is 0 on success and 1 on failure.

## How it works

1. **Fetch:** downloads the document's HTML with `requests`.
2. **Find the table:** parses the HTML with BeautifulSoup and picks the first table whose header has `x-coordinate`, `Character` and `y-coordinate` columns, matched by name, the column order doesn't matter.
3. **Parse:** stores each character in a dictionary keyed by `(x, y)`. Only filled positions are stored, a large, sparse grid uses small amounts memory.
4. **Render:** finds the largest x and y, then builds each row from the top (highest y) down to y = 0, filling gaps with spaces.
5. **Print:** writes the rows to stdout.

## Running the tests

```
pytest test_secret_message.py
```