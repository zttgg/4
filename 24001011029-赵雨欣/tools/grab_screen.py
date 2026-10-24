from PIL import ImageGrab
import os

out_dir = r'C:\Users\Lenovo\Desktop\高级网页四级项目\24001011029-赵雨欣\screenshots'
os.makedirs(out_dir, exist_ok=True)

# 截取整个屏幕
img = ImageGrab.grab()
out_path = os.path.join(out_dir, 'devtools-mobile.png')
img.save(out_path)
print(f'Saved: {out_path}, size: {img.size}')
