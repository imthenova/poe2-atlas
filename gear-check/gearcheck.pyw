"""PoE2 gear check overlay. Offline.

One manual press = one look at the screen (GGG's overlay rule). It never sends input to the game,
never reads game memory or files, and only looks when Path of Exile 2 is the window in front.
"""
import colorsys
import ctypes
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from ctypes import wintypes

import cv2
import numpy as np

import judge
from locate import locate

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = "Path of Exile 2"
CFG = {"pad_button": "L3", "key": "F9", "seconds": 8, "keep_last_shot": True}
PAD = dict(L3=0x40, R3=0x80, LB=0x100, RB=0x200, BACK=0x20, START=0x10, UP=1, DOWN=2, LEFT=4, RIGHT=8)
COLORS = dict(gold=("#3a0d0d", "#ff5a4d"), green=("#0c2a16", "#4be08a"), small=("#13233a", "#7db7ff"),
              junk=("#1b1b1b", "#9a9a9a"), info=("#2a240c", "#e8cf6a"))
u32 = ctypes.windll.user32


def load_cfg():
    p = os.path.join(HERE, "settings.json")
    try:
        with open(p, encoding="utf-8") as f:
            CFG.update(json.load(f))
    except FileNotFoundError:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(CFG, f, ensure_ascii=False, indent=2)


