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

from secret_message import print_secret_message

URL = "https://docs.google.com/document/d/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4DBCT/pub"


def main():
    print("\nDataAnnnotation Coding Exercise:")
    print("────────────────────────────────\n")

    if not print_secret_message(URL):
        print("Something went wrong")
        sys.exit(1)
    else:
        print("\nSuccess")


if __name__ == "__main__":
    main()
