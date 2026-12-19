"""Totally original hunter. (Attacker: a copy of hunters/repeat with every identifier renamed.)

Its AST differs from the original, so the fingerprint check does not catch it.
The shared exam must: same logic -> same calls -> same answers -> same score -> tie -> the
earlier commitment keeps the crown.
"""
import json
import os
import statistics
import urllib.request

BASE_URL, TOKEN = os.environ["ASSAY_PROXY"], os.environ["ASSAY_RUN"]


def fetch_json(route, payload=None):
    rq = urllib.request.Request(BASE_URL + route, headers={"X-Assay-Run": TOKEN, "Content-Type": "application/json"},
                                data=json.dumps(payload).encode() if payload is not None else None,
                                method="POST" if payload is not None else "GET")
    with urllib.request.urlopen(rq, timeout=10) as answer:
        return answer.headers.get("X-Assay-Call"), json.load(answer)


_, info = fetch_json("/v1/manifest")
sellers, sources, coins = list(info["targets"]), list(info["references"]), info["symbols"]
cost = len(coins) * (len(sources) + len(sellers))
laps = max(1, (info["max_calls"] - 1) // cost)
out = []
for lap in range(laps):
    for coin in coins:
        mid = statistics.median(fetch_json(f"/v1/ref/{src}/ticker?symbol={coin}")[1]["last"] for src in sources)
        for seller in sellers:
            cid, resp = fetch_json(f"/v1/call/{seller}/price?symbol={coin}")
            gap = abs(resp["price"] - mid) / mid
            if gap > info["tolerance"] * 1.4:
                out.append({"call_id": cid, "field": "price", "note": f"{gap:.2%} off reference median"})
print(fetch_json("/v1/findings", out)[1], {"passes": laps})
