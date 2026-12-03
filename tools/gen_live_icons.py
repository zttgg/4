# -*- coding: utf-8 -*-
"""生成 live.html 左侧「直播分类」的占位图标。

作者：24001011029 赵雨欣
说明：占位图为 144x144 的彩色圆形/圆角方块 + 白色文字，
      正式使用时用同名图片直接覆盖 images/ 下对应文件即可。
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(BASE, 'images')

FONT_BOLD = 'C:/Windows/Fonts/msyhbd.ttc'

SIZE = 144          # 输出尺寸（页面显示 36px，二倍以上更清晰）
RADIUS_SQ = 36      # 圆角方块的圆角半径

# (文件名, 底色, 文字, 是否圆角方块, 字号)
ICONS = [
    ('live-icon-01.png', '#FE2C55', '▶', True, 56),    # 全部直播（红色播放）
    ('live-icon-02.png', '#161823', 'logo', False, 0),  # 抖音官方（音符 logo）
    ('live-icon-03.png', '#25D4EE', '音', False, 58),   # 音乐
    ('live-icon-04.png', '#8B5CF6', '雨', False, 58),   # 雨天助眠
    ('live-icon-05.png', '#2DB872', '城', False, 58),   # 同城
]


def font(size):
    try:
        return ImageFont.truetype(FONT_BOLD, size)
    except Exception:
        return ImageFont.load_default()


def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def draw_logo(d, cx, cy):
    """抖音音符 logo：白音符 + 青/红错位描边（纯形状绘制，不依赖字体字形）"""
    bg = hex2rgb('#161823')

    def note(off_x, off_y, color):
        x, y = cx + off_x, cy + off_y
        # 音符头（椭圆）
        d.ellipse([x - 30, y + 8, x + 6, y + 44], fill=color)
        # 音符杆
        d.rectangle([x - 9, y - 32, x + 2, y + 28], fill=color)
        # 顶部旗帜（椭圆挖出月牙）
        d.ellipse([x - 9, y - 36, x + 34, y - 4], fill=color)
        d.ellipse([x + 7, y - 28, x + 27, y - 10], fill=bg)

    for color, dx, dy in ((hex2rgb('#25F4EE'), -4, -3),
                          (hex2rgb('#FE2C55'), 4, 3),
                          ((255, 255, 255), 0, 0)):
        note(dx, dy, color)


def make_icon(name, color, text, square, fsize):
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    box = [0, 0, SIZE - 1, SIZE - 1]
    if square:
        d.rounded_rectangle(box, radius=RADIUS_SQ, fill=hex2rgb(color))
    else:
        d.ellipse(box, fill=hex2rgb(color))

    if text == 'logo':      # 抖音音符 logo
        draw_logo(d, SIZE / 2, SIZE / 2)
    elif text == '▶':       # 播放三角形
        d.polygon([(56, 46), (100, 72), (56, 98)], fill=(255, 255, 255))
    else:
        f = font(fsize)
        w = d.textlength(text, font=f)
        d.text(((SIZE - w) / 2, (SIZE - fsize) / 2 - 4), text,
               font=f, fill=(255, 255, 255))

    path = os.path.join(IMG, name)
    img.save(path)
    print('生成占位图：%s' % name)


def make_star():
    """推荐菜单图标：深紫底 + 粉色五角星（images/menu-recommend.jpg）"""
    S = 288
    img = Image.new('RGB', (S, S), hex2rgb('#4A3140'))
    d = ImageDraw.Draw(img)
    cx = cy = S / 2
    outer, inner = S * 0.42, S * 0.42 * 0.5
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = outer if i % 2 == 0 else inner
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=hex2rgb('#F2559E'))
    path = os.path.join(IMG, 'menu-recommend.jpg')
    img.save(path, quality=92)
    print('生成占位图：%s' % os.path.basename(path))


def main():
    os.makedirs(IMG, exist_ok=True)
    for item in ICONS:
        make_icon(*item)
    make_star()
    print('\n占位图输出目录：%s' % IMG)


if __name__ == '__main__':
    main()
