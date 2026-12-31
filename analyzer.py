"""File and string analysis features for ExDcrypt."""

import ast
import base64
import binascii
import codecs
import os
import re
import tkinter as tk
from tkinter import filedialog

from constants import _FILE_MAGIC
from ui import _wait_key, get_string_input, return_to_menu


_BOM_ENCODINGS = [
    (codecs.BOM_UTF32_LE, "utf-32", "UTF-32"),
    (codecs.BOM_UTF32_BE, "utf-32", "UTF-32"),
    (codecs.BOM_UTF16_LE, "utf-16", "UTF-16"),
    (codecs.BOM_UTF16_BE, "utf-16", "UTF-16"),
    (codecs.BOM_UTF8, "utf-8-sig", "UTF-8 (BOM)"),
]


def _decode_bom(raw: bytes) -> tuple[str, str] | None:
    """Decode data that starts with a byte order mark, returning (text, label)."""
    for bom, enc, label in _BOM_ENCODINGS:
        if raw.startswith(bom):
            try:
                return raw.decode(enc), label
            except UnicodeDecodeError:
                continue
    return None


def _is_wrapped(chunks: list[str]) -> bool:
    """Check for one long string wrapped into lines of equal width."""
    width = len(chunks[0])
    return width >= 16 and all(len(c) == width for c in chunks[1:-1]) and len(chunks[-1]) <= width


def _is_base64(chunks: list[str]) -> bool:
    """Check for Base64, telling text split by whitespace apart from prose."""
    try:
        decoded = base64.b64decode("".join(chunks), validate=True)
    except ValueError:
        return False
    if len(chunks) == 1 or _is_wrapped(chunks):
        return True
    if all(re.fullmatch(r"[A-Z]?[a-z]+|[A-Z]+|[0-9]+", c) for c in chunks):
        return False
    try:
        return all(c.isprintable() or c.isspace() for c in decoded.decode())
    except UnicodeDecodeError:
        return False


def _is_bzip2(data: bytes) -> bool:
    """Check for a Bzip2 header followed by a block or end-of-stream marker."""
    return re.match(rb"BZh[1-9](?:1AY&SY|\x17rE8P\x90)", data) is not None


def _is_pe(data: bytes) -> bool:
    """Check for an MZ header that points to a PE signature."""
    offset = int.from_bytes(data[0x3C:0x40], "little")
    return data.startswith(b"MZ") and data[offset:offset + 4] == b"PE\x00\x00"


_MAGIC_CHECKS = {b"BZh": _is_bzip2, b"MZ": _is_pe}


def _analyze_content(text: str) -> None:
    """Analyze string content for encoding patterns."""
    chunks = text.split()
    if not chunks:
        print("[i] No text content to analyze")
        return
    compact = "".join(chunks)

    found = False
    candidate = b""
    try:
        if text.startswith("b'") or text.startswith("b\""):
            candidate = ast.literal_eval(text)
        else:
            candidate = text.encode()
        if candidate[:2] == b"\x1f\x8b":
            print("[+] Looks like Gzip compressed data")
            found = True
    except Exception:
        pass

    try:
        if _is_bzip2(candidate):
            print("[+] Looks like Bzip2 compressed data")
            found = True
    except Exception:
        pass

    is_binary = all(c in "01" for c in compact) and len(compact) % 8 == 0
    if is_binary:
        print("[+] Looks like Binary encoding (8-bit ASCII)")
        found = True

    try:
        if not is_binary and (all(len(c) % 2 == 0 for c in chunks) or _is_wrapped(chunks)):
            binascii.unhexlify(compact)
            print("[+] Looks like Hex encoding")
            found = True
    except Exception:
        pass

    if not is_binary and _is_base64(chunks):
        print("[+] Looks like Base64 encoding")
        found = True

    if all(c in ".-/ " for c in text) and ("." in text or "-" in text):
        print("[+] Looks like Morse code")
        found = True

    if any(c.isascii() and c.isalpha() for c in text):
        print("[?] Could be Caesar Cipher (shifted text)")
        print("[?] Could be Atbash Cipher (mirrored alphabet)")
        print("[?] Could be ROT13")
        found = True

    if not found:
        print("[i] No known encoding detected")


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
            if raw.startswith(magic) and _MAGIC_CHECKS.get(magic, bool)(raw):
                print(label)
                matched_magic = True
                break

        bom_text = _decode_bom(raw)
        is_file_binary = bom_text is None and b"\x00" in raw[:8192]
        if not matched_magic:
            print("[i] Appears to be a " + ("binary" if is_file_binary else "text") + " file")

        if not is_file_binary:
            if bom_text:
                text_content, label = bom_text
            else:
                try:
                    text_content, label = raw.decode("utf-8"), "UTF-8"
                except UnicodeDecodeError:
                    text_content, label = raw.decode("latin-1"), "LATIN-1"
            print(f"[i] Encoding : {label}")
            print("\n--- Content Analysis ---")
            _analyze_content(text_content.strip())

        print("\n--- Analysis Complete ---")
        return_to_menu()

    else:
        print("\n\033[1;91m" + "*" * 30)
        print("        INVALID MODE")
        print("*" * 30 + "\033[0m\n")
        print("Press any key to return...")
        _wait_key()
