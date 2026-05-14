import pyfiglet
import base64
import random
import os
import msvcrt
import gzip
import bz2
import binascii
import re
import ast
import tkinter as tk
from tkinter import filedialog
from morse3 import Morse as m

# --- Constants ---

_METHOD_NAMES = {
    "0": "Gzip", "1": "Bzip2", "2": "Hex", "3": "Base64",
    "4": "Binary", "5": "Morse", "6": "Caesar Cipher",
    "7": "Atbash Cipher", "8": "ROT13",
}

_ROT13 = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
    "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm",
)

_DECRYPT_HINTS = {
    "0": "Paste the exact bytes output (e.g. b'\\x1f\\x8b...')",
    "1": "Paste the exact bytes output (e.g. b'BZh...')",
    "2": "Make sure input is valid hex (e.g. '48656c6c6f')",
    "3": "Make sure input is valid Base64 (e.g. 'SGVsbG8=')",
    "4": "Make sure input is valid 8-bit binary (e.g. '01101000 01101001')",
    "5": "Make sure input is valid Morse code",
    "6": "Make sure input is text and key is a valid number",
    "7": "Make sure input is alphabetic text",
    "8": "Make sure input is alphabetic text",
}

# --- Shared helpers ---

def get_string_input() -> str:
    while True:
        text = input("\nEnter your string: ").strip()
        if text:
            return text
        print("\n\033[91mEmpty input not allowed!\033[0m")
        print("Press any key to try again...")
        msvcrt.getch()


def _print_method_menu() -> None:
    for key, name in _METHOD_NAMES.items():
        print(f"{key}. {name}")
    print("9. Return")


def _get_caesar_key() -> int:
    while True:
        val = input("Enter shift key (number): ").strip()
        if val.isdigit():
            return int(val)
        print("Invalid key! Must be a number.")


def _to_str(v: str | bytes) -> str:
    if isinstance(v, str):
        return v
    if isinstance(v, bytes):
        return v.decode(errors="ignore")
    return str(v)


def _apply_encryption(result: str | bytes, method: str, caesar_key: int = 0) -> str | bytes:
    if method == "0":
        return gzip.compress(result.encode() if isinstance(result, str) else result)
    if method == "1":
        return bz2.compress(result.encode() if isinstance(result, str) else result)
    if method == "2":
        return result.encode("utf-8").hex() if isinstance(result, str) else result.hex()
    if method == "3":
        return base64.b64encode(result.encode() if isinstance(result, str) else result)
    if method == "4":
        s = _to_str(result)
        return " ".join(format(ord(x), "08b") for x in s)
    if method == "5":
        s = _to_str(result)
        return str(m(s).stringToMorse())
    if method == "6":
        s = _to_str(result)
        return "".join(
            chr((ord(c) - 65 + caesar_key) % 26 + 65) if c.isupper() else
            chr((ord(c) - 97 + caesar_key) % 26 + 97) if c.islower() else c
            for c in s
        )
    if method == "7":
        s = _to_str(result)
        return "".join(
            chr(155 - ord(c)) if c.isupper() else
            chr(219 - ord(c)) if c.islower() else c
            for c in s
        )
    if method == "8":
        return _to_str(result).translate(_ROT13)
    return result


def _apply_decryption(text: str, method: str, caesar_key: int = 0) -> str:
    if method == "0":
        return gzip.decompress(ast.literal_eval(text)).decode()
    if method == "1":
        return bz2.decompress(ast.literal_eval(text)).decode()
    if method == "2":
        return bytes.fromhex(text).decode("utf-8")
    if method == "3":
        return base64.b64decode(text).decode()
    if method == "4":
        chunks = text.split()
        if not chunks:
            raise ValueError("Empty input")
        if not all(set(c) <= {"0", "1"} for c in chunks):
            raise ValueError("Invalid binary format — use only 0s and 1s")
        if not all(len(c) == 8 for c in chunks):
            raise ValueError("Each binary chunk must be exactly 8 bits")
        result = ""
        for chunk in chunks:
            value = int(chunk, 2)
            if value > 0x10FFFF:
                raise ValueError(f"Invalid character code: {value}")
            result += chr(value)
        return result
    if method == "5":
        return str(m(text).morseToString())
    if method == "6":
        return "".join(
            chr((ord(c) - 65 - caesar_key) % 26 + 65) if c.isupper() else
            chr((ord(c) - 97 - caesar_key) % 26 + 97) if c.islower() else c
            for c in text
        )
    if method == "7":
        return "".join(
            chr(155 - ord(c)) if c.isupper() else
            chr(219 - ord(c)) if c.islower() else c
            for c in text
        )
    if method == "8":
        return text.translate(_ROT13)
    raise ValueError(f"Unknown method: {method}")


