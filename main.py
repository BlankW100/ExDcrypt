"""Main entry point for ExDcrypt."""

import os

import pyfiglet

from encrypt import Encrypt
from decrypt import Dcrypt
from analyzer import FileAnalyze
from ui import _ReturnToMenu, _wait_key


def main() -> None:
    """Main menu loop."""
    while True:
        try:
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
                _wait_key()
            elif choice == "4":
                exit()
            else:
                print("Choose a valid option or just alt+f4")
                print("\nPress any key to return...")
                _wait_key()
        except _ReturnToMenu:
            continue
        except (KeyboardInterrupt, EOFError):
            print("\nBye!")
            exit()


if __name__ == "__main__":
    main()
