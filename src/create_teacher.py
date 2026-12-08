import argparse
from getpass import getpass

from src.auth import (
    TEACHER_ACCOUNTS_FILE,
    hash_password,
    load_teacher_accounts,
    save_teacher_accounts,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Add a teacher login account.")
    parser.add_argument("username", help="Username assigned to the teacher")
    username = parser.parse_args().username.strip()
    if not username:
        parser.error("username cannot be empty")

    password = getpass("Teacher password (12+ characters): ")
    confirmation = getpass("Confirm password: ")
    if len(password) < 12:
        parser.error("password must be at least 12 characters")
    if password != confirmation:
        parser.error("passwords do not match")

    if TEACHER_ACCOUNTS_FILE.exists():
        accounts = load_teacher_accounts()
    else:
        accounts = {}

    if username in accounts:
        parser.error(f"teacher account {username!r} already exists")

    accounts[username] = hash_password(password)
    save_teacher_accounts(accounts)
    print(f"Added teacher account {username!r} to {TEACHER_ACCOUNTS_FILE}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
