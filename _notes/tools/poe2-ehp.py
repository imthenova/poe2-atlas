"""Estimate PoB (PoE2) TotalEHP after swapping one item.

Reproduces PoB's default EHP model (src/Modules/CalcDefence.lua): one Pinnacle-boss hit
(enemy level 82) carrying 965 each of physical/fire/cold/lightning plus 386 chaos,
5% enemy crit for +30%, 3% elemental penetration, armour reduction A/(A + 10 * hit)
rounded to a whole %, resistances capped at 75. EHP = life * raw damage / damage taken.
K is a residual factor for what PoB counts that does not depend on gear; it is
calibrated so the current build reproduces PoB's TotalEHP.

Baseline: PoB of 2026-12-28 (level 93, Bramble Braid amulet). Update BASE after
every new PoB export, then edit CUR (the item being replaced) and CANDS.

    python poe2-ehp.py
"""
import math

D, DCH, CRIT, PEN = 965, 386, 1.015, 3

# --- current build, from the latest PoB export -------------------------------
BASE = dict(
    life=3154, armour=16969, ehp=19813,       # PoB Life / Armour / TotalEHP
    f=74, c=80, l=97, ch=62,                  # uncapped resistances (fire 74, cold +5, light +22 over)
    arm_to_ele=148,                           # % of armour applied vs elemental (boots 43 + tree)
    life_mult=1.20,                           # tree 20% increased life (amulet has no % life now)
    arm_mult=3.28,                            # tree 185% + amulet 43% increased armour
)

# --- item being replaced and the candidates ----------------------------------
# ar = item armour, life = flat life line, s = Strength (2 life each), xe = extra armour-to-elemental %
CUR = dict(name="Pain Shell (current body)", ar=2617, life=247, f=42, c=40, l=0, ch=0, s=0, xe=0)
CANDS = [
    dict(name="example: same armour, +20 chaos res", ar=2617, life=247, f=42, c=40, l=0, ch=20, s=0, xe=0),
]


def dr(a, d):
    return min(90, round(a / (a + 10 * d) * 100)) if a > 0 else 0


def ehp_raw(life, A, f, c, l, ch, x):
    dp = D * CRIT
    taken = dp * (1 - dr(A, dp) / 100)
    for r in (f, c, l):
        taken += dp * (1 - (min(r, 75) - PEN) / 100) * (1 - dr(A * x / 100, dp) / 100)
    taken += DCH * CRIT * (1 - min(ch, 75) / 100)
    return life * (4 * D + DCH) / taken


def phys_max_hit(life, A):
    return (10 * life + math.sqrt(100 * life * life + 40 * life * A)) / 20


b = BASE
K = b["ehp"] / ehp_raw(b["life"], b["armour"], b["f"], b["c"], b["l"], b["ch"], b["arm_to_ele"])
print(f"now: EHP {b['ehp']}, phys max hit {phys_max_hit(b['life'], b['armour']):.0f}, K={K:.3f}")
for n in CANDS:
    L = b["life"] + (n["life"] - CUR["life"] + 2 * (n["s"] - CUR["s"])) * b["life_mult"]
    A = b["armour"] + (n["ar"] - CUR["ar"]) * b["arm_mult"]
    r = {k: b[k] + n[k] - CUR[k] for k in ("f", "c", "l", "ch")}
    e = K * ehp_raw(L, A, r["f"], r["c"], r["l"], r["ch"], b["arm_to_ele"] + n["xe"])
    print(f"{n['name']}: EHP {e:.0f} ({e / b['ehp'] * 100 - 100:+.1f}%), life {L:.0f}, armour {A:.0f}, "
          f"phys max hit {phys_max_hit(L, A):.0f}, res {min(r['f'], 75)}/{min(r['c'], 75)}/"
          f"{min(r['l'], 75)}/{min(r['ch'], 75)}")
