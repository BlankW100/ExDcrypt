# ExDcrypt

## Overview
ExDcrypt is a Python-based tool for encryption, decryption, and file analysis. It supports multiple encryption methods, including Gzip, Bzip2, Hex, Base64, Binary, Morse, Caesar Cipher, Atbash Cipher, and ROT13. The tool offers various modes to apply these methods, such as single encryption, repeated encryption with a single method, or applying multiple different methods.

> **Note:** These methods are encodings, compression and classical ciphers. They are for learning and fun, and do not protect secrets.

## Features
- **Encryption Modes**:
  - **Single**: Apply one encryption method to your input.
  - **Self Insecurity**: Apply a chosen method a random number of times (1 to 1000).
  - **Insecurity**: Apply a chosen method a specific number of times (1 to 1000).
  - **Untrust**: Apply different encryption methods sequentially.
  - **Paranoia**: (Not yet implemented) Apply all methods in sequence.
- **Decryption**:
  - **Bruteforce**: Try every method and all 25 Caesar shifts on one input (one layer deep).
  - **Normal**: Decrypt with one chosen method.
- **File Analysis**:
  - **Text / String**: Suggest which encoding or cipher a string may use.
  - **File**: Pick a file to see its size, file type, text encoding and likely content encoding.
- **User Interface**: Interactive CLI with a clear menu system and ASCII art banner.

## Requirements
- Windows
- Python 3.13.7 and above
- Required Python libraries:
  - `pyfiglet`
  - `morse3`
- Everything else, including `tkinter`, comes with the standard Python installer for Windows.

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/BlankW100/ExDcrypt.git
   cd ExDcrypt
   ```
2. Install the required dependencies:
   ```bash
   pip install pyfiglet morse3
   ```
3. Run the script:
   ```bash
   python ExDcrypt.py
   ```

## Usage
1. Run the script to see the main menu with the following options:
   - **0. Encrypt**: Choose from various encryption modes and methods.
   - **1. Dcrypt**: Decrypt text with bruteforce or a chosen method.
   - **2. File Analyze**: Analyze text or a file.
   - **3. How this works??**: Display a brief explanation of the tool.
   - **4. Exit**: Close the program.
2. Follow the prompts to select modes, input text, and choose encryption/decryption methods.
3. After each operation, press 'M' to return to the main menu or any other key to exit.

## Example
To encrypt a string using Base64:
1. Select `0` (Encrypt) from the main menu.
2. Choose mode `0` (Single).
3. Select method `3` (Base64).
4. Enter your string (e.g., "Hello").
5. View the Base64-encoded result (`SGVsbG8=`).

### Undoing several methods
Decrypt in reverse order, one method at a time. For Gzip then Base64, decrypt with Base64 first, then paste the `b'...'` result into Gzip.

## Project Structure
| File | Purpose |
|---|---|
| `ExDcrypt.py` | Entry point |
| `main.py` | Main menu |
| `encrypt.py` / `decrypt.py` | Encryption and decryption modes |
| `crypto.py` | The methods themselves |
| `analyzer.py` | Text and file analysis |
| `ui.py` / `constants.py` | Prompts and shared values |

## Author
- **B1u3**

## License
<a href="https://github.com/BlankW100/ExDcrypt.git">ExDcrypt</a> © 2025 by <a href="https://github.com/BlankW100">Woon Yu Hern (B1u3_)</a> is licensed under <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a><img src="https://mirrors.creativecommons.org/presskit/icons/cc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/by.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;"><img src="https://mirrors.creativecommons.org/presskit/icons/nc.svg" alt="" style="max-width: 1em;max-height:1em;margin-left: .2em;">

## Notes
- `Paranoia` mode is not yet implemented.
- Morse does not keep capital letters, and only supports A-Z, 0-9, spaces and `. , ? ! - / @ ( )`. Other characters show an error.
- Gzip and Bzip2 produce binary data. If you apply Binary, Caesar, Atbash or ROT13 after them, the tool adds a Base64 step first and tells you. Undo that step with Base64. Morse is refused after Gzip, Bzip2 or Base64 because it would lose data; apply Hex or Binary first.
- Results are limited to 1,000,000 characters or bytes.
- Binary now uses UTF-8 bytes, so Binary output of accented letters from older versions decodes differently.
- The tool uses `msvcrt` for keypress detection, which is Windows-specific.
