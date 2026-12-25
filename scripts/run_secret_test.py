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
import time

from secret_message import print_secret_message

URL = "https://docs.google.com/document/d/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4DBCT/pub"
BAD_URL = "https://docs.google.com/document/Z-snGwZM4/pub"
EMPTY_URL = ""


def run_secret_message(url):
    if print_secret_message(url):
        print("\nSuccess")

def run_secret_message_missing_param():
    try:
        print("\nTEST: Missing Required Param --> print_secret_message()")
        print_secret_message()
    except TypeError as e:
        print(f"{e}")


def good_url():
    try:
        print(f"\nTEST: Good URL: {URL}")
        run_secret_message(URL)
    except  (RuntimeError, ValueError) as e:
        return True

def bad_url():
    try:
        print(f"\nTEST: Bad URL: {BAD_URL}")
        run_secret_message(BAD_URL)
    except (RuntimeError, ValueError) as e:
        print(f"{e}")
        return True

def empty_url():
    try:
        print("\nTEST: EMPTY URL:")
        run_secret_message(EMPTY_URL)
    except (RuntimeError, ValueError) as e:
        print(f"{e}")
        return True

def main():
    print("\nDataAnnnotation Coding Exercise:")
    print("─────────────────────────────────")
    good_url()
    time.sleep(1)
    bad_url()
    time.sleep(1)
    empty_url()
    time.sleep(1)
    run_secret_message_missing_param()
    sys.exit(0)

if __name__ == "__main__":
    main()
