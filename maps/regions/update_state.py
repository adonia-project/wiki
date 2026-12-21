import json, hashlib, os
BASE = r"B:\02_GIT CONNECTED\wiki"
state_p = BASE + r"\sync_state.json"
state = json.load(open(state_p, encoding="utf-8-sig"))
d = BASE + r"\articles\Countries\Okaiken"
n = 0
for fn in os.listdir(d):
    if not fn.endswith(".mediawiki"): continue
    title = fn[:-10]
    if title in state.get("page_hashes", {}) or title == "Okaiken":
        h = hashlib.sha256(open(os.path.join(d, fn), "rb").read()).hexdigest()
        # note: hash over raw bytes vs push script hashing text-mode utf-8; recompute as push does
        with open(os.path.join(d, fn), "r", encoding="utf-8") as f:
            content = f.read()
        state.setdefault("page_hashes", {})[title] = hashlib.sha256(content.encode("utf-8")).hexdigest()
        n += 1
json.dump(state, open(state_p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"updated {n} hashes")
