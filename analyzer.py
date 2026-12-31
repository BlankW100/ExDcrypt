"""File and string analysis features for ExDcrypt."""

import ast
import base64
import binascii
import os
import re
import tkinter as tk
from tkinter import filedialog

from constants import _FILE_MAGIC
from ui import get_string_input, return_to_menu


def _analyze_content(text: str) -> None:
    """Analyze string content for encoding patterns."""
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


def FileAnalyze() -> None:
    """Top-level dispatcher for file analysis modes."""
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
