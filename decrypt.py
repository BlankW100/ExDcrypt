"""Decryption features for ExDcrypt."""

from constants import _METHOD_NAMES, _DECRYPT_HINTS
from crypto import _apply_decryption
from ui import get_string_input, _print_method_menu, _get_caesar_key, _printable, _note_escaped, _wait_key, return_to_menu


def _decrypt_normal() -> None:
    """Decrypt text by choosing a specific method."""
    print("\nSelect decryption method:")
    _print_method_menu()
    while True:
        method = input("Enter method number: ").strip()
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
            result = _apply_decryption(text, method, caesar_key)
        except Exception as e:
            print(f"\n\033[91mError: {_printable(str(e))}\033[0m")
            print(_DECRYPT_HINTS.get(method, ""))
            print("Press any key to try again...")
            _wait_key()
            continue
        print(f"{_METHOD_NAMES[method]} decryption result: {_printable(result)}")
        _note_escaped(result)
        if isinstance(result, bytes):
            print("[i] Result is binary data, shown as bytes")
        print(f"Text to decrypt: {_printable(text)}")
        return_to_menu()
        break


def _is_useful(result: str | bytes) -> bool:
    """Skip empty results and bytes that are not Gzip/Bzip2 data."""
    if isinstance(result, bytes):
        return result.startswith((b"\x1f\x8b", b"BZh"))
    return bool(result)


def _decrypt_bruteforce() -> None:
    """Decrypt text by trying all methods and Caesar shifts."""
    text = get_string_input()
    print("\n--- Bruteforce Decrypt Results ---")
    found = False
    shown = []
    for method in ("0", "1", "2", "3", "4", "5", "7", "8"):
        try:
            r = _apply_decryption(text, method)
            if _is_useful(r):
                print(f"[{_METHOD_NAMES[method]:<16}]  {_printable(text)}  ->  {_printable(r)}")
                shown.append(r)
                found = True
        except Exception:
            pass
    for shift in range(1, 26):
        try:
            r = _apply_decryption(text, "6", shift)
            print(f"[Caesar shift={shift:2d}    ]  {_printable(text)}  ->  {_printable(r)}")
            shown.append(r)
            found = True
        except Exception:
            pass
    if not found:
        print("No successful decryption found.")
    _note_escaped(*shown)
    print("\n--- Done ---")
    return_to_menu()


def Dcrypt() -> None:
    """Top-level dispatcher for decryption modes."""
    print("\nDecrypt Modes:")
    print("1. Bruteforce (all methods)")
    print("2. Normal (choose method)")
    mode = input("Select decrypt mode: ").strip()
    if mode == "2":
        _decrypt_normal()
    elif mode == "1":
        _decrypt_bruteforce()
    else:
        print("Invalid mode selected.")
        print("\nPress any key to return...")
        _wait_key()
