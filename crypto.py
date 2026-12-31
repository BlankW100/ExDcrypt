"""Encryption and decryption core engine for ExDcrypt."""

import ast
import base64
import bz2
import gzip
import io
import re

from morse3 import Morse as m
from constants import _MAX_SIZE, _ROT13
from ui import _to_str


def _check_size(result: str | bytes, label: str = "Result") -> str | bytes:
    """Return the result unchanged, or raise ValueError when it is too large."""
    if len(result) > _MAX_SIZE:
        raise ValueError(f"{label} is too large (limit is {_MAX_SIZE:,} characters/bytes)")
    return result


def _apply_encryption(result: str | bytes, method: str, caesar_key: int = 0) -> str | bytes:
    """Apply encryption using the specified method."""
    return _check_size(_encrypt_step(result, method, caesar_key))


def _encrypt_step(result: str | bytes, method: str, caesar_key: int) -> str | bytes:
    """Run one encryption step without the size check."""
    if method == "0":
        return gzip.compress(_check_size(result.encode() if isinstance(result, str) else result, "Input"))
    if method == "1":
        return bz2.compress(_check_size(result.encode() if isinstance(result, str) else result, "Input"))
    if method == "2":
        return result.encode("utf-8").hex() if isinstance(result, str) else result.hex()
    if method == "3":
        return base64.b64encode(result.encode() if isinstance(result, str) else result).decode("ascii")
    if method == "4":
        s = _to_str(result)
        return " ".join(format(x, "08b") for x in s.encode("utf-8"))
    if method == "5":
        s = result if isinstance(result, str) else _bytes_to_result(result)
        if isinstance(s, bytes):
            raise ValueError("Morse does not keep capitals, so compressed data would be lost. Apply Hex first.")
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


def _bytes_to_result(data: bytes) -> str | bytes:
    """Return text when the bytes are valid UTF-8, otherwise the raw bytes."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data


def _parse_bytes(text: str) -> bytes:
    """Parse pasted bytes output such as b'...'."""
    try:
        data = ast.literal_eval(text)
    except (ValueError, SyntaxError, MemoryError, RecursionError):
        data = None
    if not isinstance(data, bytes):
        raise ValueError("Input is not a bytes value like b'...'")
    if not data:
        raise ValueError("Empty input")
    return data


def _apply_decryption(text: str, method: str, caesar_key: int = 0) -> str | bytes:
    """Apply decryption using the specified method."""
    if method == "0":
        with gzip.GzipFile(fileobj=io.BytesIO(_parse_bytes(text))) as f:
            return _bytes_to_result(_check_size(f.read(_MAX_SIZE + 1)))
    if method == "1":
        with bz2.BZ2File(io.BytesIO(_parse_bytes(text))) as f:
            return _bytes_to_result(_check_size(f.read(_MAX_SIZE + 1)))
    if method == "2":
        return _bytes_to_result(bytes.fromhex(text))
    if method == "3":
        text = "".join(text.split())
        if re.fullmatch(r"b'.*'|b\".*\"", text):  # pasted from older versions
            text = text[2:-1]
        if not text:
            raise ValueError("Empty input")
        return _bytes_to_result(base64.b64decode(text, validate=True))
    if method == "4":
        chunks = text.split()
        if not chunks:
            raise ValueError("Empty input")
        if not all(set(c) <= {"0", "1"} for c in chunks):
            raise ValueError("Invalid binary format — use only 0s and 1s")
        if not all(len(c) == 8 for c in chunks):
            raise ValueError("Each binary chunk must be exactly 8 bits")
        return _bytes_to_result(bytes(int(c, 2) for c in chunks))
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
