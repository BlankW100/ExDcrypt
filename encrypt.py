"""Encryption features for ExDcrypt."""

import random

from constants import _MAX_TIMES, _METHOD_NAMES
from crypto import _apply_encryption
from ui import get_string_input, _print_method_menu, _get_caesar_key, _printable, _note_escaped, return_to_menu


def _valid_count(count: int) -> bool:
    """Check a repeat count, printing the reason when it is out of range."""
    if 1 <= count <= _MAX_TIMES:
        return True
    print(f"\n\033[91mNumber must be between 1 and {_MAX_TIMES}!\033[0m")
    return False


def _encrypt_single() -> None:
    """Encrypt text using a single method."""
    print("\nSelect encryption method:")
    _print_method_menu()
    while True:
        method = input().strip()
        if method == "9":
            return
        if method not in _METHOD_NAMES:
            print("\n\033[1;91m" + "*" * 30)
            print("        INVALID")
            print("*" * 30 + "\033[0m\n")
            continue
        text = get_string_input()
        caesar_key = _get_caesar_key() if method == "6" else 0
        try:
            result = _apply_encryption(text, method, caesar_key)
        except ValueError as e:
            print(f"\n\033[91mError: {_printable(str(e))}\033[0m")
            return_to_menu()
            return
        print(f"Text to encrypt : {_printable(text)}")
        print(f"Result          : {_printable(result)}")
        _note_escaped(result)
        return_to_menu()
        break


def _encrypt_loop(count: int, count_label: str) -> None:
    """Encrypt text repeatedly using the same method."""
    text = get_string_input()
    print("\nSelect encryption method:")
    _print_method_menu()
    method = input("Choose method: ").strip()
    if method == "9":
        return
    if method not in _METHOD_NAMES:
        print("Invalid method.")
        return_to_menu()
        return
    caesar_key = _get_caesar_key() if method == "6" else 0
    result: str | bytes = text
    if count > 100:
        print("[i] Working...", flush=True)
    try:
        for _ in range(count):
            result = _apply_encryption(result, method, caesar_key)
    except ValueError as e:
        print(f"\n\033[91mError: {_printable(str(e))}\033[0m")
        return_to_menu()
        return
    print(f"Final result    : {_printable(result)}")
    _note_escaped(result)
    print(f"{count_label}: {count}")
    return_to_menu()


def _encrypt_random() -> None:
    """Encrypt text a random number of times."""
    try:
        minvalue = int(input("Enter minimum times to encrypt: ").strip())
        if minvalue < 1:
            print("Minimum must be at least 1.")
            return_to_menu()
            return
        maxvalue = int(input("Enter maximum times to encrypt: ").strip())
        if maxvalue < minvalue:
            print("\n\033[91mMax must be >= min!\033[0m")
            return_to_menu()
            return
    except ValueError:
        print("\n\033[91mPlease enter valid numbers!\033[0m")
        return_to_menu()
        return
    if not _valid_count(maxvalue):
        return_to_menu()
        return
    _encrypt_loop(random.randint(minvalue, maxvalue), "Encrypted times")


def _encrypt_told() -> None:
    """Encrypt text a specified number of times."""
    try:
        count = int(input("Enter amount of times to encrypt: ").strip())
    except ValueError:
        print("\n\033[91mPlease enter a valid number!\033[0m")
        return_to_menu()
        return
    if not _valid_count(count):
        return_to_menu()
        return
    _encrypt_loop(count, "Encrypted times")


def _encrypt_untrust() -> None:
    """Encrypt text using multiple different methods sequentially."""
    try:
        total = int(input("How many methods do you want to apply: ").strip())
    except ValueError:
        print("\n\033[91mPlease enter a valid number!\033[0m")
        return_to_menu()
        return
    if not _valid_count(total):
        return_to_menu()
        return
    text = get_string_input()
    result: str | bytes = text
    print("\nSelect encryption methods (one per prompt):")
    _print_method_menu()
    remaining = total
    case_matters = False  # True while the data is compressed or Base64
    while remaining > 0:
        method = input("Choose method: ").strip()
        if method == "9":
            return
        if method not in _METHOD_NAMES:
            print("Invalid method.")
            continue
        caesar_key = _get_caesar_key() if method == "6" else 0
        try:
            if method == "5" and case_matters:
                raise ValueError("Morse does not keep capitals, so this data would be lost. Apply Hex or Binary first.")
            result = _apply_encryption(result, method, caesar_key)
        except ValueError as e:
            print(f"\n\033[91mError: {_printable(str(e))}\033[0m")
            print("Choose another method, or 9 to return.")
            continue
        if method in ("0", "1", "3"):
            case_matters = True
        elif method in ("2", "4", "5"):
            case_matters = False
        remaining -= 1
    print(f"Final result   : {_printable(result)}")
    _note_escaped(result)
    print(f"Methods applied: {total}")
    return_to_menu()


def Encrypt() -> None:
    """Top-level dispatcher for encryption modes."""
    print("\nEncrypt Modes:")
    print("0. Single")
    print("1. Self Insecurity (Random times)")
    print("2. Insecurity (Told times)")
    print("3. Untrust (Different methods)")
    print("4. Paranoia (All methods)")
    print("5. Return")
    mode = input().strip()
    if mode == "0":
        _encrypt_single()
    elif mode == "1":
        _encrypt_random()
    elif mode == "2":
        _encrypt_told()
    elif mode == "3":
        _encrypt_untrust()
    elif mode == "4":
        print("Paranoia mode not implemented yet")
        return_to_menu()
    elif mode == "5":
        return
    else:
        print("\n\033[1;91m" + "*" * 30)
        print("        INVALID MODE")
        print("*" * 30 + "\033[0m\n")
        return_to_menu()
