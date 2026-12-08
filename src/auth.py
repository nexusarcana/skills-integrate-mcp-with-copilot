import hashlib
import hmac
import json
import secrets
from pathlib import Path

TEACHER_ACCOUNTS_FILE = Path(__file__).with_name("teachers.json")
PASSWORD_HASH_ITERATIONS = 310_000
PASSWORD_HASH_SCHEME = "pbkdf2_sha256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return (
        f"{PASSWORD_HASH_SCHEME}${PASSWORD_HASH_ITERATIONS}"
        f"${salt.hex()}${digest.hex()}"
    )


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        scheme, iterations, salt_hex, digest_hex = encoded_hash.split("$")
        if scheme != PASSWORD_HASH_SCHEME:
            return False
        iteration_count = int(iterations)
        if not 100_000 <= iteration_count <= 2_000_000:
            return False
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
        if len(salt) != 16 or len(expected_digest) != hashlib.sha256().digest_size:
            return False
        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iteration_count,
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual_digest, expected_digest)


def load_teacher_accounts(path: Path | None = None) -> dict[str, str]:
    accounts_path = path or TEACHER_ACCOUNTS_FILE
    data = json.loads(accounts_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("teachers"), dict):
        raise ValueError("Expected a JSON object with a teachers object")

    accounts = data["teachers"]
    if any(
        not isinstance(username, str)
        or not username.strip()
        or not isinstance(password_hash, str)
        for username, password_hash in accounts.items()
    ):
        raise ValueError("Teacher usernames and password hashes must be strings")
    return accounts


def save_teacher_accounts(accounts: dict[str, str], path: Path | None = None) -> None:
    accounts_path = path or TEACHER_ACCOUNTS_FILE
    accounts_path.write_text(
        json.dumps({"teachers": accounts}, indent=2) + "\n",
        encoding="utf-8",
    )
    accounts_path.chmod(0o600)
