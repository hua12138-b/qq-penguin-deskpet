# -*- coding: utf-8 -*-
"""
QQ 企鹅桌宠 —— tkinter 标准库版
系统 Python 3.12 直接运行，零外部依赖。
- 透明置顶窗口，可拖动；右键菜单（tk.Menu 稳定弹出）
- 头顶气泡：已消耗（累计积分） + 总积分（余额）
- 动画（随机播放）：待机 / 冰面钓鱼 / 举金币·你冲Q币吗 / 马达加斯加企鹅合体出场
"""
import os
import sys
import json
import math
import time
import random
import sqlite3
import traceback
import tkinter as tk
from datetime import datetime, date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# 积分消耗数据库：默认 WorkBuddy 用户目录，可用环境变量 WORKBUDDY_DB 覆盖
DB = os.environ.get("WORKBUDDY_DB") or os.path.join(os.path.expanduser("~"), ".workbuddy", "workbuddy.db")
# 余额配置放脚本同目录，可用环境变量 PET_CONFIG 覆盖
CFG = os.environ.get("PET_CONFIG") or os.path.join(BASE_DIR, "pet_config.json")
W, H = 250, 360
ACTIONS = ["待机", "冰面钓鱼", "举金币·你冲Q币吗", "企鹅合体出场"]
ANIM_FRAMES = {0: 10 ** 9, 1: 160, 2: 140, 3: 130}   # 各动画持续帧数（45ms/帧）
# 初始/重置余额：可用环境变量 PET_BALANCE 覆盖（发布时无需写死个人数值）
DEFAULT_BALANCE = float(os.environ.get("PET_BALANCE") or 0)
TRANS = "#FF00FF"   # 透明色键（品红，画面绝不使用）

# 钓鱼钓获物：按概率从大到小
CATCH_TYPES = ["小鱼", "大鱼", "鲸鱼", "宝箱", "水草"]
CATCH_WEIGHTS = [40, 25, 15, 12, 8]
_fishing_state = {"catch": CATCH_TYPES[0]}


def pick_catch():
    return random.choices(CATCH_TYPES, weights=CATCH_WEIGHTS, k=1)[0]

# 测试/调试：--action=N 指定初始动画
INIT_ACTION = 0
if "--action" in sys.argv:
    try:
        INIT_ACTION = int(sys.argv[sys.argv.index("--action") + 1])
    except Exception:
        pass

# DPI 感知
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def _excepthook(etype, exc, tb):
    try:
        with open(os.path.join(BASE_DIR, "crash_tk.log"), "a", encoding="utf-8") as f:
            f.write("=== %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
            f.write("".join(traceback.format_exception(etype, exc, tb)))
    except Exception:
        pass
sys.excepthook = _excepthook


# ---------------- 配置：总积分余额 ----------------
def read_balance():
    try:
        if os.path.exists(CFG):
            with open(CFG, "r", encoding="utf-8") as f:
                return float(json.load(f).get("balance", DEFAULT_BALANCE))
    except Exception:
        pass
    return DEFAULT_BALANCE


def write_balance(v):
    try:
        with open(CFG, "w", encoding="utf-8") as f:
            json.dump({"balance": round(float(v), 2)}, f)
        return True
    except Exception:
        return False


def parse_number(text):
    import re
    s = str(text).replace("，", ",")
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)", s)
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", ""))
    except Exception:
        return None


# ---------------- 积分数据 ----------------
_credits = {"total": 0.0, "today": 0.0, "sessions": 0, "ok": True}
_last_read = 0.0


