"""產生備用網站圖示：assets/icon-window/icon.svg 與 icon-180/192/512.png（2026-12 舷窗版，備用；現用圖示為 2026-11 圓框版）。

造型取自頁首字標：圓角舷窗（中文「空」的舷窗）、窗外天空裡沿虛線爬升的三角翼飛機（A 的三角翼、K 的爬升航跡）。
不含文字，16px 分頁圖示也不會因系統字型不同而變形。主要圖形都在中央 80% 安全區內，可當 maskable 圖示。
用法：python tools/make_icons.py
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
U = 192                                     # 設計座標（與 SVG viewBox 相同）
BG = ("#0f5fd0", "#6db8ff")                 # 外框天空藍漸層（沿用舊圖示）
WIN = ("#9fd4ff", "#eaf6ff")                # 窗外天空：上深下淺
INK = "#0b2a5e"                             # 飛機與航跡
PORT = (96 - 50, 96 - 62, 96 + 50, 96 + 62)  # 舷窗外緣
PORT_R, FRAME = 46, 9
P0, P1, P2 = (60, 140), (66, 96), (100, 88)  # 爬升航跡（二次貝茲），終點接機尾
PLANE_C, PLANE_ROT, PLANE_LEN = (118, 74), 45, 50   # 三角翼中心、機鼻方向（度，0=朝上，順時針）、長度


def bezier(t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(P0, P1, P2))


def delta():
    """協和號式三角翼俯視輪廓：細長機鼻、肩部、翼尖、後緣、機尾（與字標 A 同為三角翼，但讀得出機身）。"""
    h, w = PLANE_LEN, PLANE_LEN * .62
    half = [(0, -h / 2), (w * .07, -h * .3), (w * .09, -h * .06), (w / 2, h * .36), (w * .42, h * .42), (w * .1, h * .4), (w * .06, h / 2)]
    pts = half + [(-x, y) for x, y in reversed(half[1:])]
    a = math.radians(PLANE_ROT)
    return [(PLANE_C[0] + x * math.cos(a) - y * math.sin(a), PLANE_C[1] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]


DOTS = [bezier(i / 7) for i in range(7)]


def svg():
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in delta())
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3.6 - i * .25:.2f}" fill="{INK}" fill-opacity="{.35 + i * .07:.2f}"/>'
                   for i, (x, y) in enumerate(DOTS))
    x0, y0, x1, y1 = PORT
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {U} {U}">
  <!-- SKY ARCHIVE 圖示（2026-12 品牌字標版，tools/make_icons.py 產生）：舷窗裡的三角翼飛機沿虛線爬升。 -->
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG[0]}"/><stop offset="1" stop-color="{BG[1]}"/></linearGradient>
    <linearGradient id="win" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{WIN[0]}"/><stop offset="1" stop-color="{WIN[1]}"/></linearGradient>
  </defs>
  <rect width="{U}" height="{U}" rx="42" fill="url(#bg)"/>
  <rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{PORT_R}" fill="url(#win)" stroke="#fff" stroke-width="{FRAME}"/>
  {dots}
  <polygon points="{pts}" fill="{INK}"/>
</svg>
"""


def gradient(size, top, bottom):
    t, b = Image.new("RGB", (1, 2)), None
    t.putpixel((0, 0), Image.new("RGB", (1, 1), top).getpixel((0, 0)))
    t.putpixel((0, 1), Image.new("RGB", (1, 1), bottom).getpixel((0, 0)))
    return t.resize(size, Image.BILINEAR)


def png(px):
    s = px * 8 / U                                   # 8 倍超取樣後縮小，邊緣平滑
    big = int(U * s)
    sc = lambda v: v * s
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), radius=sc(42), fill=255)
    img.paste(gradient((big, big), *BG), (0, 0), mask)
    x0, y0, x1, y1 = (sc(v) for v in PORT)
    wmask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(wmask).rounded_rectangle((x0, y0, x1, y1), radius=sc(PORT_R), fill=255)
    win = gradient((int(x1 - x0) + 1, int(y1 - y0) + 1), *WIN)
    img.paste(win, (int(x0), int(y0)), wmask.crop((int(x0), int(y0), int(x0) + win.width, int(y0) + win.height)))
    d = ImageDraw.Draw(img)
    half = sc(FRAME) / 2
    d.rounded_rectangle((x0 - half, y0 - half, x1 + half, y1 + half), radius=sc(PORT_R) + half, outline="#ffffff", width=int(sc(FRAME)))
    overlay = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    ink = Image.new("RGB", (1, 1), INK).getpixel((0, 0))
    for i, (x, y) in enumerate(DOTS):
        r = sc(3.6 - i * .25)
        od.ellipse((sc(x) - r, sc(y) - r, sc(x) + r, sc(y) + r), fill=ink + (int(255 * (.35 + i * .07)),))
    od.polygon([(sc(x), sc(y)) for x, y in delta()], fill=ink + (255,))
    img = Image.alpha_composite(img, overlay)
    return img.resize((px, px), Image.LANCZOS)


if __name__ == "__main__":
    (ROOT / "assets/icon-window/icon.svg").write_text(svg(), encoding="utf-8")
    for px in (180, 192, 512):
        png(px).save(ROOT / f"assets/icon-window/icon-{px}.png", optimize=True)
    # 自檢：飛機與舷窗都在 maskable 安全區（中心 80% 圓）內
    far = max(math.dist((96, 96), p) for p in delta() + [(PORT[0], 96), (96, PORT[1])])
    assert far < U * .4, far
    print("icons written; farthest key point", round(far, 1), "of", U * .4)
