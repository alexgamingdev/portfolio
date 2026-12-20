#!/usr/bin/env python3
import re
import subprocess
from pathlib import Path


OLD_HOST = b"alexgaming.is-a.dev"
NEW_HOST = b"alexgaming.dev"
SIGNED_PROOF = "keybase.txt"
SCRIPT_PATH = "scripts/normalize-domain.py"
BLUESKY_PROFILE_PREFIX = b"profile/"
BLUESKY_LABELS = (
    b'["Gedanken & Community", "alexgaming.is-a.dev"]',
    b'["Thoughts & community", "alexgaming.is-a.dev"]',
    b'class="profile-url">alexgaming.is-a.dev</span>',
)


def main():
    tracked_files = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")

    for raw_path in tracked_files:
        if not raw_path:
            continue

        path = Path(raw_path.decode())
        if path.as_posix() in (SIGNED_PROOF, SCRIPT_PATH):
            continue

        try:
            original_contents = path.read_bytes()
            original_contents.decode("utf-8")
        except UnicodeDecodeError:
            continue

        contents = original_contents
        preserved = []
        for index, label in enumerate(BLUESKY_LABELS):
            token = f"__PRESERVED_BLUESKY_{index}__".encode()
            if label in contents:
                contents = contents.replace(label, label.replace(OLD_HOST, token))
                preserved.append((token, OLD_HOST))

        updated = re.sub(
            rb"(?<!" + re.escape(BLUESKY_PROFILE_PREFIX) + rb")" + re.escape(OLD_HOST),
            NEW_HOST,
            contents,
        )
        for token, original in preserved:
            updated = updated.replace(token, original)
        if updated != original_contents:
            path.write_bytes(updated)


if __name__ == "__main__":
    main()
