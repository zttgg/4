# -*- coding: utf-8 -*-
"""
页面自检：标签闭合 / 图片引用 / 链接可达 / 无 JavaScript / 学号署名
运行：python tools/check_pages.py
作者：24001011029 赵雨欣
"""
import io
import os
import re
import glob
from html.parser import HTMLParser

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'source',
        'path', 'circle', 'rect', 'use', 'ellipse', 'line', 'polygon'}


class Checker(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.stack = []
        self.err = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.err.append('行%s：期望 </%s>，实际 </%s>'
                            % (self.getpos()[0],
                               self.stack[-1] if self.stack else '空', tag))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def main():
    os.chdir(BASE)
    files = sorted(glob.glob('*.html'))
    print('共检测到 %d 个页面\n' % len(files))
    bad = 0

    for f in files:
        src = io.open(f, encoding='utf-8').read()
        c = Checker()
        c.feed(src)
        problems = []

        if c.err:
            problems.append('标签闭合：%s' % c.err[:2])
        if c.stack:
            problems.append('未闭合标签：%s' % c.stack[:3])

        miss = [i for i in set(re.findall(r'src="(images/[^"]+)"', src))
                if not os.path.exists(i)]
        if miss:
            problems.append('缺失图片：%s' % miss)

        miss_link = [h for h in set(re.findall(r'href="([^"#]+\.html)"', src))
                     if not os.path.exists(h)]
        if miss_link:
            problems.append('缺失链接：%s' % miss_link)

        if '<script' in src.lower() or 'onclick' in src.lower():
            problems.append('含 JavaScript（要求纯 HTML+CSS）')

        if '24001011029' not in src or '赵雨欣' not in src:
            problems.append('缺少学号 / 姓名署名')

        if problems:
            bad += 1
            print('%s：存在问题' % f)
            for p in problems:
                print('   %s' % p)
        else:
            print('%s：通过' % f)

    print('\n自检结论：%s' % ('全部通过' if bad == 0 else '存在问题，请按提示修改'))


if __name__ == '__main__':
    main()
