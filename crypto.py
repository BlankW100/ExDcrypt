"""Encryption and decryption core engine for ExDcrypt."""

import ast
import base64
import binascii
import bz2
import gzip
import re

from morse3 import Morse as m
from constants import _ROT13
from ui import _to_str


def _apply_encryption(result: str | bytes, method: str, caesar_key: int = 0) -> str | bytes:
    """Apply encryption using the specified method."""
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
        codes = m("").codes
        bad = sorted({c for c in s if not c.isascii() or c.lower() not in codes})
        if bad:
            shown = " ".join(repr(c) for c in bad[:10]) + (" ..." if len(bad) > 10 else "")
            raise ValueError(f"Morse does not support: {shown}")
        return m(s).stringToMorse()
    if method == "6":
        s = _to_str(result)
        return "".join(
            chr((ord(c) - 65 + caesar_key) % 26 + 65) if "A" <= c <= "Z" else
            chr((ord(c) - 97 + caesar_key) % 26 + 97) if "a" <= c <= "z" else c
            for c in s
        )
    if method == "7":
        s = _to_str(result)
        return "".join(
            chr(155 - ord(c)) if "A" <= c <= "Z" else
            chr(219 - ord(c)) if "a" <= c <= "z" else c
            for c in s
        )
    if method == "8":
        return _to_str(result).translate(_ROT13)
    return result


def _apply_decryption(text: str, method: str, caesar_key: int = 0) -> str:
    """Apply decryption using the specified method."""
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
        text = re.sub(r"\s*/\s*", "  ", text)  # "/" is a common word separator
        tokens = text.split()
        if not tokens:
            raise ValueError("Empty input")
        codes = set(m("").codes.values())
        for token in tokens:
            if token not in codes:
                raise ValueError(f"Unknown Morse code: {token[:20]}")
        return m(text).morseToString()
    if method == "6":
        return "".join(
            chr((ord(c) - 65 - caesar_key) % 26 + 65) if "A" <= c <= "Z" else
            chr((ord(c) - 97 - caesar_key) % 26 + 97) if "a" <= c <= "z" else c
            for c in text
        )
    if method == "7":
        return "".join(
            chr(155 - ord(c)) if "A" <= c <= "Z" else
            chr(219 - ord(c)) if "a" <= c <= "z" else c
            for c in text
        )
    if method == "8":
        return text.translate(_ROT13)
    raise ValueError(f"Unknown method: {method}")