class Reader:
    """Keeps one recognizer process open, so a look takes a fraction of a second."""

    def __init__(self):
        self.p = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERE, "ocr_host.ps1")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            encoding="utf-8", creationflags=0x08000000)
        self.ok = self.p.stdout.readline().strip().endswith("##READY")

    def read(self, img, line=60):
        """img: blue-green-red array. Returns [x0, y0, x1, y1, text] per line, in the array's pixels.

        line: anything bright and level for this many pixels is a rule or an underline, wider than any letter.
        Those are painted over first, because underlined words were often skipped."""
        b, g, r = cv2.split(np.ascontiguousarray(img[..., :3]))
        x = cv2.max(cv2.max(b, g), r)
        rule = cv2.morphologyEx((x > 95).astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, line), np.uint8))
        x[cv2.dilate(rule, np.ones((3, 1), np.uint8)) > 0] = 0
        x = cv2.cvtColor(255 - np.where(x < 95, 0, x).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        fd, path = tempfile.mkstemp(suffix=".bmp")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(cv2.imencode(".bmp", x)[1])
            self.p.stdin.write(path + "\n"); self.p.stdin.flush()
            out = []
            while True:
                l = self.p.stdout.readline()
                if not l:
                    raise RuntimeError("文字识别程序退出了，重开工具")
                l = l.rstrip("\r\n")
                if l == "##END":
                    return out
                a = l.split("\t")
                if len(a) == 5:
                    out.append([float(v) for v in a[:4]] + [a[4]])
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass


def rarity(img, it):
    """From the colour of the item's name: yellow, blue, orange or white."""
    votes = {}
    for x0, y0, x1, y1, _ in it["name_box"]:
        crop = img[max(0, int(y0)):int(y1) + 1:2, max(0, int(x0)):int(x1) + 1:2, :3]
        for b, g, r in crop.reshape(-1, 3).tolist():
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if v < .6 and not (s > .6 and v > .5):
                continue
            k = "normal" if s < .18 else "magic" if .55 < h < .75 else "rare" if .125 < h < .2 and v > .7 \
                else "unique" if h <= .11 else None
            if k:
                votes[k] = votes.get(k, 0) + 1
    if not votes:
        return None
    # letter edges are greyish on every item, so a real colour wins over white
    col = {k: n for k, n in votes.items() if k != "normal"}
    if col and max(col.values()) > .25 * sum(votes.values()):
        return max(col, key=col.get)
    return "normal"


def read_plate(img, reader, it, lines):
    """Reads the item's name plate by itself. -> all lines, with those of the plate replaced if that found any."""
    top, hh = it["head"][1], it["h"]
    x0, x1 = max(0, int(it["cx"] - hh * 9)), min(img.shape[1], int(it["cx"] + hh * 9))
    y0, y1 = max(0, int(top - hh * 4.4)), int(top - hh * .4)
    if y1 - y0 < hh or x1 - x0 < hh:
        return lines
    new = [[l[0] + x0, l[1] + y0, l[2] + x0, l[3] + y0, l[4]] for l in reader.read(img[y0:y1, x0:x1], round(60 * img.shape[0] / 2160))]
    if not new:
        return lines
    return [l for l in lines if not (y0 <= (l[1] + l[3]) / 2 <= y1 and x0 <= (l[0] + l[2]) / 2 <= x1)] + new


def items_in(img, reader, box=None, again=True):
    lines = reader.read(img[box[1]:box[3], box[0]:box[2]] if box else img, round(60 * img.shape[0] / 2160))
    if box:
        for l in lines:
            l[0] += box[0]; l[2] += box[0]; l[1] += box[1]; l[3] += box[1]
    items = judge.find_items(lines)
    for it in items:
        if not it["name_box"] or it["slot"] is None or it["uniq"] is None and rarity(img, it) == "unique":
            lines = read_plate(img, reader, it, lines)  # the pattern behind the name can hide it; alone it reads fine
            items = judge.find_items(lines)
            break
    if box and items:  # a neighbouring item box can be cut off at the edge of this one
        i = min(items, key=lambda i: abs(i["cx"] - box[4]))
        off = abs(i["cx"] - box[4])
        if again and i["h"] * 4 <= off < i["h"] * 16:  # blue bag icons under the text pulled the box sideways: centre it and read again
            half = (box[2] - box[0]) // 2 + 1
            x0, x1 = max(0, int(i["cx"]) - half), min(img.shape[1], int(i["cx"]) + half)
            return items_in(img, reader, (x0, box[1], x1, box[3], i["cx"]), again=False)
        items = [i for i in items if abs(i["cx"] - box[4]) < i["h"] * 4]
    for it in items:
        it["rarity"] = rarity(img, it)
        if it["rarity"] in (None, "normal") and it.get("affix") and sum(it["affix"]) > 0:
            it["rarity"] = "rare" if sum(it["affix"]) > 2 else "magic"
        if it["rarity"] == "magic" and it.get("affix") and sum(it["affix"]) > 3:
            it["rarity"] = "rare"
    return items


def look(img, reader, everything=True):
    seen = []
    for box in locate(img)[:3]:
        got = items_in(img, reader, box)
        new = [i for i in got if not i["worn"]]
        if new:
            return new[0]
        seen += got
    if not seen and everything:  # no blue text found, such as a plain white item: read everything, which is slower
        seen = items_in(img, reader)
    return next((i for i in seen if not i["worn"]), seen[0] if seen else None)


# ---- window, keys, overlay -------------------------------------------------

def grab(rect, src=None):
    """One picture of that part of the screen as a blue-green-red-x array, straight from Windows."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    g32, P = ctypes.windll.gdi32, ctypes.c_void_p
    for f in (u32.GetDC, g32.CreateCompatibleDC, g32.CreateDIBSection, g32.SelectObject):
        f.restype = P
    hdr = (ctypes.c_uint32 * 10)(40, w, (-h) & 0xFFFFFFFF, 1 | 32 << 16)
    bits, dc = P(), src or u32.GetDC(None)
    mem = g32.CreateCompatibleDC(P(dc))
    bmp = g32.CreateDIBSection(P(dc), hdr, 0, ctypes.byref(bits), None, 0)
    old = g32.SelectObject(P(mem), P(bmp))
    try:
        if not g32.BitBlt(P(mem), 0, 0, w, h, P(dc), x0, y0, 0x00CC0020):
            raise RuntimeError("截屏失败")
        g32.GdiFlush()
        return np.ctypeslib.as_array(ctypes.cast(bits, ctypes.POINTER(ctypes.c_uint8)), (h, w, 4)).copy()
    finally:
        g32.SelectObject(P(mem), P(old)); g32.DeleteObject(P(bmp)); g32.DeleteDC(P(mem))
        if not src:
            u32.ReleaseDC(None, P(dc))


def save_shot(img):
    ok, data = cv2.imencode(".jpg", img[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
    with open(os.path.join(HERE, "last.jpg"), "wb") as f:
        f.write(data)


def front_rect():
    h = u32.GetForegroundWindow()
    t = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, t, 256)
    if t.value.strip() != GAME:
        return None
    r = wintypes.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    p = wintypes.POINT(0, 0); u32.ClientToScreen(h, ctypes.byref(p))
    return p.x, p.y, p.x + r.right, p.y + r.bottom


class XState(ctypes.Structure):
    _fields_ = [("packet", wintypes.DWORD), ("buttons", wintypes.WORD), ("rest", ctypes.c_ubyte * 10)]


def watch_keys(fire, toggle, item):
    try:
        xi = ctypes.windll.xinput1_4
    except OSError:
        xi = ctypes.windll.xinput9_1_0
    mask, vk = PAD.get(CFG["pad_button"], 0x40), 0x6F + int(CFG["key"][1:])
    held, last, key_held, alt_held = {}, {}, False, False
    live, scan = [], 0
    while True:
        now = time.monotonic()
        if now > scan:  # asking for missing controllers is slow, so only every 2 s
            live = [i for i in range(4) if xi.XInputGetState(i, ctypes.byref(XState())) == 0]; scan = now + 2
        for i in live:
            s = XState()
            if xi.XInputGetState(i, ctypes.byref(s)):
                continue
            d = bool(s.buttons & mask)
            if d and not held.get(i):
                if now - last.get(i, -9) < .4:
                    last[i] = -9; fire()
                else:
                    last[i] = now
            held[i] = d
        k = bool(u32.GetAsyncKeyState(vk) & 0x8000)
        if k and not key_held:
            toggle()
        key_held = k
        k = bool(u32.GetAsyncKeyState(0x12) & 0x8000)  # Alt: only the moment it goes down counts, not holding it
        if k and not alt_held:
            item()
        alt_held = k
        time.sleep(.012)


def main():
    import tkinter as tk
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    mutex = k32.CreateMutexW(None, False, "poe2-gear-check")
    if mutex and ctypes.get_last_error() == 183:  # already running
        return
    load_cfg()
    root = tk.Tk(); root.title("装备判断"); root.configure(bg="#161616")
    k = root.winfo_fpixels("1i") / 96; root.geometry(f"{int(560 * k)}x{int(300 * k)}")
    say = tk.StringVar(value="正在启动文字识别…")
    tk.Label(root, textvariable=say, bg="#161616", fg="#e6e6e6", font=("Microsoft YaHei UI", 11), justify="left",
             wraplength=int(525 * k), anchor="nw")
    quit_ = tk.Button(root, text="退出", command=root.destroy, width=10); quit_.pack(side="bottom", pady=(0, 10))
    root.winfo_children()[0].pack(fill="both", expand=True, padx=14, pady=10)

    ov = tk.Toplevel(root); ov.withdraw(); ov.overrideredirect(True); ov.attributes("-topmost", True, "-alpha", .94)
    edge = tk.Frame(ov, padx=4, pady=4); edge.pack()
    box = tk.Frame(edge, padx=22, pady=14); box.pack()
    big = tk.Label(box, font=("Microsoft YaHei UI", 24, "bold"), anchor="w", justify="left"); big.pack(fill="x")
    small = tk.Label(box, font=("Microsoft YaHei UI", 14), anchor="w", justify="left", fg="#e6e6e6", wraplength=700)
    small.pack(fill="x")
    badge = tk.Toplevel(root); badge.withdraw(); badge.overrideredirect(True)
    badge.attributes("-topmost", True, "-alpha", .9)
    tag = tk.StringVar()
    tk.Label(badge, textvariable=tag, bg="#161616", fg="#e8cf6a", font=("Microsoft YaHei UI", 12), padx=14, pady=4).pack()
    for win in (ov, badge):  # click-through, never takes focus, not in Alt+Tab
        win.update_idletasks()
        hwnd = u32.GetParent(win.winfo_id()) or win.winfo_id()
        u32.SetWindowLongW(hwnd, -20, u32.GetWindowLongW(hwnd, -20) | 0x20 | 0x80000 | 0x8000000 | 0x80)
    # on: F9 mode. again: Alt went down during a look. turn: changes whenever the mode does, so a late verdict is dropped
    st = dict(busy=False, reader=None, hide=None, shown=False, on=False, again=False, turn=0, badge=False)

    def hide():
        ov.withdraw(); st["shown"] = False

    def show(v, it, rect):
        bg, fg = COLORS[v["level"]]
        edge.configure(bg=fg); box.configure(bg=bg)
        big.configure(text=v["title"], bg=bg, fg=fg); small.configure(text="\n".join(x for x in v["lines"] if x), bg=bg)
        ov.update_idletasks()
        w, h = ov.winfo_reqwidth(), ov.winfo_reqheight()
        x, y = rect[0] + (rect[2] - rect[0] - w) // 2, rect[1] + 60
        if it:  # beside the item box, on the side that has room
            half = int(it["h"] * 18)
            x = rect[0] + int(it["cx"]) - half - w
            if x < rect[0] + 10:
                x = min(rect[0] + int(it["cx"]) + half, rect[2] - w - 10)
            y = max(rect[1] + 10, min(rect[1] + int(it["head"][1]) - 90, rect[3] - h - 10))
        ov.geometry(f"+{x}+{y}"); ov.deiconify(); ov.attributes("-topmost", True); st["shown"] = True
        if st["hide"]:
            root.after_cancel(st["hide"])
        st["hide"] = None if st["on"] else root.after(int(CFG["seconds"] * 1000), hide)

    def work(rect, quiet, turn):
        t = time.perf_counter(); it = img = None; shot = 0
        if front_rect() != rect:  # switched away in the meantime: never picture another program
            st["busy"] = False
            return
        try:
            img = grab(rect)
            shot = int((time.perf_counter() - t) * 1000)
            it = look(img, st["reader"], everything=not quiet)
            v = judge.judge(it) if it else dict(level="info", title="没看到装备", lines=["光标先停在装备上，等词条框出来再按"])
        except Exception as e:  # a failed look must not close the tool
            v = dict(level="info", title="出错了", lines=[str(e)[:120]])
        ms = int((time.perf_counter() - t) * 1000)

        def done():
            st["busy"] = False
            if turn != st["turn"]:
                return
            if it or not quiet:
                show(v, it, rect)
            tag.set(TAG if it or not quiet else "没看到装备，停在装备上再按一下 Alt")
            say.set(f"上一次：{v['title']}\n" + "\n".join(v["lines"]) + f"\n用时 {ms} 毫秒（其中截屏 {shot}）\n\n" + HELP)
            if st["again"] and st["on"]:
                fire(quiet=True)
            st["again"] = False
        root.after(0, done)
        if CFG["keep_last_shot"] and img is not None:  # after the verdict, so saving never delays it
            save_shot(img)

    def fire(delay=0, quiet=False):
        rect = front_rect()
        if not rect or not st["reader"]:
            return
        if st["busy"]:
            st["again"] = st["on"]
            return
        st["busy"] = True
        delay = max(delay, .05 if st["shown"] else 0)  # an old verdict has to leave the picture first
        root.after(0, hide)
        threading.Timer(delay, work, (rect, quiet, st["turn"])).start()

    def toggle():
        if not st["on"] and (not front_rect() or not st["reader"]):
            return
        st["on"] = not st["on"]; st["turn"] += 1; st["again"] = False
        if st["on"]:
            root.after(0, lambda: tag.set(TAG))
            fire(quiet=True)
        else:
            root.after(0, hide)
        root.after(0, place_badge)

    def item():
        if st["on"]:
            fire(delay=.12, quiet=True)  # the game needs a few frames to draw the detailed box

    def place_badge():
        rect = front_rect() if st["on"] else None
        if rect:
            badge.update_idletasks()
            badge.geometry(f"+{(rect[0] + rect[2] - badge.winfo_reqwidth()) // 2}+{rect[1] + 6}")
            if not st["badge"]:
                badge.deiconify(); badge.attributes("-topmost", True); st["badge"] = True
        elif st["badge"]:
            badge.withdraw(); st["badge"] = False
            hide()

    def tick():  # nothing of ours stays on top of other programs
        place_badge()
        root.after(300, tick)

    TAG = f"连看中：看一件按一下 Alt，{CFG['key']} 关闭"
    HELP = (f"键盘：按 {CFG['key']} 打开连看，每停到一件装备按一下 Alt 就出结果，再按 {CFG['key']} 关闭。\n"
            f"手柄：停在装备上快速按两下 {CFG['pad_button']}，看这一件。\n每按一次只看一次屏幕，不联网，不操作游戏。")

    def boot():
        r = Reader()
        if r.ok:  # the very first read is slow, get it over with before the player asks
            warm = np.zeros((200, 600, 3), np.uint8); cv2.putText(warm, "+145 Life", (40, 120), 0, 2, (255, 200, 200), 4); r.read(warm)
        st["reader"] = r if r.ok else None
        root.after(0, lambda: say.set("已就绪。\n\n" + HELP if r.ok else "Windows 没有中文文字识别，工具用不了。"))
    threading.Thread(target=boot, daemon=True).start()
    threading.Thread(target=watch_keys, args=(fire, toggle, item), daemon=True).start()
    tick()
    root.mainloop()
    if st["reader"]:
        st["reader"].p.kill()


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        pass
    main()
