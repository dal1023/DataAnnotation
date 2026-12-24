"""
──────────────────────────────────────────────────────────────────────────
Description:
──────────────────────────────────────────────────────────────────────────
Run print_secret_message from secret_message.py for a published Google Doc URL.

──────────────────────────────────────────────────────────────────────────
Usage:
──────────────────────────────────────────────────────────────────────────
    python run_secret.py

──────────────────────────────────────────────────────────────────────────
Example:
──────────────────────────────────────────────────────────────────────────
    run_secret.py
    url: https://docs.google.com/document/d/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4DBCT/pub

──────────────────────────────────────────────────────────────────────────
Note(s):
──────────────────────────────────────────────────────────────────────────
   PEP 257 Documentation Docstring Convention
   IDE: PyCharm Community Edition 2025.1.6.2
   Ran using Python 3.10.0
   virtualenv = 20.30.0
"""
import sys
from os import WCONTINUED

from secret_message import print_secret_message

URL = "https://docs.google.com/document/d/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4DBCT/pub"
BAD_URL = "https://docs.google.com/document/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4/pub"
EMPTY_URL = ""


def run_secret_message(url):
    if not print_secret_message(url):
        print("Something went wrong")
    else:
        print("\nSuccess")


def good_url():
    print("\nGood URL:")
    run_secret_message(URL)


def bad_url():
    try:
        print("\nBad URL:")
        run_secret_message(BAD_URL)
    except (RuntimeError, ValueError) as e:
        print(f"{e}")
        return True

def empty_url():
    try:
        print("\nEMPTY URL:")
        run_secret_message(EMPTY_URL)
    except (RuntimeError, ValueError) as e:
        print(f"{e}")
        return True

def main():
    print("\nDataAnnnotation Coding Exercise:")
    print("─────────────────────────────────")
    good_url()
    empty_url()
    bad_url()
    sys.exit(0)

if __name__ == "__main__":
    main()
