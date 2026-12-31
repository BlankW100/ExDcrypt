"""ExDcrypt - Encryption, decryption, and file analysis tool.

This module serves as the entry point. The main logic is split across:
- constants.py: shared constants
- ui.py: user interaction helpers
- crypto.py: encryption/decryption core
- encrypt.py: encryption modes
- decrypt.py: decryption modes
- analyzer.py: file/string analysis
- main.py: main menu loop
"""

from main import main

if __name__ == "__main__":
    main()