def read_credits():
    global _last_read
    now = time.time()
    if now - _last_read < 3:
        return _credits
    d = {"total": 0.0, "today": 0.0, "sessions": 0, "ok": True}
    con = None
    try:
        uri = "file:{}?mode=ro".format(DB.replace("\\", "/"))
        con = sqlite3.connect(uri, uri=True, timeout=5)
        con.execute("PRAGMA query_only=ON")
        rows = con.execute("SELECT updated_at, credit_json FROM session_usage").fetchall()
        today_str = date.today().isoformat()
        for updated_at, cj in rows:
            val = 0.0
            if cj:
                try:
                    obj = json.loads(cj)
                    if isinstance(obj, dict):
                        val = sum(float(x) for x in obj.values())
                except Exception:
                    pass
            d["total"] += val
            d["sessions"] += 1
            if updated_at and datetime.fromtimestamp(updated_at / 1000.0).date().isoformat() == today_str:
                d["today"] += val
        d["total"] = round(d["total"], 2)
        d["today"] = round(d["today"], 2)
    except Exception:
        d["ok"] = False
    finally:
        if con:
            con.close()
    _credits.clear()
    _credits.update(d)
    _last_read = now
    return _credits


# ---------------- 绘制基础 ----------------
def round_rect(c, x1, y1, x2, y2, r, fill):
    c.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline="")
    c.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline="")
    c.create_oval(x1, y1, x1 + 2 * r, y1 + 2 * r, fill=fill, outline="")
    c.create_oval(x2 - 2 * r, y1, x2, y1 + 2 * r, fill=fill, outline="")
    c.create_oval(x1, y2 - 2 * r, x1 + 2 * r, y2, fill=fill, outline="")
    c.create_oval(x2 - 2 * r, y2 - 2 * r, x2, y2, fill=fill, outline="")


def draw_pill_text(c, x, y, text, size=9, fg="#1F3A5F", bg="#FFFFFF"):
    """不透明白底 + 深字 + 大内边距：任意桌面背景/透明色键下都清晰、无彩色描边。"""
    w = len(text) * (size + 2) + 28
    h = size + 16
    round_rect(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, min(10, h / 2), bg)
    c.create_text(x, y, text=text, font=("Microsoft YaHei", size, "bold"), fill=fg)


def draw_penguin(c, cx, fy, s, blink=False, arm_to=None, scarf="#E63B4A", hat=None):
    """以脚底中心 (cx, fy) 为锚点画企鹅，s 为缩放，arm_to 为举起手掌的绝对坐标。"""
    def O(x1, y1, x2, y2, fill, outline="", width=1):
        c.create_oval(cx + x1 * s, fy + y1 * s, cx + x2 * s, fy + y2 * s,
                      fill=fill, outline=outline, width=max(1, int(width * s)))

    def R(x1, y1, x2, y2, fill):
        c.create_rectangle(cx + x1 * s, fy + y1 * s, cx + x2 * s, fy + y2 * s,
                           fill=fill, outline="")

    def L(x1, y1, x2, y2, fill, width=1):
        c.create_line(cx + x1 * s, fy + y1 * s, cx + x2 * s, fy + y2 * s,
                      fill=fill, width=max(1, int(width * s)))

    def POLY(pts, fill, outline=""):
        c.create_polygon([(cx + x * s, fy + y * s) for x, y in pts],
                         fill=fill, outline=outline)

    # 影子
    O(-54, -9, 54, 9, "#E9E9E9")
    # 脚
    O(-56, -24, -4, 0, "#FF9F1C", "#EF8A12", 2)
    O(4, -24, 56, 0, "#FF9F1C", "#EF8A12", 2)
    # 身体 + 白肚
    O(-66, -148, 66, 4, "#2B2B33")
    O(-50, -124, 50, 0, "#FFFDF7")
    # 翅膀
    if arm_to:
        ax, ay = (arm_to[0] - cx) / s, (arm_to[1] - fy) / s
        L(50, -100, ax, ay, "#3D3D47", 28)
        O(ax - 13, ay - 13, ax + 13, ay + 13, "#3D3D47")
    else:
        O(-76, -105, -44, -29, "#3D3D47")
        O(44, -105, 76, -29, "#3D3D47")
    # 头 + 脸
    O(-60, -212, 60, -96, "#2B2B33")
    O(-45, -182, 45, -102, "#FFFDF7")
    # 眼睛
    if blink:
        L(-25, -156, -9, -156, "#20202A", 3)
        L(9, -156, 25, -156, "#20202A", 3)
    else:
        O(-26, -169, -6, -143, "#FFFFFF")
        O(6, -169, 26, -143, "#FFFFFF")
        O(-19, -160, -10, -148, "#20202A")
        O(13, -160, 22, -148, "#20202A")
        O(-20, -165, -16, -161, "#FFFFFF")
        O(12, -165, 16, -161, "#FFFFFF")
    # 嘴
    POLY([(-11, -134), (11, -134), (0, -119)], "#FF9F1C", "#EF8A12")
    L(-9, -133, 9, -133, "#EF8A12", 1)
    # 围巾
    R(-44, -114, 44, -99, scarf)
    R(30, -102, 44, -66, scarf)
    R(32, -84, 44, -69, "#C62D3B")
    # 帽子（合体出场区分角色）
    if hat == "cap":      # Skipper 队长礼帽
        R(-30, -236, 30, -210, "#222222")
        R(-40, -214, 40, -208, "#111111")
    elif hat == "bow":    # Kowalski 蝴蝶结
        POLY([(-6, -100), (-24, -110), (-24, -90)], "#3EA0B0")
        POLY([(6, -100), (24, -110), (24, -90)], "#3EA0B0")
        O(-5, -103, 5, -95, "#1E6675")


