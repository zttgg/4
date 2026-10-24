# -*- coding: utf-8 -*-
"""生成原图参考图 + 裁剪实现图"""
from PIL import Image, ImageDraw, ImageFont
import os

base = r'C:\Users\Lenovo\Desktop\高级网页四级项目\24001011029-赵雨欣\screenshots'

# ========== 1. 生成抖音App真实下导航原图参考 ==========
W, H = 375, 60
img = Image.new('RGB', (W, H), '#161616')
draw = ImageDraw.Draw(img)

try:
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 12)
except:
    font = ImageFont.load_default()

# 5个tab
tabs = [
    ("首页", True, "home"),
    ("朋友", False, "friends"),
    ("", False, "plus"),
    ("消息", False, "message"),
    ("我", False, "profile"),
]

for i, (name, active, icon) in enumerate(tabs):
    cx = 37 + i * 75
    color = '#ffffff' if active else '#888888'

    if icon == "home":
        # 填充房子
        draw.polygon([(cx, 12), (cx-10, 24), (cx+10, 24)], fill=color)
        draw.rectangle([cx-6, 24, cx+6, 36], fill=color)
    elif icon == "friends":
        draw.ellipse([cx-8, 10, cx-1, 18], fill=color)
        draw.ellipse([cx+1, 12, cx+8, 19], fill=color)
        draw.ellipse([cx-10, 22, cx-1, 36], fill=color)
        draw.ellipse([cx+1, 24, cx+10, 37], fill=color)
    elif icon == "plus":
        # 青红渐变底
        draw.rectangle([cx-23, 8, cx+23, 36], fill='#25f4ee')
        draw.rectangle([cx-1, 8, cx+23, 36], fill='#fe2c55')
        # 白色块
        draw.rounded_rectangle([cx-21, 10, cx+21, 34], radius=6, fill='#ffffff')
        # +号
        draw.rectangle([cx-1.5, 16, cx+1.5, 28], fill='#161616')
        draw.rectangle([cx-7, 19, cx+7, 21], fill='#161616')
    elif icon == "message":
        draw.rounded_rectangle([cx-10, 10, cx+10, 26], radius=4, fill=color)
        draw.polygon([(cx-4, 26), (cx-2, 34), (cx+2, 26)], fill=color)
        # 99+红点
        draw.ellipse([cx+8, 6, cx+18, 14], fill='#fe2c55')
    elif icon == "profile":
        draw.ellipse([cx-6, 10, cx+6, 22], fill=color)
        draw.ellipse([cx-10, 26, cx+10, 38], fill=color)

    if name:
        bbox = draw.textbbox((0,0), name, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((cx-tw//2, 40), name, fill=color, font=font)

img.save(os.path.join(base, 'original-nav.png'))
print(f'Original nav saved: {img.size}')

# ========== 2. 裁剪实现图（Edge浏览器窗口区域） ==========
full = Image.open(os.path.join(base, 'devtools-mobile.png'))
print(f'Full screenshot: {full.size}')
# 裁剪出Edge窗口区域（大约从x=100,y=10到x=1300,y=950）
# 根据实际屏幕位置调整
edge_crop = full.crop((200, 10, 1350, 950))
edge_crop.save(os.path.join(base, 'implemented-nav.png'))
print(f'Implemented nav cropped: {edge_crop.size}')
