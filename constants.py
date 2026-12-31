"""Shared constants for ExDcrypt."""

_MAX_SIZE = 1_000_000  # max characters/bytes of any result
_MAX_TIMES = 1000      # max number of repeated encryptions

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
