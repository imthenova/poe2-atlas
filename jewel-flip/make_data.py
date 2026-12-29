"""Rebuild mods.json and emotions.json from an installed Path of Building (PoE2). Run it again after a game patch."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
POB = os.environ.get("POB_DIR") or os.path.join(os.path.expanduser("~"), "Downloads", "PathOfBuildingCommunity-PoE2-Portable")
KEYS = {"strjewel": "Ruby", "dexjewel": "Emerald", "intjewel": "Sapphire"}


def read(name):
    with open(os.path.join(POB, "Data", name), encoding="utf8") as f:
        return f.read().splitlines()


def save(name, rows):
    with open(os.path.join(HERE, name), "w", encoding="utf8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")
    print(name, len(rows))


mods = {}
for line in read("ModJewel.lua"):
    m = re.match(r'\s*\["(\w+)"\] = \{ type = "(\w+)", affix = "[^"]*", (.*?), statOrder', line)
    if not m:
        continue
    keys = re.findall(r'"(\w+)"', re.search(r"weightKey = \{([^}]*)\}", line)[1])
    vals = [int(x) for x in re.findall(r"\d+", re.search(r"weightVal = \{([^}]*)\}", line)[1])]
    mods[m[1]] = {"text": " / ".join(re.findall(r'"([^"]*)"', m[3])), "side": m[2].lower(),
                  "jewels": [KEYS[k] for k, v in zip(keys, vals) if v and k in KEYS],
                  "stat": ["explicit.stat_" + x for x in re.findall(r"\[(\d+)\] =", line[line.find("tradeHashes"):])]}
save("mods.json", [v for k, v in mods.items() if v["jewels"] and "Radius" not in k])

rows = []
for line in read("LiquidEmotions.lua"):
    m = re.search(r'name = "([^"]+)", radiusJewel = false', line)
    if not m:
        continue
    gives = []
    for jewel, body in re.findall(r'\["(Ruby|Sapphire|Emerald|Diamond)"\] = \{([^}]*)\}', line):
        for side, mod in re.findall(r'\["(\w+)"\] = "(\w+)"', body):
            x = mods.get(mod, {})
            gives.append({"jewel": jewel, "side": side.lower(), "text": x.get("text", mod), "stat": x.get("stat", [])})
    rows.append({"emotion": m[1], "gives": gives})
save("emotions.json", rows)
