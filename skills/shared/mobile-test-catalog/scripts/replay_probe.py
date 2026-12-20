#!/usr/bin/env python3
"""Replays a request captured with Logger++ by mimicking its headers.

Purpose: when a host sits behind Cloudflare or a WAF that fingerprints the
client, a `curl` or a `requests` call with a script User-Agent receives `error 1010`
(`browser_signature_banned`) and it looks like the API is blocking when the CDN is
actually blocking. Copying the real client header, exactly as the proxy captured it,
is the only thing that makes the replay reach the backend.

Safety: non-GET methods are not sent without `--send`. Every attempt is logged
to a JSONL for evidence.

Usage:
  python3 replay_probe.py --export cap.json --base-url https://api.example.com \
      --path /api/orders/123 --log probe.jsonl
  python3 replay_probe.py --export cap.json --base-url https://api.example.com \
      --path /api/items --method POST --body '{"name":"x"}' --send --log probe.jsonl
"""
import argparse
import base64
import json
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

DROP = {"host", "content-length", "accept-encoding", "connection", "authorization"}


def template(export_path):
    """First request with Bearer from the export. Returns headers and token."""
    for item in json.load(open(export_path)):
        raw = base64.b64decode(item["Request"]["AsBase64"]).decode("utf-8", "replace")
        head = raw.split("\r\n\r\n", 1)[0]
        if "authorization: bearer" not in head.lower():
            continue
        hdrs, token = {}, None
        for line in head.split("\r\n")[1:]:
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            key, value = key.strip(), value.strip()
            if key.lower() == "authorization":
                token = value.split("Bearer ", 1)[-1].strip()
                continue
            if key.lower() in DROP:
                continue
            hdrs[key] = value
        return hdrs, token
    sys.exit("the export has no request with Bearer")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", required=True, help="Logger++ JSON export")
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--path", required=True)
    ap.add_argument("--method", default="GET")
    ap.add_argument("--body", default=None)
    ap.add_argument("--no-auth", action="store_true")
    ap.add_argument("--delay", type=float, default=1.0,
                    help="seconds before sending, so requests are not chained")
    ap.add_argument("--send", action="store_true",
                    help="required for non-GET methods")
    ap.add_argument("--log", default="probe.jsonl")
    a = ap.parse_args()

    hdrs, token = template(a.export)
    method = a.method.upper()
    if method != "GET" and not a.send:
        print("[dry run] method %s without --send: nothing is sent" % method)
        print("headers:", json.dumps(hdrs, indent=2)[:600])
        return 0

    url = a.base_url.rstrip("/") + a.path
    data = a.body.encode() if a.body else None
    req = urllib.request.Request(url, data=data, method=method)
    for key, value in hdrs.items():
        req.add_header(key, value)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if token and not a.no_auth:
        req.add_header("Authorization", "Bearer " + token)

    time.sleep(a.delay)
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()) as r:
            status, text = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        status, text = -1, "%s: %s" % (type(e).__name__, e)
    elapsed = int((time.time() - started) * 1000)

    print("HTTP %s  %s bytes  %s ms" % (status, len(text), elapsed))
    print(text[:1200])
    if "browser_signature_banned" in text or "Error 1010" in text:
        print("\nThe CDN rejected the client fingerprint: check that the copied "
              "headers include User-Agent, Origin, Referer and X-Requested-With.")

    with open(a.log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(),
                             "method": method, "url": url, "status": status,
                             "ms": elapsed, "len": len(text),
                             "head": text[:200]}, ensure_ascii=False) + "\n")
    print("\nlogged to %s" % a.log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