# --- Encrypt ---

def _encrypt_single() -> None:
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
        result = _apply_encryption(text, method, caesar_key)
        print(f"Text to encrypt : {text}")
        print(f"Result          : {result}")
        return_to_menu()
        break


def _encrypt_loop(count: int, count_label: str) -> None:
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
    for _ in range(count):
        result = _apply_encryption(result, method, caesar_key)
    print(f"Final result    : {result}")
    print(f"{count_label}: {count}")
    return_to_menu()


def _encrypt_random() -> None:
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
        _encrypt_loop(random.randint(minvalue, maxvalue), "Encrypted times")
    except ValueError:
        print("\n\033[91mPlease enter valid numbers!\033[0m")
        return_to_menu()


def _encrypt_told() -> None:
    try:
        count = int(input("Enter amount of times to encrypt: ").strip())
        _encrypt_loop(count, "Encrypted times")
    except ValueError:
        print("\n\033[91mPlease enter a valid number!\033[0m")
        return_to_menu()


def _encrypt_untrust() -> None:
    try:
        total = int(input("How many methods do you want to apply: ").strip())
    except ValueError:
        print("\n\033[91mPlease enter a valid number!\033[0m")
        return_to_menu()
        return
    text = get_string_input()
    result: str | bytes = text
    print("\nSelect encryption methods (one per prompt):")
    _print_method_menu()
    remaining = total
    while remaining > 0:
        method = input("Choose method: ").strip()
        if method == "9":
            return
        if method not in _METHOD_NAMES:
            print("Invalid method.")
            continue
        caesar_key = _get_caesar_key() if method == "6" else 0
        result = _apply_encryption(result, method, caesar_key)
        remaining -= 1
    print(f"Final result   : {result}")
    print(f"Methods applied: {total}")
    return_to_menu()


def Encrypt() -> None:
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


# --- Decrypt ---

def _decrypt_normal() -> None:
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
            print(f"{_METHOD_NAMES[method]} decryption result: {result}")
            print(f"Text to decrypt: {text}")
            return_to_menu()
            break
        except Exception as e:
            print(f"\n\033[91mError: {e}\033[0m")
            print(_DECRYPT_HINTS.get(method, ""))
            print("Press any key to try again...")
            msvcrt.getch()


def _decrypt_bruteforce() -> None:
    text = get_string_input()
    print("\n--- Bruteforce Decrypt Results ---")
    found = False
    for method in ("0", "1", "2", "3", "4", "5", "7", "8"):
        try:
            r = _apply_decryption(text, method)
            print(f"[{_METHOD_NAMES[method]:<16}]  {text}  ->  {r}")
            found = True
        except Exception:
            pass
    for shift in range(1, 26):
        try:
            r = _apply_decryption(text, "6", shift)
            print(f"[Caesar shift={shift:2d}    ]  {text}  ->  {r}")
            found = True
        except Exception:
            pass
    if not found:
        print("No successful decryption found.")
    print("\n--- Done ---")
    return_to_menu()


def Dcrypt() -> None:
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


# --- Analysis ---

def _analyze_content(text: str) -> None:
    candidate = b""
    try:
        if text.startswith("b'") or text.startswith("b\""):
            candidate = ast.literal_eval(text)
        else:
            candidate = text.encode()
        if candidate[:2] == b"\x1f\x8b":
            print("[+] Looks like Gzip compressed data")
    except Exception:
        pass

    try:
        if candidate[:3] == b"BZh":
            print("[+] Looks like Bzip2 compressed data")
    except Exception:
        pass

    is_binary = all(c in "01 " for c in text) and len(text.replace(" ", "")) % 8 == 0
    if is_binary:
        print("[+] Looks like Binary encoding (8-bit ASCII)")

    try:
        if not is_binary and all(c in "0123456789abcdefABCDEF" for c in text) and len(text) % 2 == 0:
            binascii.unhexlify(text)
            print("[+] Looks like Hex encoding")
    except Exception:
        pass

    try:
        if not is_binary and re.fullmatch(r"[A-Za-z0-9+/=]+", text) and len(text) % 4 == 0:
            base64.b64decode(text)
            print("[+] Looks like Base64 encoding")
    except Exception:
        pass

    if all(c in ".-/ " for c in text) and ("." in text or "-" in text):
        print("[+] Looks like Morse code")

    if any(c.isalpha() for c in text):
        print("[?] Could be Caesar Cipher (shifted text)")
        print("[?] Could be Atbash Cipher (mirrored alphabet)")
        print("[?] Could be ROT13")


