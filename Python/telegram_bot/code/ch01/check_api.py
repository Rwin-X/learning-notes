"""Call the Bot API with the standard library only (no bot framework)."""
import json
import os
import sys
import urllib.error
import urllib.request

API_ROOT = "https://api.telegram.org"


def call(token: str, method: str) -> dict:
    url = f"{API_ROOT}/bot{token}/{method}"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        # The Bot API returns a JSON body for errors too.
        return json.load(error)


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        sys.exit("Set the BOT_TOKEN environment variable first.")
    reply = call(token, "getMe")
    if not reply["ok"]:
        sys.exit(f"Error {reply['error_code']}: {reply['description']}")
    bot = reply["result"]
    print(f"Connected as @{bot['username']} (id={bot['id']})")


if __name__ == "__main__":
    main()
