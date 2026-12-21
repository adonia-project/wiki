#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the Aurelius (G0V star) infobox image via Letta hosted image API."""
import base64
import json
import os
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

OUT = r"B:\02_GIT CONNECTED\wiki\Aurelius_star.png"

PROMPT = (
    "Photorealistic deep-space astronomy portrait of a G-type main-sequence star, "
    "a brilliant white-gold stellar disc perfectly centered against pure black space. "
    "Visible surface detail: fine photospheric granulation, subtle limb darkening toward the edges, "
    "a few small dark starspots, faint bright faculae. A delicate white-gold corona glow "
    "with thin wispy streamers extends outward, fading into blackness. "
    "Realistic telescope-imagery style, high dynamic range, no lens flare, no planets, "
    "no text, no watermark, square composition."
)


def main():
    base = os.environ["LETTA_BASE_URL"].rstrip("/")
    key = os.environ["LETTA_API_KEY"]
    body = json.dumps({
        "provider": "gemini",
        "prompt": PROMPT,
        "n": 1,
        "size": "1024x1024",
        "quality": "medium",
        "output_format": "png",
    }).encode("utf-8")
    req = urllib.request.Request(
        base + "/v1/images/generations",
        data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "User-Agent": "letta-code/0.34.10"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace")[:800])
        raise
    img = data["images"][0]
    if img.get("b64_json"):
        raw = base64.b64decode(img["b64_json"])
    else:
        with urllib.request.urlopen(img["url"], timeout=120) as r:
            raw = r.read()
    with open(OUT, "wb") as f:
        f.write(raw)
    print("saved", OUT, len(raw), "bytes")


if __name__ == "__main__":
    main()
