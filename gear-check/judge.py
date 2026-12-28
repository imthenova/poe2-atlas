"""Turns recognized text of a PoE2 (Traditional Chinese) item tooltip into a worth-it verdict.

Offline: needs only rules.json next to this file. No game access here.
"""
import json
import os
import re
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))

# Checked in this order: longer names first, because 弓 is inside 十字弓 and so on.
SLOTS = [
    ("xbow", "十字弓"), ("bow", "弓"), ("ring", "戒指"), ("belt", "腰帶|^帶"), ("gloves", "手套"),
    ("boots", "鞋|長靴|^子"), ("helmet", "頭盔|頭部|頭飾"), ("chest", "胸甲"),
    ("focus", "法器"), ("quiver", "箭袋|^月刂|^[箭前]袋"), ("shield", "盾"),
    ("staff", "長杖"), ("w2", "雙手|細杖|魔符"), ("wand", "法杖"),
    ("w1", "單手|長矛|匕首|鏈錘|^爪"), ("sceptre", "權杖"), ("trap", "陷阱"),
    ("amulet", "項"), ("jewel", "珠寶"), ("charm", "護符"), ("relic", "聖物"), ("tablet", "碑牌"),
]
# Fallback when the type word itself was not recognized: the base name. English too, some names show in English.
BASES = [
    ("belt", "腰帶|Belt"), ("ring", "戒指|Rin"), ("amulet", "項鍊|護身符|Amulet"), ("charm", "護符|Charm"),
    ("quiver", "箭袋|月刂|.uiver"), ("focus", "法器|Focus"), ("shield", "盾|Shi?eld|Targe|Buckler"),
    ("gloves", "手套|護手|Gaunt|Mitts|Glove|Cuffs|Bracers|Wraps"),
    ("boots", "靴|脛甲|鞋|Boots|Greaves|Sabatons|Sandals|Shoes|Leggings"),
    ("helmet", "盔|冠|帽|之面|頭飾|面具|Helm|Greathelm|CommanderGreat|Crown|Visor|Mask|Cap|Tiara|Circlet"),
    ("w2", "細杖|大劍|巨劍|巨斧|巨錘|Quarterstaff|Greatsword|Greataxe|Montante|Claymore"), ("staff", "長杖|Staff"), ("wand", "法杖|Wand"), ("sceptre", "權杖|Sceptre"),
    ("xbow", "十字弓|Crossbow"), ("bow", "弓|Bow"), ("trap", "陷阱$|Trap$|TraD$"),
    ("chest", "胸甲|外套|長袍|隱袍|背心|鎧甲$|Cuirass|Vest|Coat|Robe|Garb|Mail|Armour|Jacket|Mantle"),
]
SLOT_TW = dict(ring="戒指", amulet="項鍊", belt="腰帶", gloves="手套", boots="鞋子", helmet="頭盔",
               chest="胸甲", shield="盾", focus="法器", quiver="箭袋", w2="雙手武器", w1="單手武器",
               bow="弓", xbow="十字弓", wand="法杖", staff="長杖", sceptre="權杖", trap="陷阱")

