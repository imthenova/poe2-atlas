"""Write LINKS.md: ready-made trade searches for the jewels in README.md. Run: python make_links.py"""
import base64
import gzip
import json
from pathlib import Path

LEAGUE = 'Conquerors%20of%20Wraeclast'
STAT = {
    'rare': '1852872083', 'attack': '2843214518', 'aspd': '681332047', 'crit': '3556824919', 'move': '2250533757',
    'bow': '4188894176', 'staff': '4045894391', 'suffix_effect': '2475221757',
    'spell': '2974417149', 'ele': '3141070085', 'cast': '2891184298', 'es': '2482852589',
    'minion_dmg': '1589917703', 'minion_speed': '3091578504', 'minion_crit': '1854213750',
    'rage': '1181501418', 'aoe': '280731498', 'phys': '1310194496',
}
NO_FREE_SUFFIX = {'id': 'pseudo.pseudo_number_of_empty_suffix_mods', 'value': {'min': 1}}
NO_FREE_PREFIX = {'id': 'pseudo.pseudo_number_of_empty_prefix_mods', 'value': {'min': 1}}


def stat(name, low=None, exact=False):
    f = {'id': 'explicit.stat_' + STAT.get(name, name)}
    if low is not None:
        f['value'] = {'min': low, 'max': low} if exact else {'min': low}
    return f


def link(jewel, need=(), any_of=(), without=(), damage_sum=None, exact=False):
    """need / any_of: {mod: minimum}; without: filters to exclude; damage_sum: minimum of rare + attack damage."""
    groups = [{'type': 'and', 'filters': [stat(k, v, exact) for k, v in dict(need).items()]}]
    if any_of:
        groups.append({'type': 'count', 'value': {'min': 1}, 'filters': [stat(k, v) for k, v in any_of.items()]})
    if without:
        groups.append({'type': 'not', 'filters': list(without)})
    if damage_sum:
        groups.append({'type': 'weight', 'value': {'min': damage_sum},
                       'filters': [dict(stat(k), value={'weight': 1}) for k in ('rare', 'attack')]})
    query = {'status': {'option': 'securable'}, 'type': jewel, 'stats': groups,
             'filters': {'misc_filters': {'filters': {'corrupted': {'option': 'false'}}}}}
    raw = gzip.compress(json.dumps(query, separators=(',', ':')).encode(), mtime=0)
    return f'https://www.pathofexile.com/trade2/search/poe2/{LEAGUE}/' + base64.urlsafe_b64encode(raw).decode().rstrip('=')


