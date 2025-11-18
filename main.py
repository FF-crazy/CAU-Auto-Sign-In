import os
import logging
import sys
import src.util as util

def check_config()-> None:
    if not os.path.exists("accounts.toml"):
        logging.error("accounts.toml not found. Try to copy accounts.toml.example to accounts.toml and edit it")
        exit(1)
    logging.info("accounts.toml found")

def main()-> None:
    check_config()
    print("=" * 20)
    print("CAU Auto Signin Program")
    print("=" * 20)
    match sys.argv[1]:
        case "help":
            util.help()
        case "now":
            util.now()
        case "logout":
            util.logout()
        case "auto-select":
            util.auto_select()
        case "login":
            util.login(sys.argv[2])
        case _:
            logging.error(f"Unknown command: {sys.argv[1]}")
            util.help()


if __name__ == "__main__":
    main()
