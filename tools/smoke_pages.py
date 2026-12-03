# -*- coding: utf-8 -*-
"""冒烟测试：用 Edge 无头模式对 8 个页面批量截图，检查页面能否正常渲染。

作者：24001011029 赵雨欣
用法：python tools/smoke_pages.py [视口宽度]
"""

import glob
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'screenshots')

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
if not os.path.exists(EDGE):
    EDGE = r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'


def main():
    width = sys.argv[1] if len(sys.argv) > 1 else '1440'
    if not os.path.exists(EDGE):
        print('未找到 Edge 浏览器，跳过截图冒烟')
        return 1
    if not os.path.isdir(OUT):
        os.makedirs(OUT)

    pages = sorted(glob.glob(os.path.join(BASE, '*.html')))
    for path in pages:
        name = os.path.basename(path)[:-5]
        target = os.path.join(OUT, '%s-%s.png' % (name, width))
        cmd = [EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
               '--virtual-time-budget=2000',
               '--window-size=%s,1000' % width,
               '--screenshot=%s' % target,
               'file:///' + path.replace('\\', '/')]
        subprocess.call(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        size = os.path.getsize(target) if os.path.exists(target) else 0
        print('%s @%spx：%s（%d 字节）' % (name, width, 'OK' if size > 8000 else '异常', size))

    print('\n截图输出目录：%s' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
