# -*- coding: utf-8 -*-
"""核对项目要求：无 id 选择器 / 类名含姓名缩写 / 学号姓名覆盖 / 全局 CSS"""
import io
import glob
import re

print('== 1. HTML 中的 id 属性 ==')
for f in sorted(glob.glob('*.html')):
    s = io.open(f, encoding='utf-8').read()
    ids = re.findall(r'id="[^"]+"', s)
    fors = re.findall(r'for="[^"]+"', s)
    print('%-16s id:%s for:%s' % (f, ids or '无', fors or '无'))

css = ''
for f in ('css/common.css', 'css/app.css', 'css/pages.css'):
    css += io.open(f, encoding='utf-8').read()

print('\n== 2. CSS 中的 #id 选择器 ==')
# id 选择器特征是「#名称」后紧跟声明块「{」；十六进制颜色不会后跟「{」
sel = re.findall(r'#[A-Za-z][\w-]*(?=\s*\{)', css)
print(sel or '无（全站 0 个 id 选择器）')

print('\n== 3. 类名含姓名缩写 zyx ==')
print('CSS .zyx-app 规则数:', len(re.findall(r'\.zyx-app', css)))
print('HTML body zyx-app 页面数:',
      sum(1 for f in glob.glob('*.html') if 'zyx-app' in io.open(f, encoding='utf-8').read()))

print('\n== 4. 学号 / 姓名覆盖 ==')
for f in sorted(glob.glob('*.html')):
    s = io.open(f, encoding='utf-8').read()
    print('%-16s 学号:%s 姓名:%s' % (f, '24001011029' in s, '赵雨欣' in s))