# stat name -> patterns on cleaned text
STATS = {
    "life": r"(\d+)(?:點)?最大生命", "lifepc": r"(\d+)%最大生命",
    "fire": r"(\d+)%火焰抗性", "cold": r"(\d+)%冰冷抗性", "light": r"(\d+)%閃電抗性",
    "chaos": r"(\d+)%混沌抗性", "allres": r"(\d+)%全元素抗性",
    "str": r"(\d+)點?力量", "arline": r"^\+?(\d+)(?:點)?護甲值$", "reg": r"^\+?(\d+)(?:\.\d+)?每秒生命回復", "allattr": r"(\d+)點?全(?:部)?(?:能力值|屬性)",
    "ms": r"(\d+)%移動速度", "rar": r"(\d+)%(?:找到的)?物品稀有度",
    "melee": r"近戰技能的?等級\+?(\d)|\+?(\d)(?:點)?全部近戰技能",
    "spell": r"法術技能的?等級\+?(\d)|\+?(\d)(?:點)?全部法術技能",
    "minion": r"召喚物技能的?等級\+?(\d)|\+?(\d)(?:點)?全部召喚物技能",
    "proj": r"投射物技能的?等級\+?(\d)|\+?(\d)(?:點)?全部投射物技能",
    "atk": r"\+?(\d)(?:點)?全部攻擊技能", "traplv": r"\+?(\d)(?:點)?全部陷阱技能",
    "spirit": r"\+?(\d+)(?:點)?精魂", "aspd": r"(\d+)%攻擊速度", "cspd": r"(\d+)%施法速度",
    "cdmg": r"(\d+)%(?:攻擊傷害)?的?暴擊傷害加成", "crit": r"(\d+)%(?:攻擊)?暴擊率",
    "bowdmg": r"(\d+)%弓技能的?傷害", "arrow": r"弓攻擊.*?(\d+)%.*額外投射物", "acc": r"\+?(\d+)(?:點)?命中值", "pspd": r"(\d+)%投射物速度",
    "spp": r"(\d+)%精魂", "physpc": r"(\d+)%物理傷害$",
    "sdmg": r"(\d+)%(?:更多)?的?法術傷害(?!加成)",
}
SHOW = dict(life="生命", rlife="生命", fire="火抗", cold="冰抗", light="电抗", str="力量", arline="护甲词条", reg="每秒回血", ele="元素抗性合计", chaos="混沌抗性", rar="稀有度", ms="移速", melee="近战技能等级",
            spell="法术技能等级", minion="召唤物技能等级", proj="投射物技能等级", atk="攻击技能等级", traplv="陷阱技能等级", spirit="精魂", aspd="攻速",
            cspd="施法速度", cdmg="暴击伤害", crit="暴击率", lifepc="生命%", pdps="物理秒伤", physpc="物理伤害%", dps="总秒伤",
            es="能量护盾", ar="护甲", ev="闪避", sdmg="法术伤害", pre="空前缀",
            bowdmg="弓技能伤害", arrow="额外箭矢几率", acc="命中值", pspd="投射物速度", spp="精魂%", ally="盟友伤害",
            fphys="附加物理伤害", ffire="附加火焰伤害", fcold="附加冰冷伤害", flight="附加闪电伤害")
PCT = {"fire", "cold", "light", "bowdmg", "arrow", "pspd", "spp", "ally", "rar", "ms", "aspd", "cspd", "cdmg", "crit", "ele", "chaos", "lifepc", "physpc", "sdmg"}


def clean(t):
    t = t.replace(" ", "").replace("％", "%").replace("，", ",").replace("．", ".").replace("·", ".")
    t = t.replace("（", "(").replace("）", ")").replace("：", ":").replace("巧", "15").replace("彐", "-1")
    t = t.replace("物些", "物理").replace("氵咸少", "減少").replace("滅少", "減少").replace("葡颟", "").replace("忄圣", "怪")
    t = re.sub(r"(?<=\d)佣", "00", t)
    t = re.sub(r"[錸録鐮鏈鍊]", "鍊", t) if "項" in t else t
    t = re.sub(r"[Ll](?=\d)", "1.", t)
    return t


def strip_ranges(t):
    """'+39(36-40)%閃電抗性' -> '+39%閃電抗性'; a value outside its own range is a misread, use the low end."""
    def fix(m):
        val, inside = m.group(1), m.group(2)
        n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", inside)]
        try:
            if len(n) == 2 and n[0] <= n[1] and not n[0] <= float(val) <= n[1]:
                return f"{n[0]:g}"
        except ValueError:
            pass
        return val
    t = re.sub(r"(\d+(?:\.\d+)?)\(([^()%]*)\)?", fix, t)
    return re.sub(r"\([^()]*\)", "", t)


CLASS = re.compile(r"^(匕首|法杖|[單雙]手[劍斧錘鎚]|權杖|陷阱|長矛|[鏈鍊連]錘|弓|長杖|細杖|十字弓|魔符|項.|戒指|腰帶|手套|鞋子|長靴|胸甲|頭[部盔飾]|"
                   r"箭袋|月刂.?|(?:生命|魔力)藥劑|[輕圓塔]盾|紋章盾|盾牌?|法器|珠寶|護符|聖物|碑牌):?$")
FIRST = re.compile(r"^(怪物等.{0,2}:?\d\d|可用?的復?活?.?:\d|護甲值|閃避值|能量護盾|格擋|物理傷害|暴擊率|需求)")


def join_rows(L):
    """'護甲值:' and '171' can come back as two pieces of one row; put them together."""
    out = []
    for l in sorted(L, key=lambda l: (l[0], l[1])):
        for i, o in enumerate(out):
            hh = max(14, min(o[3] - o[1], l[3] - l[1]))
            if abs((o[1] + o[3]) - (l[1] + l[3])) / 2 < hh * .45 and -hh * .3 < l[0] - o[2] < hh * .9:
                out[i] = (o[0], min(o[1], l[1]), max(o[2], l[2]), max(o[3], l[3]), o[4] + l[4])
                break
        else:
            out.append(l)
    return out


