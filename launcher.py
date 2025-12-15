import sys

from src.bootstrap.bootstrap_oauth import run_bootstrap
from src.verify.verify_token import verify_token
from src.sync.sync_designs import sync_designs

def main():
    if len(sys.argv) < 2:
        print("Usage: python launcher.py [--bootstrap|--verify|--sync]")
        sys.exit(1)

    command = sys.argv[1]

    match command:
        case "--bootstrap":
            run_bootstrap()
        case "--verify":
            verify_token()
        case "--sync":
            sync_designs()
        case _:
            print(f"Unknown command: {command}")
            sys.exit(1)

if __name__ == "__main__":
    main()