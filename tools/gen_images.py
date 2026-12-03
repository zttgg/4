# -*- coding: utf-8 -*-
"""
生成抖音 App 复刻项目所需素材图片（占位图，可用同名图片覆盖替换）
  视频封面：cover01~cover10.png   3:4 竖版  (540 x 720)
  用户头像：avatar01~avatar06.png 圆形透明 (160 x 160)
运行：python tools/gen_images.py
作者：24001011029 赵雨欣
"""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, 'images')
FONT = 'C:/Windows/Fonts/msyh.ttc'
FONT_B = 'C:/Windows/Fonts/msyhbd.ttc'

random.seed(24001029)


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, size)
    except Exception:
        return ImageFont.load_default()


def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, c1, c2):
    w, h = size
    img = Image.new('RGB', (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.point((0, y), fill=lerp(hx(c1), hx(c2), y / max(1, h - 1)))
    return img.resize((w, h), Image.BILINEAR)


def glow(size, center, radius, color, alpha=120):
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    steps = 36
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(alpha * (1 - i / steps) ** 1.6)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hx(color) + (a,))
    return layer.filter(ImageFilter.GaussianBlur(14))


# --------------------------------------------------------------- 视频封面
def cover(path, c1, c2, accent, title, sub):
    W, H = 540, 720
    img = vgrad((W, H), c1, c2).convert('RGBA')
    img.alpha_composite(glow((W, H), (W * 0.74, H * 0.24), 230, accent, 130))
    img.alpha_composite(glow((W, H), (W * 0.2, H * 0.78), 190, accent, 90))

    # 装饰：斜向光带 + 圆点网格，避免画面单调
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for i in range(-2, 8):
        bd.line([(i * 120, H), (i * 120 + 260, 0)], fill=(255, 255, 255, 14), width=26)
    img.alpha_composite(band)
    d = ImageDraw.Draw(img)
    for gx in range(40, W, 96):
        for gy in range(60, 520, 96):
            d.ellipse([gx, gy, gx + 5, gy + 5], fill=(255, 255, 255, 40))

    # 底部渐变遮罩 + 文字
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(H - 220, H):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (y - (H - 220)) / 220)))
    img.alpha_composite(shade)

    d = ImageDraw.Draw(img)
    d.text((34, H - 128), title, font=font(40, True), fill=(255, 255, 255, 250))
    d.text((34, H - 74), sub, font=font(24), fill=(255, 255, 255, 190))
    d.text((34, H - 38), '24001011029 赵雨欣', font=font(18), fill=(255, 255, 255, 130))
    img.convert('RGB').save(os.path.join(IMG, path), quality=92)
    print('生成封面：%s' % path)


# --------------------------------------------------------------- 用户头像
def avatar(path, c1, c2, ch):
    S = 160
    img = vgrad((S, S), c1, c2).convert('RGBA')
    img.alpha_composite(glow((S, S), (S * 0.72, S * 0.26), 110, c2))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    ImageDraw.Draw(out).text((S / 2, S / 2), ch, font=font(66, True),
                             fill=(255, 255, 255), anchor='mm')
    out.save(os.path.join(IMG, path))
    print('生成头像：%s' % path)


# --------------------------------------------------------------- 小程序图标
def mini(path, c1, c2, glyph, emoji=True):
    """小程序占位图标：浅色渐变底 + 居中 emoji/文字（144x144）"""
    S = 144
    img = vgrad((S, S), c1, c2).convert('RGB')
    d = ImageDraw.Draw(img)
    done = False
    if emoji:
        try:
            f = ImageFont.truetype('C:/Windows/Fonts/seguiemj.ttf', 76)
            d.text((S / 2, S / 2), glyph, font=f, anchor='mm', embedded_color=True)
            done = True
        except Exception:
            done = False
    if not done:
        d.text((S / 2, S / 2), glyph, font=font(56, True),
               fill=(60, 62, 70), anchor='mm')
    img.save(os.path.join(IMG, path))
    print('生成小程序图标：%s' % path)


def main():
    os.makedirs(IMG, exist_ok=True)

    cover('cover01.png', '#1B2A5B', '#0B1030', '#5B8CFF', '城市夜景', '延时摄影 · 大连')
    cover('cover02.png', '#FF8A3D', '#C81E3C', '#FFD166', '深夜食堂', '治愈美食 · 探店')
    cover('cover03.png', '#0E4B54', '#062A33', '#3FE0C8', '周末去哪儿', '山野 · 徒步')
    cover('cover04.png', '#FFC2D4', '#F26D8C', '#FFF0F4', '猫咪日常', '萌宠日记')
    cover('cover05.png', '#6B2BD9', '#C026D3', '#F0ABFC', '舞蹈翻跳', '卡点教程')
    cover('cover06.png', '#0B2E5C', '#08203F', '#38BDF8', '数码测评', '科技前沿')
    cover('cover07.png', '#C89B6B', '#8A5A32', '#F5E3C8', '手作教程', '木工小物')
    cover('cover08.png', '#5B2A86', '#E4572E', '#FFC46B', '旅行 vlog', '出发吧')
    cover('cover09.png', '#12406B', '#0A2438', '#7DD3FC', '校园日常', '计算机24010班')
    cover('cover10.png', '#2B1A4A', '#111033', '#A78BFA', '音乐现场', '万人合唱')

    avatar('avatar01.png', '#FE2C55', '#8B1030', '抖')
    avatar('avatar02.png', '#25F4EE', '#0E7C8C', '音')
    avatar('avatar03.png', '#FFB020', '#E4572E', '赵')
    avatar('avatar04.png', '#7C4DFF', '#3B1E8C', '雨')
    avatar('avatar05.png', '#22C55E', '#0F6B3A', '欣')
    avatar('avatar06.png', '#F472B6', '#9D174D', '李')

    mini('mini-01.png', '#D8F5E3', '#A8E6C3', '🐱')
    mini('mini-02.png', '#FFF1F0', '#FFD9D6', '京', emoji=False)
    mini('mini-03.png', '#3B3F63', '#23263F', '🎧')
    mini('mini-04.png', '#FFE3EC', '#FFC2D4', '🍑')
    mini('mini-05.png', '#D6EBFF', '#AFD5FF', '🐈')
    mini('mini-06.png', '#EFE0FF', '#D2B6FF', '💎')

    print('\n素材输出目录：%s' % IMG)


if __name__ == '__main__':
    main()
