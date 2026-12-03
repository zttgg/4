# -*- coding: utf-8 -*-
"""生成四级项目2图标一比一还原对比报告"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
import os

BASE = r'C:\Users\Lenovo\Desktop\高级网页四级项目\24001011029-赵雨欣'
SHOTS = os.path.join(BASE, 'screenshots')
OUT = r'C:\Users\Lenovo\Desktop\高级网页四级项目\24001011029赵雨欣四级项目2.docx'

doc = Document()

# 页面设置
for section in doc.sections:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# 全局样式
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.first_line_indent = Pt(24)

def add_heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.bold = True
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    run.font.size = Pt(16 if level == 1 else 14)
    run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_body(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(12)
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    return p

def add_image(path, width_cm=14, caption=''):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
        if caption:
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.first_line_indent = Pt(0)
            cap.paragraph_format.space_before = Pt(4)
            cap.paragraph_format.space_after = Pt(12)
            crun = cap.add_run(caption)
            crun.font.size = Pt(10.5)
            crun.font.name = 'Times New Roman'
            crun._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ========== 标题 ==========
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.first_line_indent = Pt(0)
title.paragraph_format.space_before = Pt(30)
title.paragraph_format.space_after = Pt(20)
trun = title.add_run('《高级网页设计I》')
trun.bold = True
trun.font.size = Pt(20)
trun.font.name = 'Times New Roman'
trun._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

title2 = doc.add_paragraph()
title2.alignment = WD_ALIGN_PARAGRAPH.CENTER
title2.paragraph_format.first_line_indent = Pt(0)
title2.paragraph_format.space_after = Pt(30)
trun2 = title2.add_run('图标一比一还原对比报告')
trun2.bold = True
trun2.font.size = Pt(16)
trun2.font.name = 'Times New Roman'
trun2._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

# 信息表
info = doc.add_table(rows=4, cols=2)
info.style = 'Table Grid'
data = [('学　号', '24001011029'), ('姓　名', '赵雨欣'), ('班　级', '24010班'), ('项目选题', '抖音 App 底部导航栏图标一比一还原')]
for i, (k, v) in enumerate(data):
    for j, txt in enumerate([k, v]):
        cell = info.rows[i].cells[j]
        cell.text = ''
        p = cell.paragraphs[0]
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(txt)
        run.font.size = Pt(12)
        run.font.name = 'Times New Roman'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.bold = (j == 0)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

doc.add_page_break()

# ========== 一、原图 ==========
add_heading('一、抖音 App 下导航原图')
add_body('抖音 App 移动端底部导航栏共包含五个选项卡：首页、朋友、发布、消息、我。'
         '其中中间"发布"按钮采用白色圆角矩形底块加青红双色渐变描边的突出设计，'
         '选中态图标与文字为纯白色，未选中态为半透明灰色，整体导航栏背景为深黑色（#161616）。'
         '各图标均为填充风格（Fill），而非轮廓风格（Stroke）。')
add_image(os.path.join(SHOTS, 'original-nav.png'), width_cm=12, caption='图1  抖音 App 底部导航原图参考')

# ========== 二、实现图 ==========
add_heading('二、实现图（浏览器开发者工具手机模式）')
add_body('在 Microsoft Edge 浏览器中按 F12 打开开发者工具，点击设备模拟按钮（Toggle Device Toolbar），'
         '将视口设置为 400×843（移动端尺寸），页面在手机模式下的运行效果如下图所示。'
         '截图完整包含浏览器地址栏 URL，可验证页面本地路径。')
add_image(os.path.join(SHOTS, 'implemented-nav.png'), width_cm=15, caption='图2  开发者工具手机模式下的实现效果图（含 URL）')

# ========== 三、图标对比 ==========
add_heading('三、图标一比一还原对比')
add_body('本次还原将底部导航图标从原轮廓风格（Stroke）改为填充风格（Fill），与抖音 App 原生图标保持一致。'
         '具体还原要点如下：')

# 对比表
cmp_table = doc.add_table(rows=6, cols=3)
cmp_table.style = 'Table Grid'
cmp_data = [
    ('选项卡', '还原要点', '实现方式'),
    ('首页', '填充式房子图标，选中态白色加粗', 'SVG path fill: currentColor'),
    ('朋友', '双人填充图标，未选中态灰色', 'SVG 双人轮廓填充'),
    ('发布', '白色圆角方块 + 青红渐变描边', 'CSS linear-gradient 双色背景 + 白色块'),
    ('消息', '填充气泡图标 + 99% 红点徽标', 'SVG 气泡填充 + 红色 badge'),
    ('我', '填充人物头像图标', 'SVG 人物轮廓填充'),
]
for i, row in enumerate(cmp_data):
    for j, txt in enumerate(row):
        cell = cmp_table.rows[i].cells[j]
        cell.text = ''
        p = cell.paragraphs[0]
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(txt)
        run.font.size = Pt(10.5)
        run.font.name = 'Times New Roman'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        if i == 0:
            run.bold = True
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

# ========== 四、核心代码 ==========
add_heading('四、核心代码')
add_body('1. CSS 样式（app.css 底部导航部分）：')

code_css = """.tabbar {
  position: absolute; bottom: 0; left: 0; right: 0;
  display: flex; align-items: center;
  height: 50px; background: #000;
  border-top: 1px solid rgba(255,255,255,.08);
}
.tabbar-item {
  flex: 1; display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  gap: 2px; font-size: 11px;
  color: rgba(255,255,255,.5);
}
.tabbar-item > svg {
  display: block; width: 22px; height: 22px;
  fill: currentColor; stroke: none;
}
.tabbar-item.is-active { color: #fff; font-weight: 600; }
/* 发布按钮：青红渐变 + 白色块 */
.tabbar-plus a {
  width: 46px; height: 30px; border-radius: 8px;
  background: #fff; color: #161823;
}
.tabbar-plus a::before { left: -2px; background: #25f4ee; }
.tabbar-plus a::after  { left: 2px;  background: #fe2c55; }"""

p_code = doc.add_paragraph()
p_code.paragraph_format.first_line_indent = Pt(0)
p_code.paragraph_format.left_indent = Pt(12)
p_code.paragraph_format.line_spacing = 1.15
for line in code_css.split('\n'):
    run = p_code.add_run(line + '\n')
    run.font.size = Pt(9)
    run.font.name = 'Consolas'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_body('2. HTML 结构（index.html 底部导航部分）：')

code_html = """<!-- 抖音下导航  学号：24001011029  姓名：赵雨欣 -->
<nav class="tabbar">
  <a class="tabbar-item is-active" href="index.html">
    <svg viewBox="0 0 24 24"><path d="M12 3.2 3.5 11..."/></svg>
    <span>首页</span>
  </a>
  <a class="tabbar-item" href="discover.html">
    <svg viewBox="0 0 24 24"><path d="M16 11a3.5..."/></svg>
    <span>朋友</span>
  </a>
  <span class="tabbar-plus">
    <a href="publish.html">
      <svg viewBox="0 0 24 24"><path d="M19 13h-6v6..."/></svg>
    </a>
  </span>
  <a class="tabbar-item" href="message.html">
    <svg viewBox="0 0 24 24"><path d="M12 2.6c5.3..."/></svg>
    <span>消息<span class="tabbar-badge">99+</span></span>
  </a>
  <a class="tabbar-item" href="profile.html">
    <svg viewBox="0 0 24 24"><path d="M12 12a4 4..."/></svg>
    <span>我</span>
  </a>
</nav>"""

p_code2 = doc.add_paragraph()
p_code2.paragraph_format.first_line_indent = Pt(0)
p_code2.paragraph_format.left_indent = Pt(12)
p_code2.paragraph_format.line_spacing = 1.15
for line in code_html.split('\n'):
    run = p_code2.add_run(line + '\n')
    run.font.size = Pt(8)
    run.font.name = 'Consolas'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ========== 项目总结 ==========
add_heading('五、项目总结')
add_body('本次图标一比一还原项目，将抖音 App 底部导航栏的五个图标从轮廓风格调整为填充风格，'
         '并使用 SVG 矢量图标方式实现，保证了在不同分辨率下图标的清晰度。')
add_body('主要收获：第一，深入理解了 SVG 图标 fill 与 stroke 的区别。抖音原生图标采用填充风格，'
         '通过 CSS 的 fill: currentColor 可以让图标颜色跟随文字颜色自动变化，选中态和未选中态只需改变文字颜色即可。')
add_body('第二，掌握了抖音标志性的青红渐变发布按钮的纯 CSS 实现。通过伪元素 ::before 和 ::after '
         '分别设置青色（#25f4ee）和红色（#fe2c55）背景，叠加在白色圆角方块下方，模拟出错位描边的品牌视觉效果。')
add_body('第三，学会了使用浏览器开发者工具的设备模拟模式进行移动端调试。F12 打开开发者工具后，'
         '点击 Toggle Device Toolbar 按钮即可切换到手机视口模式，方便测试不同屏幕尺寸下的布局效果。')
add_body('本次项目使用了 AI 辅助工具（豆包）进行 SVG 路径生成和 CSS 代码编写，'
         'AI 帮助快速生成了填充风格的 SVG path 数据，本人在此基础上进行了样式调整、布局优化和对比验证。')

doc.save(OUT)
print(f'Report saved: {OUT}')
