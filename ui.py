"""UI and user interaction utilities for ExDcrypt."""

import base64
import msvcrt
from constants import _METHOD_NAMES


class _ReturnToMenu(Exception):
    """Exception raised to return to the main menu."""
    pass


def get_string_input() -> str:
    """Prompt user for non-empty string input."""
    while True:
        text = input("\nEnter your string: ").strip()
        if text:
            return text
        print("\n\033[91mEmpty input not allowed!\033[0m")
        print("Press any key to try again...")
        msvcrt.getch()


def _print_method_menu() -> None:
    """Print the list of available encryption/decryption methods."""
    for key, name in _METHOD_NAMES.items():
        print(f"{key}. {name}")
    print("9. Return")


def _get_caesar_key() -> int:
    """Prompt user for Caesar cipher shift key."""
    while True:
        val = input("Enter shift key (number): ").strip()
        try:
            return int(val)
        except ValueError:
            print("Invalid key! Must be a whole number.")


def _to_str(v: str | bytes) -> str:
    """Convert bytes to string, using Base64 when they are not valid UTF-8."""
    if isinstance(v, str):
        return v
    try:
        return v.decode("utf-8")
    except UnicodeDecodeError:
        print("[i] Binary data was Base64-encoded first so nothing is lost (undo with Base64).")
        return base64.b64encode(v).decode("ascii")


def return_to_menu() -> None:
    """Prompt user to return to main menu or exit."""
    print("\nPress 'M' to return to main menu or any other key to exit...")
    raw = msvcrt.getch()
    try:
        key = raw.decode("utf-8").upper()
    except UnicodeDecodeError:
        key = ""
    if key == "M":
        raise _ReturnToMenu()
    else:
        exit()