_FILE_MAGIC = [
    (b"\x1f\x8b",           "[+] Gzip compressed file"),
    (b"BZh",                "[+] Bzip2 compressed file"),
    (b"PK\x03\x04",         "[+] ZIP archive"),
    (b"\x89PNG\r\n\x1a\n",  "[+] PNG image"),
    (b"%PDF",               "[+] PDF document"),
    (b"MZ",                 "[+] Windows PE executable"),
    (b"\xff\xd8\xff",       "[+] JPEG image"),
    (b"GIF87a",             "[+] GIF image (87a)"),
    (b"GIF89a",             "[+] GIF image (89a)"),
    (b"7z\xbc\xaf\x27\x1c", "[+] 7-Zip archive"),
]


def FileAnalyze() -> None:
    print("\nFile Analysis Modes:")
    print("0. Text / String Analysis")
    print("1. File Analysis")
    mode = input().strip()

    if mode == "0":
        text = get_string_input()
        print("\n--- String Analysis Results ---")
        _analyze_content(text)
        print("\n--- Analysis Complete ---")
        return_to_menu()

    elif mode == "1":
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(title="Select a file to analyze")
        root.destroy()

        if not path:
            print("\nNo file selected.")
            return_to_menu()
            return

        print("\n--- File Analysis Results ---")
        print(f"[i] File : {os.path.basename(path)}")

        try:
            size = os.path.getsize(path)
            if size < 1024:
                size_str = f"{size} B"
            elif size < 1024 * 1024:
                size_str = f"{size / 1024:.1f} KB"
            else:
                size_str = f"{size / (1024 * 1024):.1f} MB"
            print(f"[i] Size : {size_str}")
        except Exception:
            pass

        try:
            with open(path, "rb") as f:
                raw = f.read()
        except Exception as e:
            print(f"[!] Could not read file: {e}")
            return_to_menu()
            return

        matched_magic = False
        for magic, label in _FILE_MAGIC:
            if raw.startswith(magic):
                print(label)
                matched_magic = True
                break

        is_file_binary = b"\x00" in raw[:8192]
        if not matched_magic:
            print("[i] Appears to be a " + ("binary" if is_file_binary else "text") + " file")

        if not is_file_binary:
            text_content = None
            for enc in ("utf-8", "utf-16", "latin-1"):
                try:
                    text_content = raw.decode(enc)
                    print(f"[i] Encoding : {enc.upper()}")
                    break
                except (UnicodeDecodeError, ValueError):
                    continue
            if text_content:
                print("\n--- Content Analysis ---")
                _analyze_content(text_content.strip())

        print("\n--- Analysis Complete ---")
        return_to_menu()

    else:
        print("\n\033[1;91m" + "*" * 30)
        print("        INVALID MODE")
        print("*" * 30 + "\033[0m\n")


# --- Menu / Entry ---

class _ReturnToMenu(Exception):
    pass


def return_to_menu() -> None:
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


def main() -> None:
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        print(pyfiglet.figlet_format("ExDcrypt"))
        print("Welcome to ExDcrypt, by: [    B1u3    ]")
        print("\nChoose your mode:")
        print("0. Encrypt")
        print("1. Dcrypt")
        print("2. File Analyze")
        print("3. How this works??")
        print("4. Exit")
        choice = input().strip()
        try:
            if choice == "0":
                Encrypt()
            elif choice == "1":
                Dcrypt()
            elif choice == "2":
                FileAnalyze()
            elif choice == "3":
                print("\nHow this works??\n")
                print("This tool provides encryption, decryption, and file analysis modes.")
                print("Choose a mode and follow the prompts to use the features.")
                print("\nPress any key to return...")
                msvcrt.getch()
            elif choice == "4":
                exit()
            else:
                print("Choose a valid option or just alt+f4")
        except _ReturnToMenu:
            continue


if __name__ == "__main__":
    main()
