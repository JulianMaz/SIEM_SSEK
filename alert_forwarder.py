#!/usr/bin/env python3
"""
Lit stdin (via syslog-ng) et envoie chaque alerte unique vers Slack.
Déduplication simple : évite les doublons identiques pendant 60 s.
"""

import os, sys, json, time
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

SLACK_WEBHOOK = os.getenv("SLACK_WEBHOOK")
MAX_RETRIES = 3
RETRY_DELAY = 1.5
DEDUP_WINDOW = 60  # secondes
seen = {}

def post_json(url, payload):
    data = json.dumps(payload).encode("utf-8")
    req = Request(url, data=data, headers={"Content-Type": "application/json"})
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with urlopen(req, timeout=10) as r:
                return r.read()
        except (HTTPError, URLError) as e:
            if attempt == MAX_RETRIES:
                sys.stderr.write(f"SLACK ERR: {e}\n")
                return
            time.sleep(RETRY_DELAY * attempt)

def send_slack(text):
    if not SLACK_WEBHOOK:
        return
    post_json(SLACK_WEBHOOK, {"text": text.strip()})

def main():
    while True:
        line = sys.stdin.readline()
        if not line:
            time.sleep(0.2)
            continue
        msg = line.strip()
        now = time.time()

        # anti-spam basique
        if msg in seen and now - seen[msg] < DEDUP_WINDOW:
            continue
        seen[msg] = now
        # purge anciens messages
        for k, t in list(seen.items()):
            if now - t > 2 * DEDUP_WINDOW:
                del seen[k]

        send_slack(msg)

if __name__ == "__main__":
    main()