VALUABLE = [
    ('藍：召喚物攻速和施法速度 + 召喚物暴擊傷害 + 後綴效果', link('Sapphire', {'suffix_effect': 40, 'minion_speed': 3, 'minion_crit': 16})),
    ('藍：召喚物傷害 + 召喚物攻速和施法速度 + 召喚物暴擊傷害', link('Sapphire', {'minion_dmg': 10, 'minion_speed': 3, 'minion_crit': 16})),
    ('綠：稀有和傳奇傷害 + 攻擊傷害 + 攻速 + 暴擊傷害', link('Emerald', {'aspd': 2, 'crit': 12}, damage_sum=24)),
    ('綠：稀有和傳奇傷害 + 攻擊傷害 + 攻速 + 移動速度', link('Emerald', {'aspd': 2, 'move': 1}, damage_sum=22)),
    ('藍：召喚物攻速和施法速度 + 召喚物暴擊傷害，前綴不限', link('Sapphire', {'minion_speed': 3, 'minion_crit': 16})),
    ('紅：最大盛怒 +2 + 攻擊傷害 + 暴擊傷害', link('Ruby', {'crit': 12, 'rage': 2, 'attack': 10})),
    ('紅：最大盛怒 +2 + 範圍效果', link('Ruby', {'aoe': 5, 'rage': 2})),
    ('藍：法術傷害 + 元素傷害 + 施法速度 + 暴擊傷害', link('Sapphire', {'crit': 12, 'cast': 3, 'spell': 10, 'ele': 10})),
    ('綠：攻速 + 暴擊傷害 + 後綴效果', link('Emerald', {'suffix_effect': 40, 'aspd': 3, 'crit': 12})),
    ('綠：攻擊傷害 + 弓或細杖傷害 + 攻速 + 暴擊傷害', link('Emerald', {'aspd': 3, 'crit': 12, 'attack': 10}, {'bow': 10, 'staff': 10})),
]
BASES = [
    ('綠：稀有和傳奇傷害 + 攻擊傷害合計 28 以上，沒有攻速', link('Emerald', without=[NO_FREE_SUFFIX, stat('aspd')], damage_sum=28)),
    ('綠：同上，另外帶暴擊傷害 12 以上', link('Emerald', {'crit': 12}, without=[NO_FREE_SUFFIX, stat('aspd')], damage_sum=24)),
    ('藍：法術傷害 + 元素傷害 + 暴擊傷害，沒有施法速度', link('Sapphire', {'spell': 10, 'ele': 10, 'crit': 12}, without=[NO_FREE_SUFFIX, stat('cast')])),
    ('紅：最大盛怒 +2 + 暴擊傷害，另一條前綴是廢的', link('Ruby', {'crit': 12, 'rage': 2}, without=[NO_FREE_PREFIX, stat('attack'), stat('phys'), stat('1002362373')])),
]
# Seen on 2026-12-30: name, rare damage, attack damage, price, the two suffixes.
SEEN = [
    ('Loath Essence', 18, 12, '6 神聖', {'crit': 14, '821241191': 11}, '暴擊傷害 14，藥劑生命恢復 11'),
    ('Cataclysm Vessel', 18, 11, '1 神聖', {'3417757416': 6, '1836676211': 6}, '陷阱冷卻 6，藥劑充能 6'),
    ('Carrion Stone', 18, 11, '1 神聖', {'2401517567': 12, '3725547027': 13}, '幽影持續 12，幽影生命 13'),
    ('Plague Essence', 17, 11, '1 神聖', {'3544800472': 17, '3473929743': 16}, '元素異常門檻 17，釘身累積 16'),
    ('Entropy Shine', 17, 11, '1 神聖', {'1714971114': 10, '2594634307': 25}, '印記施法速度 10，印記持續 25'),
    ('Luminous Shine', 17, 11, '1 神聖', {'1389754388': 12, '2011656677': 7}, '護符持續 12，中毒持續 7'),
    ('Blight Bloom', 17, 11, '1 神聖', {'3741323227': 9, '2594634307': 21}, '藥劑持續 9，印記持續 21'),
    ('Glyph Scar', 18, 10, '1 神聖', {'2594634307': 21, '3725547027': 15}, '印記持續 21，幽影生命 15'),
    ('Blight Ruin', 18, 10, '1 神聖', {'2222186378': 9, '3192728503': 10}, '藥劑魔力恢復 9，十字弓裝填 10'),
    ('Oblivion Solace', 16, 12, '1 神聖', {'1772247089': 8, '1876670776': 5}, '異常機率 8，沙盤範圍 5'),
    ('Blight Desire', 16, 12, '1 神聖', {'1829102168': 9, '2401517567': 14}, '傷害異常持續 9，幽影持續 14'),
    ('Dusk Glisten', 18, 11, '2 神聖', {'3544800472': 15, '821241191': 12}, '元素異常門檻 15，藥劑生命恢復 12'),
]

if __name__ == '__main__':
    out = ['# 集市搜尋連結', '', '由 `make_links.py` 產生，不要手改。都只搜立即購買、未汙染的。', '',
           '**買底子前先看詞綴顏色：** 顏色比較淺的那條是工藝詞綴，代表已經用過，不能再砸。搜尋不會幫你排除。', '',
           '## 最值錢的幾類', '']
    out += [f'- [{n}]({u})' for n, u in VALUABLE]
    out += ['', '## 找底子', ''] + [f'- [{n}]({u})' for n, u in BASES]
    out += ['', '## 2026-12-30 看到的底子', '', '都確認過沒有工藝詞綴。可能已經賣掉。', '',
            '| 底子 | 稀有和傳奇 / 攻擊傷害 | 兩條後綴 | 掛價 |', '|---|---|---|---|']
    out += [f'| [{n}]({link("Emerald", {"rare": r, "attack": a, **s}, exact=True)}) | {r} / {a} | {t} | {p} |'
            for n, r, a, p, s, t in SEEN]
    Path(__file__).with_name('LINKS.md').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