def find_heads(L):
    """The line under the item's name. With details shown it holds the item level; without, only the item type."""
    heads = [l for l in L if re.search(r"[物品]*品等[級级]:?(\d+)", l[4])]
    for pat in (CLASS, FIRST):
        if heads:
            break
        for l in sorted((l for l in L if pat.search(l[4])), key=lambda l: l[1]):
            hh, cx = max(14, l[3] - l[1]), (l[0] + l[2]) / 2
            named = any(l[1] - hh * 5 < o[1] < l[1] - hh * .6 and abs((o[0] + o[2]) / 2 - cx) < hh * 2.6 for o in L)
            if named and not any(abs((h[0] + h[2]) / 2 - cx) < hh * 6 for h in heads):
                heads.append(l)
    return heads


def find_items(lines):
    """lines: [x0, y0, x1, y1, text]. Returns one dict per tooltip on screen."""
    L = join_rows([(x0, y0, x1, y1, clean(t)) for x0, y0, x1, y1, t in lines])
    heads = find_heads(L)
    items = []
    for h in heads:
        cx, hh = (h[0] + h[2]) / 2, max(14, h[3] - h[1])
        if re.match(r"[物品]*品等", h[4]):  # the type word in front of it was missed, so this line's middle is too far right
            mid = sorted((l[0] + l[2]) / 2 for l in L if h[1] < l[1] < h[1] + hh * 14 and abs((l[0] + l[2]) / 2 - cx) < hh * 4)
            cx = mid[len(mid) // 2] if len(mid) > 2 else cx
        nxt = [o[1] for o in heads if o is not h and o[1] > h[1] and abs((o[0] + o[2]) / 2 - cx) < hh * 6]
        end = min(nxt) - hh * 3 if nxt else 1e9
        col = sorted((l for l in L if abs((l[0] + l[2]) / 2 - cx) < hh * 2.6), key=lambda l: l[1])
        lv = re.search(r"等[級级]:?(\d+)", h[4]) if "品等" in h[4] else None
        body = [l for l in col if (h[1] < l[1] or l is h and FIRST.search(l[4])) and l[1] < end]
        stop = next((l[1] for l in body if re.search(r"裝備[XY]?|販售|檢視|售價|倉庫", l[4]) and "已裝備" not in l[4]), end)
        worn = any("已裝備" in l[4] or "取消裝備" in l[4] for l in body)
        body = [l for l in body if l[1] < stop]
        cant = [l for l in col if "無法使用" in l[4] and h[1] - hh * 2.6 < l[1] < h[1]]  # a red line under the name
        up = min((l[1] for l in cant), default=h[1])
        name = [l for l in col if up - hh * 4.2 < l[1] < up - hh * .6]
        cls = re.split(r"[物品]*品等", h[4])[0].strip(":,.")
        plain = bool(FIRST.search(h[4]))  # the type line was missed, this is the next line, so it can't name the type
        slot = None if plain else next((s for s, p in SLOTS if cls and re.search(p, cls)), None)
        if slot is None:  # the base is the last name line; a rare's own name comes before it
            slot = base_slot([n[4] for n in name]) or next((s for n in reversed(name) for s, p in BASES if re.search(p, n[4])), None)
        uniq = unique_of([n[4] for n in name])
        if uniq and uniq["sure"] and uniq["slot"]:
            slot = uniq["slot"]
        way = read_way([n[4] for n in name], body)
        if way:
            slot, uniq = "waystone", None
        if plain and slot is None:
            continue  # a character sheet also has such lines
        items.append(dict(slot=slot, uniq=uniq, way=way, ilvl=int(lv[1]) if lv else None, worn=worn, head=h, h=hh, cx=cx,
                          name=[l[4] for l in name], name_box=name, body=body,
                          affix=count_affixes(L, body, h, hh, cx, stop), **read_stats(body)))
    return items


WAY = dict(mr="怪物稀有度", eff="怪物效能", iir="物品稀有度", pack="怪群大小", drop="換界石掉落機率")
WAY_SHOW = dict(WAY, drop="掉落机率")
WAY_NAME = re.compile(r"[換换]界石|Wa.[a-z]?t[o0]n.", re.I)


def read_way(name, body):
    """The totals at the top of a waystone. -> dict(tier, mr, eff, iir, pack, drop) or None if it is something else"""
    if not any(WAY_NAME.search(n) for n in name):
        return None
    out = {}
    m = re.search(r"(?:[階阶][級级]|T[il1]er)\D{0,2}(\d{1,2})", "".join(name).replace("匀", "5)"), re.I)
    out["tier"] = int(m[1]) if m else None
    for l in body:
        m = re.match(r"(\D{2,8}?)[:;.]*\+?(\d{1,4})%?$", l[4])
        if not m:
            continue
        v = int(m[2])
        if re.match("怪物等", m[1]):  # tier 1 is area level 65
            if out["tier"] is None and 65 <= v <= 80:
                out["tier"] = v - 64
            continue
        fit = sorted(((alike(m[1].strip(":;.+"), z), k) for k, z in WAY.items()), reverse=True)
        if fit[0][0] >= .5 and fit[0][0] - fit[1][0] >= .1 and fit[0][1] not in out:
            out[fit[0][1]] = v // 10 if v > 200 else v  # the percent sign was read as a digit
    return out


def judge_way(it):
    """Waystones sell by the totals at the top, not by single modifiers. Prices are for tier 15."""
    R, w = rules()["way"], it["way"]
    if w["tier"] != 15:
        return dict(level="info", title="只有 15 阶门票有价格", lines=[f"这张是 {w['tier']} 阶" if w["tier"] else "没认出是几阶，再按一次试试"])
    if it.get("rarity") in ("normal", "magic") and not any(w.get(k, 0) > 45 for k in ("mr", "eff", "iir", "pack")):
        ex = R[it["rarity"]]
        return dict(level=level(ex), title=("白图" if it["rarity"] == "normal" else "蓝图") + f"，约 {money(ex)}",
                    lines=["空白的直接卖，不用先洗词条"] if it["rarity"] == "normal" else ["挂 4–5 e，鉴没鉴定都一样；挂 10 e 的卖不动"])
    if it.get("unid"):
        return dict(level="info", title="先鉴定", lines=[f"不鉴定约 {money(R['unid'])}，鉴定出怪物稀有度 70% 以上约 {money(R['jackpot'])}"])
    if not any(k in w for k in WAY):
        return dict(level="info", title="没读到数值", lines=["没鉴定的先鉴定，鉴定过的再按一次"])
    hits = [r for r in R["rules"] if all(w.get(k, 0) >= v for k, v in r["min"].items())]
    rest = "、".join(f"{WAY_SHOW[k]} {w[k]}%" for k in WAY if k in w)
    if not hits:
        return dict(level="junk", title=f"普通门票，约 {money(R['plain'])}", lines=[rest])
    best = max(hits, key=lambda r: r["ex"])
    lv = level(best["ex"])
    title = {"gold": "值钱！", "green": "能卖，", "small": "小钱，"}.get(lv, "普通门票，") + f"约 {money(best['ex'])}" + (" 起" if lv != "junk" else "")
    return dict(level=lv, title=title, lines=["靠：" + "、".join(f"{WAY_SHOW[k]} {w[k]}%" for k in best["min"]), "全部：" + rest])


def count_affixes(L, body, head, hh, cx, stop):
    lab = lambda p: next((l for l in sorted(L, key=lambda l: l[1]) if re.search(p, l[4]) and len(l[4]) <= 4
                          and head[1] < l[1] < stop and 0 < cx - l[2] < hh * 22), None)
    pre, suf = lab("前綴|前$|刖綴"), lab("後綴")
    if not suf:
        return None  # the suffix label was not read, so prefixes and suffixes can't be told apart
    rows = [l[1] for l in body if re.search(r"\d", l[4])]
    def run(ys):
        out, last = [], suf[1]
        for y in ys:
            if abs(y - last) > hh * 1.85:
                break
            out.append(y); last = y
        return out
    below = run([y for y in rows if y >= suf[1] - hh * .7])
    above = run(sorted((y for y in rows if y < suf[1] - hh * .7 and (not pre or y >= pre[1] - hh * .7)), reverse=True))
    return [len(above), len(below)]


def pairs(t):
    """'34到48,13到18' -> [34, 48, 13, 18]. The comma is easy to miss: '34到4813到18' has to be cut where the numbers fit."""
    out = []
    for part in re.split(r"[,、.;]+", t):
        n = re.split(r"[到至]+", part)
        out.append(int(n[0]))
        for i, x in enumerate(n[1:-1], 1):
            nxt = int(n[i + 1][:-1] or 0) if i + 1 < len(n) - 1 else int(n[i + 1])
            cuts = [(int(x[:k]), int(x[k:])) for k in range(1, len(x)) if x[k] != "0"]
            fit = [(a / max(out[-1], 1) * nxt / b, a, b) for a, b in cuts if a >= out[-1] and b <= max(nxt, 1)]
            out += min(fit)[1:] if fit else (int(x),)
        if len(n) > 1:
            out.append(int(n[-1]))
    return out


def read_stats(body):
    st, mods = {}, []
    dmg = aps = None
    other = 0
    for l in body:
        t = strip_ranges(l[4])
        m = re.search(r"物理傷害:(\d+)[到至](\d+)", t)
        if m:
            dmg = (int(m[1]) + int(m[2])) / 2; continue
        m = re.search(r"(?:火焰|冰冷|閃電|混沌|元素)傷害:(\d+(?:[到至,、.;]+\d+)+)", t)
        if m:
            other += sum(pairs(m[1])) / 2; continue
        m = re.search(r"^(護甲值|閃避值|能量護盾):(\d[\d,]*)", t)
        if m:
            st[{"護甲值": "ar", "閃避值": "ev", "能量護盾": "es"}[m[1]]] = int(m[2].replace(",", "")); continue
        m = re.search(r"攻擊次數:?(\d+(?:\.\d+)?)", t)
        if m:
            aps = float(m[1]); continue
        if re.search(r"需求|等級\d+[,力敏智]|護甲值:|閃避值:|能量護盾:|:\d", t):
            continue
        mods.append(t)
        m = re.search(r"攻擊附加(\d+)[至到](\d+)[^\d]{0,4}?(物理|火焰|冰冷|閃電)", t)
        if m:  # the trade site compares the average of the two numbers
            k = {"物理": "fphys", "火焰": "ffire", "冰冷": "fcold", "閃電": "flight"}[m[3]]
            st[k] = st.get(k, 0) + (int(m[1]) + int(m[2])) / 2
            continue
        m = re.search(r"(\d+)%(?:處於你存在範圍中的)?友方所?造成的傷害", t)
        if m:
            st["ally"] = int(m[1])
        if re.search(r"召喚物(?!技能)|盟友|友方|奉獻|最大全元素", t):
            continue
        for k, p in STATS.items():
            m = re.search(p, t)
            if m:
                st[k] = st.get(k, 0) + int(next(g for g in m.groups() if g))
    if dmg and aps and aps < 4:
        st["pdps"] = round(dmg * aps)
    if (dmg or other) and aps and aps < 4:
        st["dps"] = round(((dmg or 0) + other) * aps)
        if st["dps"] > 2500:  # no weapon gets there, so a number was misread
            del st["dps"]
    ele = sum(st.get(k, 0) for k in ("fire", "cold", "light")) + 3 * st.get("allres", 0)
    if ele:
        st["ele"] = ele
    text = "".join(l[4] for l in body)
    return dict(stats=st, mods=mods, weapon=bool(dmg or aps), unid="未鑑定" in text or "未鑒定" in text,
                corrupted=bool(re.search("已[汙污汗]染", text)))


_bases = None


def base_slot(name):
    """The type of an item from its base name, looked up in the list of all base items; a misread letter or two is fine."""
    global _bases
    if _bases is None:
        with open(os.path.join(HERE, "bases.json"), encoding="utf-8") as f:
            _bases = [(bare(n), s) for en, zh, s in json.load(f) for n in (en, zh)]
    for n in reversed(name):  # the base is the last name line
        k = bare(n)
        if len(k) < 3:
            continue
        near = {}
        for b, s in _bases:
            if abs(len(b) - len(k)) <= 2:
                near[s] = max(near.get(s, 0), alike(k, b))
        top = sorted(near.items(), key=lambda x: -x[1])[:2]
        zh = not k.isascii()  # one wrong letter weighs more in a short Chinese name
        if top and top[0][1] >= (.66 if zh else .8) and (len(top) < 2 or top[0][1] - top[1][1] >= (.08 if zh and top[0][1] < 1 else .04)):
            return top[0][0]
    return None


_uniques = None


def uniques():
    global _uniques
    if _uniques is None:
        with open(os.path.join(HERE, "uniques.json"), encoding="utf-8") as f:
            _uniques = json.load(f)["items"]
        for u in _uniques:
            u["k"] = [(bare(u["en"]), [bare(b) for b in u["base"]]), (bare(u["zh"]), [bare(u["base_zh"])])]
    return _uniques


def bare(t):
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", t.lower().replace("ö", "o").replace("é", "e"))


def alike(a, b):
    if a == b:
        return 1.0
    m = SequenceMatcher(None, a, b, autojunk=False)
    return m.ratio() if m.quick_ratio() > .4 else 0.0


def unique_of(name):
    """Looks the name lines up in the list of all uniques; a few misread letters are fine.
    -> dict(u, ver, sure, slot) or None. ver: plain / forged / mastered, or None when it is a rune version but unclear which."""
    rows = [bare(n) for n in name if bare(n)]
    if not rows:
        return None
    ver, base = "plain", rows[-1]
    m = re.match(r"rune(forg|mast)[a-z]*?(?:ed|cd)|符(.)", base)
    if m:
        ver = {"forg": "forged", "mast": "mastered", "鍛": "forged", "煉": "mastered", "鍊": "mastered"}.get(m[1] or m[2])
        base = base[m.end():]
    found = []
    for u in uniques():
        for nm, bases in u["k"]:
            b = max((alike(base, x) for x in bases), default=0) if len(rows) > 1 else 0
            n = max(alike(r, nm) for r in (rows[:-1] or rows))
            if len(rows) == 1:  # both lines came back as one
                n = max([n] + [alike(base, nm + x) for x in bases])
            if n >= .5:
                found.append((n + b, n, b, u))
    if not found:
        return None
    best = max(found, key=lambda f: f[0])
    lead = best[0] - max((f[0] for f in found if f[3] is not best[3]), default=0)
    n, b = best[1:3]
    clear = n >= .8 and (b >= .5 or n >= .9) or b >= .8
    if n < .95 and lead < .05 or not clear and not (n + b >= 1.1 and lead >= .3):
        return None  # two uniques fit equally well, or nothing fits well enough
    return dict(u=best[3], ver=ver, sure=best[1] >= .8 and best[2] >= .8, slot=best[3]["slot"])


def judge_unique(it):
    """Uniques are priced by name; the rolls hardly matter below a few exalted."""
    R, hit = rules(), it.get("uniq")
    if not hit or it.get("unid"):  # only the base is known: say what it could be
        head = "先鉴定" if it.get("unid") else "传奇，没认出名字"
        rows = [bare(n) for n in it["name"]]
        can = [u for u in uniques() if u["ex"].get("plain") and any(alike(r, b) >= .85 for r in rows for _, bs in u["k"] for b in bs)]
        can.sort(key=lambda u: -u["ex"]["plain"])
        if not can:
            return dict(level="info", title=head, lines=["没鉴定看不到名字" if it.get("unid") else "再按一次试试；还不行就用易刷查"])
        top = can[0]["ex"]["plain"]
        if level(top) == "junk":
            return dict(level="junk", title="扔", lines=[f"这种底子的传奇最贵也就 {money(top)}"])
        return dict(level="info", title=head, lines=["这种底子可能是：" + "；".join(f"{u['zh']} 约 {money(u['ex']['plain'])}".replace("约 不到", "不到") for u in can[:3])])
    u, ver = hit["u"], hit["ver"]
    ex = u["ex"].get(ver) if ver else min((v for k, v in u["ex"].items() if k != "plain"), default=None)
    who = f"{u['zh']}（{u['en']}）" + {"forged": " 符鍛版", "mastered": " 符煉版", None: " 符文版"}.get(ver, "")
    if ex is None:
        return dict(level="info", title="先别扔，去查价", lines=[who, "在卖的太少，没有价格数据"])
    out, lv = [who], level(ex)
    if u["n"].get(ver, 99) < 10:
        out.append(f"在卖的只有 {u['n'][ver]} 件，价格不准，卖之前查一下")
    elif lv == "gold":
        out.append("词条数值高的更贵，卖之前查一下")
    if it.get("corrupted"):
        out.append("已污染，价格可能不同")
    title = {"gold": "值钱！", "green": "能卖，", "small": "小钱，"}.get(lv, "扔，") + f"约 {money(ex)}".replace("约 不到", "不到")
    return dict(level=lv, title=title, lines=out)


_jewels = None


def jewels():
    """jewels.json: every jewel modifier line in Chinese, plus what single lines and pairs of lines sell for."""
    global _jewels
    if _jewels is None:
        with open(os.path.join(HERE, "jewels.json"), encoding="utf-8") as f:
            _jewels = json.load(f)
        for m in _jewels["mods"]:
            m["k"] = words(m["zh"])
    return _jewels


def words(t):
    return re.sub(r"[^\u4e00-\u9fff]", "", re.sub(r"\([^)]*\)", "", t))


def jewel_mods(lines):
    """-> [(modifier, its number)]. Each line is compared with the full list of jewel modifiers, so a missing letter is fine."""
    out = []
    for t in lines:
        k = words(t)
        if len(k) < 3 or re.search("天[賦財].*插槽|以產?生", k):
            continue
        near = sorted(((alike(k, m["k"]), i) for i, m in enumerate(jewels()["mods"])), reverse=True)[:2]
        if len(near) < 2:
            return []
        r, i = near[0]
        if r < .72 or r < .95 and r - near[1][0] < .02:
            continue
        n = re.search(r"\d+(?:\.\d+)?", t)
        m = jewels()["mods"][i]
        if all(m is not o[0] for o in out):
            out.append((m, float(n[0]) if n else 1.0))
    return out


def judge_jewel(it):
    J = jewels()
    if re.search("Time-?Lost|時迭", "".join(it["name"])):
        return dict(level="info", title="这种珠宝不支持", lines=["時迭珠宝的词条另算，用易刷查"])
    got = jewel_mods(it["mods"])
    if not got:
        return dict(level="info", title="没认出珠宝词条", lines=["再按一次试试"])
    val = {m["id"]: v for m, v in got}
    name = {m["id"]: m["show"] for m, _ in got}
    hits = [(r["ex"], r) for r in J["rules"] if all(val.get(i, -1) >= lo for i, lo in r["need"].items())]
    if not hits:
        return dict(level="junk", title="扔", lines=["这些词条都不值钱：" + "、".join(name.values())])
    ex, r = max(hits, key=lambda h: (h[0], -len(h[1]["need"])))
    lv = level(ex)
    word = "搭配" if len(r["need"]) > 1 else "单条"
    out = [f"靠{word}：" + " + ".join(f"{name[i]} {val[i]:g}" for i in r["need"])]
    title = {"gold": "值钱！先查价", "green": "能卖", "small": "小钱"}.get(lv, "扔") + f"，约 {money(ex)}".replace("约 不到", "不到") + (" 起" if lv != "junk" else "")
    more = {i for e, h in hits if e >= rules()["small_from"] for i in h["need"]}
    if len(more) > len(r["need"]):  # several good lines at once sell for more than the best pair alone
        out.append("还有别的值钱词条：" + "、".join(name[i] for i in more if i not in r["need"]) + "，实际可能更高，卖前查一下")
    if it.get("corrupted"):
        out.append("已污染，不能再改，价格通常更低")
    return dict(level=lv, title=title, lines=out)


_rules = None


def rules():
    global _rules
    if _rules is None:
        with open(os.path.join(HERE, "rules.json"), encoding="utf-8") as f:
            _rules = json.load(f)
    return _rules


def money(ex):
    R = rules()
    if ex >= R["div"] * .75:
        return f"{ex / R['div']:.1f}".rstrip("0").rstrip(".") + " 神圣"
    if ex >= R["chaos"] * 1.5:
        return f"{ex / R['chaos']:.0f} 混沌"
    if ex < .95:
        return "不到 1 e"
    return f"{ex:.0f} e"


def judge(it):
    """-> dict(level, title, lines). level: gold / green / small / junk / info"""
    R, s, slot = rules(), it["stats"], it["slot"]
    if slot == "waystone":
        return judge_way(it)
    if it.get("rarity") == "unique" or it.get("uniq") and it["uniq"]["sure"]:
        return judge_unique(it)
    if it.get("unid"):
        return dict(level="info", title="先鉴定", lines=["没鉴定看不到词条"])
    if it.get("rarity") == "normal":
        name = "".join(it["name"])
        known = [b for b in R["white"] if re.search(b["name"], name) and s.get("spirit", 0) >= b.get("spirit", 0)]
        for b in known:
            if b.get("ilvl", 0) <= (it["ilvl"] or 0):
                more = [f"按住 Alt 才看得到物品等级，{x['ilvl']} 以上约 {money(x['ex'])}" for x in known
                        if it["ilvl"] is None and x.get("ilvl") and x["ex"] > b["ex"]][:1]
                return dict(level=level(b["ex"]), title=f"白底材，约 {money(b['ex'])}", lines=([b["note"]] if b.get("note") else []) + more)
        if known and it["ilvl"] is None:
            b = known[0]
            return dict(level="info", title="要看物品等级", lines=[f"按住 Alt 再按一次，{b['ilvl']} 以上约 {money(b['ex'])}"])
        return dict(level="junk", title="扔", lines=["不在值钱的白底材名单里"])
    if not it["mods"]:
        return dict(level="info", title="没读到词条", lines=["再按一次试试"])
    if slot is None:
        return judge_any(it)
    if slot == "jewel":
        return judge_jewel(it)
    if slot in ("charm", "relic", "tablet"):
        return dict(level="info", title="这类暂不支持", lines=["目前看武器、防具、首饰、珠宝和传奇"])
    v = dict(s)
    v["life"] = s.get("life", 0) + 2 * s.get("str", 0) if R.get("str_counts") else s.get("life", 0)
    v["rlife"] = s.get("life", 0)  # the life line itself, for rules that ask for strength separately
    a = it.get("affix")
    if a and max(a) <= 3:
        v["pre"] = 3 - a[0]
    rar = "magic" if it.get("rarity") == "magic" else "rare"
    if rar == "rare" and not any(slot in r["slot"].split("|") for r in R["rare"]):
        return dict(level="info", title="这个部位没有价格数据", lines=["用易刷查一下"])
    best = None
    for r in R[rar]:
        if slot in r["slot"].split("|") and all(v.get(k, 0) >= m for k, m in r["min"].items()):
            if best is None or r["ex"] > best["ex"]:
                best = r
    out = []
    if best:
        ex, hit = best["ex"], "、".join(f"{SHOW[k]} {v[k]:g}{'%' if k in PCT else ''}" + ("（含力量）" if k == "life" and v["life"] > s.get("life", 0) else "") for k in best["min"])
        lv = level(ex)
        title = {"gold": "值钱！先查价", "green": "能卖", "small": "小钱"}.get(lv, "扔")
        title += f"，约 {money(ex)}" + (" 起" if lv != "junk" else "")
        out.append("靠：" + hit)
    else:
        lv, title = "junk", "扔"
        miss = near(R[rar], slot, v)
        out.append(miss or "没有值钱的词条组合")
    if a and rar == "rare" and max(a) <= 3:
        out.append(f"空前缀 {3 - a[0]}，空后缀 {3 - a[1]}")
    if "pre" not in v and not it.get("corrupted"):  # empty slots only show with Alt held
        ifempty = [r for r in R[rar] if slot in r["slot"].split("|") and "pre" in r["min"] and r["ex"] > (best["ex"] if best else 0)
                   and all(v.get(k, 0) >= m for k, m in r["min"].items() if k != "pre")]
        if ifempty:
            r = max(ifempty, key=lambda r: r["ex"])
            out.append(f"按住 Alt 再按一次：空 {r['min']['pre']} 个前缀的话约 {money(r['ex'])}")
    if it.get("corrupted"):
        out.append("已污染，不能再改，价格通常更低")
    return dict(level=lv, title=title, lines=out)


def judge_any(it):
    """The type was not recognized: try every type it can be. Worthless as all of them is still a clear answer."""
    s, order = it["stats"], ["gold", "green", "small", "junk"]
    can = ("bow", "xbow", "w2", "w1") if "pdps" in s or "dps" in s or it.get("weapon") else \
        ("chest", "helmet", "gloves", "boots", "shield", "focus") if {"ar", "ev", "es"} & set(s) else ()
    if not can:  # may not be gear at all, such as a waystone
        return dict(level="info", title="没认出部位", lines=["再按一次试试"])
    got = [(k, judge(dict(it, slot=k))) for k in can]
    got = [(k, v) for k, v in got if v["level"] in order]
    k, v = min(got, key=lambda g: order.index(g[1]["level"]))
    if v["level"] == "junk":
        return dict(level="junk", title="扔", lines=["部位没认出来，但哪个部位都不值钱"])
    return dict(level="info", title="没认出部位", lines=["再按一次试试；还不行就用易刷查", f"如果是{SLOT_TW[k]}，约 {v['title'].split('约 ')[-1]}"])


def level(ex):
    R = rules()
    return "gold" if ex >= R["gold_from"] else "green" if ex >= R["green_from"] else "small" if ex >= R["small_from"] else "junk"


def near(rs, slot, v):
    """Names the worthwhile combination it only just misses, if there is one."""
    best = None
    for r in rs:
        if slot not in r["slot"].split("|") or r["ex"] < rules()["green_from"]:
            continue
        got = [min(1, v.get(k, 0) / m) for k, m in r["min"].items()]
        if v.get("ms", 0) < r["min"].get("ms", 0):
            continue  # speed comes in fixed steps, so 30% is not "nearly 35%"
        if min(got) >= .8 and (best is None or sum(got) / len(got) > best[0]):  # every stat has to be close
            best = (sum(got) / len(got), r)
    if best:
        r = best[1]
        lack = [f"{SHOW[k]}要 {m}{'%' if k in PCT else ''}，它只有 {v.get(k, 0)}{'%' if k in PCT else ''}" for k, m in r["min"].items() if v.get(k, 0) < m]
        return f"差一点：{'；'.join(lack)}（够了约 {money(r['ex'])}）"
    return None