def draw_bubble(c, credits, balance):
    if credits.get("ok"):
        used_txt = f"{credits['total']:.1f}"
        total_txt = f"{balance:,.1f}" if balance >= 1000 else f"{balance:.1f}"
        sub = f"今日 {credits['today']:.1f} · 共 {credits['sessions']} 次"
    else:
        used_txt, total_txt, sub = "--", "--", "读取失败"
    bx, by, bw, bh = 14, 8, W - 28, 92
    round_rect(c, bx + 2, by + 3, bx + bw + 2, by + bh + 3, 16, "#DCDCDC")
    round_rect(c, bx, by, bx + bw, by + bh, 16, "#FFFFFF")
    c.create_polygon([bx + bw / 2 - 9, by + bh - 1, bx + bw / 2 + 9, by + bh - 1,
                      bx + bw / 2, by + bh + 12], fill="#FFF8FA", outline="")
    c.create_text(W // 2, by + 10, text="积分消耗",
                  font=("Microsoft YaHei", 10, "bold"), fill="#F2567F")
    c.create_text(W * 0.30, by + 27, text="已消耗", font=("Microsoft YaHei", 9), fill="#966E7C")
    c.create_text(W * 0.70, by + 27, text="总积分", font=("Microsoft YaHei", 9), fill="#966E7C")
    fu = 20 if len(used_txt) <= 6 else 15
    fb = 20 if len(total_txt) <= 6 else 15
    c.create_text(W * 0.30, by + 46, text=used_txt, font=("Microsoft YaHei", fu, "bold"), fill="#F2567F")
    c.create_text(W * 0.70, by + 46, text=total_txt, font=("Microsoft YaHei", fb, "bold"), fill="#3C5AC8")
    c.create_line(W // 2, by + 24, W // 2, by + 60, fill="#E6D2DA")
    c.create_text(W // 2, by + 76, text=sub, font=("Microsoft YaHei", 8), fill="#C98A9A")


# ---------------- 三个动画 ----------------
def anim_idle(c, frame):
    bob = 3 * math.sin(frame / 18.0)
    blink = (frame % 155) >= 148
    draw_penguin(c, 125, 322 + bob, 1.0, blink=blink)


def draw_catch(c, kind, hx, y, p):
    """在冰洞上方 (hx, y) 画钓获物：小鱼/大鱼/鲸鱼/宝箱/水草。"""
    wig = 3 * math.sin(p / 6.0)   # 通用轻微摆动
    if kind == "小鱼":
        c.create_oval(hx - 13, y - 7, hx + 9, y + 7, fill="#5FC8D8", outline="#2E8FA0", width=2)
        c.create_polygon([(hx + 7, y), (hx + 20, y - 9 + wig), (hx + 20, y + 9 + wig)],
                         fill="#5FC8D8", outline="#2E8FA0")
        c.create_oval(hx - 8, y - 3, hx - 5, y, fill="#222222", outline="")
        c.create_oval(hx - 7, y - 4, hx - 6, y - 3, fill="#FFFFFF", outline="")
        for k in range(2):
            c.create_oval(hx - 26 - k * 7, y + 8 + k * 4, hx - 22 - k * 7, y + 12 + k * 4,
                          fill="#FFFFFF", outline="")
    elif kind == "大鱼":
        c.create_oval(hx - 24, y - 14, hx + 14, y + 14, fill="#FF9F43", outline="#D2691E", width=2)
        c.create_polygon([(hx + 12, y), (hx + 36, y - 16 + wig), (hx + 36, y + 16 + wig)],
                         fill="#FF9F43", outline="#D2691E")
        c.create_polygon([(hx - 6, y - 12), (hx + 2, y - 24), (hx + 10, y - 11)],
                         fill="#FF9F43", outline="#D2691E")
        c.create_oval(hx - 15, y - 5, hx - 10, y, fill="#222222", outline="")
        c.create_oval(hx - 14, y - 6, hx - 12, y - 4, fill="#FFFFFF", outline="")
    elif kind == "鲸鱼":
        c.create_oval(hx - 32, y - 15, hx + 22, y + 15, fill="#4A90D9", outline="#2E6DA4", width=2)
        c.create_polygon([(hx + 18, y), (hx + 42, y - 14 + wig), (hx + 42, y + 14 + wig)],
                         fill="#4A90D9", outline="#2E6DA4")
        c.create_line(hx - 28, y + 7, hx + 18, y + 7, fill="#8FD0F5", width=2)
        c.create_oval(hx - 22, y - 6, hx - 18, y - 2, fill="#222222", outline="")
        for k in range(3):
            c.create_oval(hx - 18 + k * 4, y - 20 - k * 6, hx - 14 + k * 4, y - 16 - k * 6,
                          fill="#CDEBF7", outline="")
    elif kind == "宝箱":
        c.create_rectangle(hx - 24, y - 4, hx + 24, y + 20, fill="#8B5A2B", outline="#5C3A1A", width=2)
        c.create_rectangle(hx - 26, y - 14, hx + 26, y - 2, fill="#A0672F", outline="#5C3A1A", width=2)
        c.create_rectangle(hx - 6, y - 10, hx + 6, y + 8, fill="#FFD54A", outline="#E6A817", width=1)
        for k in range(5):
            a = k * 2 * math.pi / 5 + p / 20.0
            c.create_line(hx + 30 * math.cos(a), y + 3 + 30 * math.sin(a),
                          hx + 42 * math.cos(a), y + 3 + 42 * math.sin(a),
                          fill="#FFE789", width=2)
    elif kind == "水草":
        for k in range(5):
            ox = hx - 18 + k * 9
            sway = 7 * math.sin(p / 9.0 + k * 0.7)
            top = y - 14 - (k % 2) * 6
            c.create_line(ox, y + 16, ox + sway, top, fill="#3EA05A", width=4)
            c.create_oval(ox + sway - 3, top - 3, ox + sway + 3, top + 3,
                          fill="#5FC47A", outline="")


def anim_fishing(c, p):
    """冰面钓鱼：坐姿、钓竿、浮标、跃出的钓获物、飘雪。"""
    cx, fy, s = 118, 300, 0.82
    # 冰面
    c.create_oval(18, 296, 236, 348, fill="#CFE9F5", outline="")
    c.create_oval(40, 302, 118, 313, fill="#EAF7FC", outline="")
    c.create_oval(150, 316, 214, 325, fill="#EAF7FC", outline="")
    # 冰洞
    hx, hy = cx + 66, 324
    c.create_oval(hx - 28, hy - 10, hx + 28, hy + 10, fill="#7FB8D4", outline="#BFE4F2", width=2)
    c.create_oval(hx - 20, hy - 6, hx + 20, hy + 6, fill="#28526B", outline="")
    # 企鹅（坐姿，握竿）
    rod_x, rod_y = cx + 44, fy - 104
    draw_penguin(c, cx, fy, s, blink=(p % 140) >= 133, arm_to=(rod_x, rod_y))
    # 钓竿 + 鱼线 + 浮标
    tip_x, tip_y = cx + 118, fy - 168
    c.create_line(rod_x, rod_y, tip_x, tip_y, fill="#8B5A2B", width=4)
    float_y = hy - 4 + 4 * math.sin(p / 11.0)
    c.create_line(tip_x, tip_y, hx, float_y, fill="#E8E8E8", width=1)
    c.create_oval(hx - 5, float_y - 7, hx + 5, float_y + 2, fill="#E63B4A", outline="")
    c.create_oval(hx - 3, float_y - 7, hx + 3, float_y - 3, fill="#FFFFFF", outline="")
    # 钓获物跃出冰洞（5 种，按概率随机）
    cyc = p % 160
    if 92 <= cyc <= 128:
        t = (cyc - 92) / 36.0
        jump = 42 * math.sin(t * math.pi)
        fy2 = hy - jump - 10
        kind = _fishing_state["catch"]
        draw_catch(c, kind, hx, fy2, p)
        draw_pill_text(c, hx, hy + 24, "钓到" + kind + "！",
                       size=9, fg="#2E6DA4", bg="#E8F6FC")
    # 飘雪
    for i in range(7):
        sx = 24 + (i * 43 + p * 0.7) % 200
        sy = 120 + (i * 61 + p * 1.1) % 165
        c.create_oval(sx - 2, sy - 2, sx + 2, sy + 2, fill="#FFFFFF", outline="")


def anim_coin(c, p):
    """右手举金币，问：你冲Q币吗？"""
    cx, fy, s = 108, 322, 0.95
    coin_x, coin_y = cx + 58, fy - 196       # 金币举高，避开气泡
    draw_penguin(c, cx, fy, s, blink=(p % 120) >= 113, arm_to=(coin_x, coin_y))
    # 金币（旋转 + 闪光）
    spin = abs(math.cos(p / 9.0))
    rw = 6 + 19 * spin
    c.create_oval(coin_x - rw, coin_y - 21, coin_x + rw, coin_y + 21,
                  fill="#FFD54A", outline="#E6A817", width=2)
    c.create_oval(coin_x - rw * 0.68, coin_y - 15, coin_x + rw * 0.68, coin_y + 15,
                  fill="#FFE789", outline="")
    if spin > 0.35:
        c.create_text(coin_x, coin_y, text="Q", font=("Arial", int(16 * spin), "bold"), fill="#B8860B")
    for k in range(4):
        a = p / 6.0 + k * math.pi / 2
        sr = 28 + 4 * math.sin(p / 5.0 + k)
        sx, sy = coin_x + sr * math.cos(a), coin_y + sr * math.sin(a)
        c.create_line(sx - 3, sy, sx + 3, sy, fill="#FFE789", width=2)
        c.create_line(sx, sy - 3, sx, sy + 3, fill="#FFE789", width=2)
    # 对话气泡（企鹅右侧、金币下方，不重叠）
    dy = 4 * math.sin(p / 12.0)
    bx, by, bw, bh = 138, 172 + dy, 104, 52
    round_rect(c, bx + 2, by + 3, bx + bw + 2, by + bh + 3, 10, "#DCDCDC")
    round_rect(c, bx, by, bx + bw, by + bh, 10, "#FFFFFF")
    c.create_polygon([(bx + 10, by + bh - 2), (bx + 32, by + bh - 2), (bx + 6, by + bh + 14)],
                     fill="#FFFFFF", outline="")
    c.create_text(bx + bw / 2, by + bh / 2 - 6, text="你冲Q币吗？",
                  font=("Microsoft YaHei", 12, "bold"), fill="#F2567F")
    c.create_text(bx + bw / 2, by + bh / 2 + 12, text="(⊙▽⊙) 充不充？",
                  font=("Microsoft YaHei", 9), fill="#C98A9A")


def anim_combo(c, p):
    """马达加斯加企鹅合体出场：4 只依次滑入 → 叠罗汉 → 合体闪光。"""
    cx = 125
    # 目标：从下到上叠成罗汉（Skipper 队长在最下）
    # (目标x, 目标脚底y, 围巾, 帽子, 延迟, 入场dx, 入场dy)
    specs = [
        (cx,       330, "#E63B4A", "cap", 0,  -110, 0),     # Skipper 底层
        (cx,       278, "#7BC86C", None,  14,  110, 0),     # Private
        (cx,       228, "#2E8FA0", "bow", 28,  -110, -30),  # Kowalski
        (cx,       180, "#E6A817", None,  42,  110, -30),   # Rico 顶层
    ]
    for tcx, tfy, scarf, hat, delay, fdx, fdy in specs:
        tp = max(0.0, min(1.0, (p - delay) / 22.0))
        ease = 1 - (1 - tp) ** 3
        x = tcx + fdx * (1 - ease)
        y = tfy + fdy * (1 - ease)
        if p > 66:                       # 合体后整体轻微上下起伏
            y += 5 * abs(math.sin((p - 66) / 7.0))
        blink = ((p // 20) + delay) % 7 == 6
        draw_penguin(c, x, y, 0.28, blink=blink, scarf=scarf, hat=hat)
    # 合体闪光
    if 60 <= p <= 80:
        g = (p - 60) / 20.0
        for k in range(10):
            a = k * math.pi / 5
            r1, r2 = 30 + g * 24, 52 + g * 32
            c.create_line(cx + math.cos(a) * r1, 250 + math.sin(a) * r1,
                          cx + math.cos(a) * r2, 250 + math.sin(a) * r2,
                          fill="#FFE789", width=3)
    if p > 58:
        draw_pill_text(c, cx, 344, "企鹅特工队，集结！", size=10)


def render(c, frame, action, anim_p, credits, balance):
    c.delete("all")
    if action == 0:
        anim_idle(c, frame)
    elif action == 1:
        anim_fishing(c, anim_p)
    elif action == 2:
        anim_coin(c, anim_p)
    elif action == 3:
        anim_combo(c, anim_p)
    draw_bubble(c, credits, balance)


# ---------------- 主程序 ----------------
class Pet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QQ企鹅桌宠")
        self.root.overrideredirect(True)
        # 初始位置：屏幕右侧、距顶 120；可用环境变量覆盖
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        pos_x = int(os.environ.get("PET_X") or max(0, sw - W - 60))
        pos_y = int(os.environ.get("PET_Y") or 120)
        self.root.geometry(f"{W}x{H}+{pos_x}+{pos_y}")
        self.root.resizable(False, False)
        self.topmost = True
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", TRANS)

        self.canvas = tk.Canvas(self.root, width=W, height=H, bg=TRANS,
                                highlightthickness=0, bd=0)
        self.canvas.pack()

        self.frame = 0
        self.action = INIT_ACTION
        if INIT_ACTION == 1:
            _fishing_state["catch"] = pick_catch()
        self.anim_start = 0
        self.next_switch = 60                 # 待机约 2.7 秒后随机触发首个动画
        self.random_mode = True
        self.balance = read_balance()
        self.drag = {"x": 0, "y": 0, "moved": False}
        self.act_var = tk.IntVar(value=INIT_ACTION)
        self.menu = self._build_menu()

        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right)
        self.root.after(0, self.tick)

    def _build_menu(self):
        m = tk.Menu(self.root, tearoff=0)
        for i, a in enumerate(ACTIONS):
            m.add_radiobutton(label=a, variable=self.act_var, value=i,
                              command=lambda i=i: self.set_action(i))
        m.add_separator()
        self.rand_var = tk.BooleanVar(value=True)
        m.add_checkbutton(label="随机播放", variable=self.rand_var,
                          command=self.toggle_random)
        m.add_command(label="置于顶层（开/关）", command=self.toggle_topmost)
        m.add_command(label="输入总积分…", command=self.update_balance_dialog)
        m.add_command(label="从剪贴板更新总积分", command=self.update_balance_clip)
        m.add_command(label="重置总积分", command=self.reset_balance)
        m.add_separator()
        m.add_command(label="退出", command=self.quit)
        return m

    def set_action(self, i):
        self.action = i
        self.anim_start = self.frame
        self.act_var.set(i)
        if i == 1:
            _fishing_state["catch"] = pick_catch()
        if i == 0:
            self.next_switch = self.frame + random.randint(100, 220)

    def toggle_random(self):
        self.random_mode = self.rand_var.get()

    def _start_random(self):
        pick = random.randint(1, len(ACTIONS) - 1)   # 从钓鱼/金币/合体中随机
        self.set_action(pick)

    def on_act_menu(self):
        self.set_action(self.act_var.get())

    def toggle_topmost(self):
        self.topmost = not self.topmost
        self.root.attributes("-topmost", self.topmost)

    def update_balance_dialog(self):
        """右键弹窗输入余额：预填当前值，确认后解析保存。"""
        from tkinter import simpledialog
        cur = f"{self.balance:g}"
        ans = simpledialog.askstring(
            "输入总积分", "请输入账户总积分（可带千分位/逗号）：",
            initialvalue=cur, parent=self.root)
        if ans is None:               # 取消
            return
        v = parse_number(ans)
        if v is None:
            try:
                import tkinter.messagebox as mb
                mb.showwarning("输入无效", "没识别到数字，请输入例如 3349.9", parent=self.root)
            except Exception:
                pass
            return
        write_balance(v)
        self.balance = v

    def update_balance_clip(self):
        try:
            txt = self.root.clipboard_get()
        except Exception:
            txt = ""
        v = parse_number(txt)
        if v:
            write_balance(v)
            self.balance = v

    def reset_balance(self):
        write_balance(DEFAULT_BALANCE)
        self.balance = DEFAULT_BALANCE

    def quit(self):
        self.root.destroy()

    def on_press(self, e):
        self.drag["x"] = e.x
        self.drag["y"] = e.y
        self.drag["moved"] = False

    def on_drag(self, e):
        x = self.root.winfo_x() + e.x - self.drag["x"]
        y = self.root.winfo_y() + e.y - self.drag["y"]
        self.root.geometry(f"+{x}+{y}")
        self.drag["moved"] = True

    def on_release(self, e):
        if not self.drag["moved"]:
            self._start_random()      # 单击随机触发一个动画

    def on_right(self, e):
        self.menu.tk_popup(e.x_root, e.y_root)

    def tick(self):
        self.frame += 1
        p = self.frame - self.anim_start
        if self.random_mode:
            if self.action == 0:
                if self.frame >= self.next_switch:
                    self._start_random()
            elif p >= ANIM_FRAMES[self.action]:
                self.set_action(0)    # 动画播完回待机
        render(self.canvas, self.frame, self.action, p, read_credits(), self.balance)
        self.root.after(45, self.tick)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    Pet().run()
