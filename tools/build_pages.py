# -*- coding: utf-8 -*-
"""
生成抖音 App 界面复刻项目的 8 个页面（纯 HTML + CSS，无 JavaScript）

  ① index.html    首页 · 推荐（全屏视频流）
  ② discover.html 发现 · 搜索（搜索框 + 热榜 + 分类宫格）
  ③ video.html    视频详情 · 评论面板
  ④ message.html  消息（宫格入口 + 选项卡 + 会话列表）
  ⑤ profile.html  个人主页（资料卡 + 选项卡 + 作品栅格）
  ⑥ publish.html  发布（表单控件全家桶）
  ⑦ live.html     直播广场（圆形分类 + 卡片网格）
  ⑧ camera.html   拍摄（取景框 + 工具栏 + 道具条）

运行：python tools/build_pages.py
作者：24001011029 赵雨欣
"""
import io
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# --------------------------------------------------------------- SVG 图标
def svg(paths, fill='none', sw='1.7'):
    return ('<svg viewBox="0 0 24 24" fill="%s" stroke="currentColor" stroke-width="%s" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (fill, sw, paths))


IC_BACK = svg('<path d="M15 5l-7 7 7 7"/>')
IC_MORE = svg('<circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/>'
              '<circle cx="19" cy="12" r="1.5"/>', fill='currentColor', sw='0')
IC_SEARCH = svg('<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/>')
IC_CLOSE = svg('<path d="M6 6l12 12M18 6L6 18"/>')
IC_HEART = svg('<path d="M12 20.3l-1.4-1.3C5.4 14.4 2 11.3 2 7.6 2 4.5 4.4 2 7.4 2c1.7 0 '
               '3.3.8 4.6 2.1C13.3 2.8 14.9 2 16.6 2 19.6 2 22 4.5 22 7.6c0 3.7-3.4 6.8-8.6 '
               '11.4L12 20.3z"/>', fill='currentColor', sw='0')
IC_COMMENT = svg('<path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 9 9 0 0 1-3.8-.8L3 21l1.9-5a8.4 '
                 '8.4 0 0 1-1-4A8.4 8.4 0 0 1 12.5 3 8.4 8.4 0 0 1 21 11.5z"/>')
IC_STAR = svg('<path d="M12 3l2.7 5.6 6.1.8-4.5 4.3 1.1 6.1L12 17l-5.4 2.8 1.1-6.1L3.2 '
              '9.4l6.1-.8L12 3z"/>')
IC_SHARE = svg('<path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/>'
               '<path d="M12 16V4M8 8l4-4 4 4"/>')
IC_MUSIC = svg('<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/>'
               '<circle cx="16.5" cy="16" r="2.5"/>')
IC_PLAY = svg('<path d="M7 5l12 7-12 7z"/>', fill='currentColor', sw='0')
IC_EYE = svg('<path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6-10-6-10-6z"/>'
             '<circle cx="12" cy="12" r="2.6"/>')
IC_PLUS = svg('<path d="M12 5v14M5 12h14"/>', sw='2')
IC_HOME = svg('<path d="M4 11l8-7 8 7v9a1 1 0 0 1-1 1h-5v-6h-4v6H5a1 1 0 0 1-1-1v-9z"/>')
IC_FRIEND = svg('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0"/>'
                '<path d="M16 6.2a3.2 3.2 0 0 1 0 5.6M17.5 20a6 6 0 0 0-2-4.5"/>')
IC_MSG = svg('<path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 9 9 0 0 1-3.8-.8L3 21l1.9-5a8.4 '
             '8.4 0 0 1-1-4A8.4 8.4 0 0 1 12.5 3 8.4 8.4 0 0 1 21 11.5z"/>')
IC_ME = svg('<circle cx="12" cy="8" r="3.6"/><path d="M5 20a7 7 0 0 1 14 0"/>')
IC_FIRE = svg('<path d="M12 3s5 4.2 5 8.4c0 1.7-.9 3-2.2 3.6.3-1.4-.4-3-1.8-4.2 '
              '-.5 2-2 3.4-3.6 3.4-1.9 0-3.4-1.5-3.4-3.6C6 9 9.6 7 12 3z"/>')
IC_LOCATION = svg('<path d="M12 21s-7-5.6-7-11a7 7 0 0 1 14 0c0 5.4-7 11-7 11z"/>'
                  '<circle cx="12" cy="10" r="2.4"/>')
IC_AT = svg('<circle cx="12" cy="12" r="4"/><path d="M16 8v5a3 3 0 0 0 5 2"/>')
IC_FANS = svg('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 8.4-5.5"/>'
              '<path d="M17 8v6M14 11h6"/>')
IC_DOWN = svg('<path d="M12 4v11M7.5 11L12 15.5 16.5 11"/><path d="M4 20h16"/>')
IC_TIME = svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.4 2"/>')
IC_SET = svg('<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.2-1.6l1.9-1.4-1.9-3.3'
             '-2.2.9a7 7 0 0 0-2.7-1.5L13.4 3h-2.8l-.5 2.1a7 7 0 0 0-2.7 1.5l-2.2-.9L3.3 '
             '9l1.9 1.4a7 7 0 0 0 0 3.2L3.3 15l1.9 3.3 2.2-.9a7 7 0 0 0 2.7 1.5l.5 2.1h2.8'
             'l.5-2.1a7 7 0 0 0 2.7-1.5l2.2.9 1.9-3.3-1.9-1.4c.1-.5.2-1.1.2-1.6z"/>')
IC_FLASH = svg('<path d="M13 2L5 14h6l-1 8 8-12h-6l1-8z"/>')
IC_FLIP = svg('<path d="M4 8h10l-3-3M20 16H10l3 3"/>')
IC_FILTER = svg('<path d="M4 7h10M18 7h2M4 17h2M8 17h12"/><circle cx="16" cy="7" r="2.2"/>'
                '<circle cx="6" cy="17" r="2.2"/>')
IC_BEAUTY = svg('<path d="M12 4c2.5 0 2.5 3 2.5 4S13 11 12 11s-2.5-2-2.5-3S9.5 4 12 4z"/>'
                '<path d="M12 11v9M8 15h8"/>')
IC_SPEED = svg('<path d="M4 17a8 8 0 1 1 16 0"/><path d="M12 13l4-3"/>')
IC_TIMER = svg('<circle cx="12" cy="13" r="7"/><path d="M12 9v4l3 2M10 3h4"/>')
IC_PHOTO = svg('<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.5" cy="10" r="1.6"/>'
               '<path d="M4 18l5-5 4 4 3-2 4 3"/>')
IC_TPL = svg('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16M15 4v16"/>')

# 首页推荐页专用图标（对照 App 截图）
IC_HEART_O = svg('<path d="M12 20.3l-1.4-1.3C5.4 14.4 2 11.3 2 7.6 2 4.5 4.4 2 7.4 2c1.7 0 '
                 '3.3.8 4.6 2.1C13.3 2.8 14.9 2 16.6 2 19.6 2 22 4.5 22 7.6c0 3.7-3.4 6.8-8.6 '
                 '11.4L12 20.3z"/>', sw='1.8')          # 描边爱心（未点赞）
IC_COMMENT_F = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
                '<path fill="currentColor" d="M12 2.6c5.3 0 9.5 3.8 9.5 8.6 0 4.7-4.2 8.6-9.5 '
                '8.6-1.1 0-2.1-.2-3.1-.5l-4.4 1.9 1.3-3.9C4 15.9 2.5 13.7 2.5 11.2c0-4.8 '
                '4.2-8.6 9.5-8.6z"/>'
                '<circle cx="8.3" cy="11.2" r="1.15" fill="#111"/>'
                '<circle cx="12" cy="11.2" r="1.15" fill="#111"/>'
                '<circle cx="15.7" cy="11.2" r="1.15" fill="#111"/></svg>')  # 白色气泡+黑点
IC_SHARE_F = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
              '<path fill="currentColor" d="M13.5 3.5l8 6.5-8 6.5v-4.1C7.4 12.7 4.6 15.3 3 19'
              'c0-6.3 3.4-10 10.5-10.7V3.5z"/></svg>')                     # 实心分享箭头
IC_THUMB = svg('<path d="M7 10.5v9M7 10.5L10.4 4c.9 0 1.6.7 1.6 1.6V10h5a2 2 0 0 1 2 2.3l-.9 '
               '5.2a2.2 2.2 0 0 1-2.2 1.8H7"/>')                            # 点赞手势
IC_MENU = svg('<path d="M4 7h16M4 12h16M4 17h16"/>', sw='1.8')            # 汉堡菜单
IC_MOON = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
           '<path fill="currentColor" d="M20.5 14.5A8.5 8.5 0 0 1 9.8 3.8 8.5 8.5 0 1 0 '
           '20.5 14.5z"/></svg>')                                          # 睡眠月亮
IC_SORT = '<img src="images/交换图标.png" alt="">'                     # 首页旁交换图标
IC_CHEV_L = svg('<path d="M14.5 5l-7 7 7 7"/>')                           # 左箭头

# 「我」页专用图标
IC_PERSON_ADD = svg('<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19a5.5 5.5 0 0 1 8.2-4.8"/>'
                    '<path d="M17 8v6M14 11h6"/>')                        # 添加好友
IC_UMBRELLA = svg('<path d="M12 3a9 9 0 0 1 9 9H3a9 9 0 0 1 9-9z"/>'
                  '<path d="M12 12v6a2 2 0 0 0 4 0"/>')                   # 天气伞
IC_PEOPLE = svg('<circle cx="8.5" cy="9" r="2.8"/><circle cx="16" cy="9" r="2.8"/>'
                '<path d="M3.5 19a5 5 0 0 1 10 0M10.5 19a5 5 0 0 1 10 0"/>')  # 访客
IC_COPY = svg('<rect x="9" y="9" width="11" height="11" rx="2"/>'
              '<path d="M5 15V6a2 2 0 0 1 2-2h9"/>')                      # 复制
IC_CART = svg('<circle cx="9.5" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/>'
              '<path d="M3 4h2l2.3 11h10.4L20 8H6"/>')                    # 订单
IC_WALLET = svg('<path d="M4 7a2 2 0 0 1 2-2h12v4"/>'
                '<rect x="3" y="7" width="18" height="12" rx="2"/>'
                '<path d="M15.5 13h2.5"/>')                               # 钱包
IC_BELL = svg('<path d="M12 4a5.5 5.5 0 0 1 5.5 5.5c0 4 1.5 5.5 1.5 5.5H5s1.5-1.5 '
              '1.5-5.5A5.5 5.5 0 0 1 12 4z"/><path d="M10 19a2 2 0 0 0 4 0"/>')  # 预约铃
IC_GRID = svg('<rect x="4" y="4" width="7" height="7" rx="1.5"/>'
              '<rect x="13" y="4" width="7" height="7" rx="1.5"/>'
              '<rect x="4" y="13" width="7" height="7" rx="1.5"/>'
              '<rect x="13" y="13" width="7" height="7" rx="1.5"/>')      # 全部功能
IC_LOCK = svg('<rect x="5" y="10.5" width="14" height="9.5" rx="2"/>'
              '<path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>')                  # 私密锁
IC_BOX = svg('<rect x="3" y="7" width="18" height="13" rx="2"/>'
             '<path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/>')         # 草稿箱

# 「更多」页专用图标
IC_SCAN = svg('<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 '
              '2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><path d="M4 12h16"/>')        # 扫一扫
IC_CARDPK = svg('<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/>'
                '<path d="M7 15h4"/>')                                       # 卡包
IC_LIVE = svg('<rect x="3" y="6" width="18" height="13" rx="2.5"/><path d="M10 11l4 2.5-4 2.5z"/>')
IC_GAME = svg('<path d="M8 10h8a4 4 0 0 1 4 4v2a3 3 0 0 1-5.2 2L13 16H9l-1.8 2A3 3 0 0 1 2 '
              '16v-2a4 4 0 0 1 4-4z"/><path d="M7 13v3M5.5 14.5h3"/>')
IC_FOOD = svg('<path d="M5 4v7a2 2 0 0 0 4 0V4M7 11v9"/><path d="M17 4c-1.6 1.4-2.5 3.4-2.5 '
              '5.5S15.4 14 17 14v6"/>')
IC_MUSIC2 = svg('<circle cx="7" cy="17" r="2.6"/><circle cx="17" cy="15" r="2.6"/>'
                '<path d="M9.6 17V7l9.8-2v12"/>')
IC_CAR = svg('<path d="M4 16h16M5 16l1.6-5.4A2 2 0 0 1 8.5 9h7a2 2 0 0 1 1.9 1.6L19 16"/>'
             '<circle cx="7.5" cy="18" r="1.6"/><circle cx="16.5" cy="18" r="1.6"/>')
IC_PET = svg('<circle cx="7" cy="9" r="2"/><circle cx="12" cy="7" r="2"/><circle cx="17" cy="9" r="2"/>'
             '<path d="M12 11c2.5 0 4.5 2 4.5 4.5S14.5 20 12 20s-4.5-2-4.5-4.5S9.5 11 12 11z"/>')
IC_TRAVEL = svg('<path d="M3 12l9-7 9 7"/><path d="M5 11v9h14v-9"/><path d="M10 20v-5h4v5"/>')
IC_STUDY = svg('<path d="M3 6l9-3 9 3-9 3-9-3z"/><path d="M7 9v5c0 1.7 2.2 3 5 3s5-1.3 5-3V9"/>')

# 状态栏图标
IC_SIGNAL = svg('<path d="M2 17v3M7 14v6M12 10v10M17 6v14"/>', fill='none', sw='2')
IC_WIFI = svg('<path d="M4 9a12 12 0 0 1 16 0M7.5 12.5a7.5 7.5 0 0 1 9 0M11 16a3 3 0 0 1 2 0"/>')

TABBAR = {
    'home': ('index.html', IC_HOME, '首页'),
    'friend': ('discover.html', IC_FRIEND, '发现'),
    'msg': ('message.html', IC_MSG, '消息'),
    'me': ('profile.html', IC_ME, '我'),
}


# --------------------------------------------------------------- 页面骨架
def status_bar():
    return '''<div class="status-bar">
    <span style="display:flex;align-items:center;gap:6px">16:16 %(moon)s</span>
    <span class="status-right">
      %(signal)s%(wifi)s<span class="battery">34</span>
    </span>
  </div>''' % {'moon': IC_MOON, 'signal': IC_SIGNAL, 'wifi': IC_WIFI}


def tabbar(active='home'):
    def item(key):
        href, icon, name = TABBAR[key]
        cls = ' is-active' if key == active else ''
        extra = ''
        if key == 'home' and active == 'home':
            extra = '<span class="tab-sort">%s</span>' % IC_SORT
        if key == 'msg':
            extra = '<span class="tabbar-badge">99+</span>'
        return ('<a class="tabbar-item%s" href="%s">%s<span>%s%s</span></a>'
                % (cls, href, icon, name, extra))

    items = [item('home'), item('friend'),
             '<span class="tabbar-plus"><a href="publish.html" '
             'aria-label="发布">%s</a></span>' % IC_PLUS,
             item('msg'), item('me')]
    return '<nav class="tabbar" aria-label="底部导航">%s</nav>' % '\n    '.join(items)


TPL = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s - 抖音 App 界面复刻 | 24001011029 赵雨欣</title>
<meta name="author" content="24001011029 赵雨欣">
<meta name="description" content="%(title)s · 高级网页设计I 四级项目《网页元素设计》· 抖音 App 界面复刻 · 24001011029 赵雨欣">
<link rel="stylesheet" href="css/common.css">
<link rel="stylesheet" href="css/app.css">
<link rel="stylesheet" href="css/pages.css">
</head>
<body class="page-%(cls)s zyx-app">

<div class="phone">

  %(status)s

  %(body)s

  %(tabbar)s

</div>

<footer class="site-footer">
  <p>24001011029 赵雨欣 · 计算机24010班</p>
</footer>

</body>
</html>
'''


def page(file_name, title, body, cls, note, tab_active='home'):
    html = TPL % {'title': title, 'cls': cls, 'note': note,
                  'status': status_bar(), 'body': body, 'tabbar': tabbar(tab_active)}
    path = os.path.join(BASE, file_name)
    io.open(path, 'w', encoding='utf-8').write(html)
    print('生成页面：%s（%s）' % (file_name, title))


# ================================================================
# ① 首页 · 推荐
# ================================================================
def build_index():
    body = '''<div class="app-body">
    <div class="feed">
      <div class="feed-media">
        <img src="images/cover02.png" alt="推荐视频画面">
      </div>

      <!-- ═══════════════════════════════════════
           网页元素1 核心代码：顶部频道导航
           （汉堡菜单 99+ 徽标 + 横滑频道 tabs 红点 + 搜索）
           作者：24001011029 赵雨欣
      ═══════════════════════════════════════ -->
      <div class="feed-top">
        <a class="feed-menu" href="more.html" aria-label="菜单">
          %(menu)s
          <span class="badge-num">99+</span>
        </a>
        <nav class="feed-tabs hide-scrollbar" aria-label="频道切换">
          <a href="live.html">直播</a>
          <a href="live.html">大连</a>
          <a href="live.html">团购</a>
          <a class="has-dot" href="live.html">关注</a>
          <a class="has-dot" href="live.html">商城</a>
          <a class="is-active" href="index.html">推荐</a>
        </nav>
        <a class="feed-search" href="discover.html" aria-label="搜索">%(search)s</a>
      </div>
      <!-- ══════════ 网页元素1 核心代码 结束 ══════════ -->

      <span class="feed-collapse" aria-hidden="true">%(chevl)s</span>

      <!-- ═══════════════════════════════════════
           网页元素2 核心代码：右侧互动栏
           （头像+关注 / 描边爱心 / 气泡评论 / 实心星 / 分享箭头 / 拍同款圆钮）
           作者：24001011029 赵雨欣
      ═══════════════════════════════════════ -->
      <div class="feed-side">
        <span class="feed-author">
          <span class="avatar avatar--md"><img src="images/avatar03.png" alt="作者头像"></span>
          <span class="feed-follow">%(plus)s</span>
        </span>
        <a class="feed-act" href="video.html">%(heartO)s<b>36.4万</b></a>
        <a class="feed-act" href="video.html">%(commentF)s<b>1.0万</b></a>
        <a class="feed-act" href="video.html">%(star)s<b>6781</b></a>
        <a class="feed-act feed-act--share" href="video.html">%(shareF)s<b>5.6万</b></a>
        <a class="shoot-same" href="camera.html">拍同款</a>
      </div>
      <!-- ══════════ 网页元素2 核心代码 结束 ══════════ -->

      <!-- ═══════════════════════════════════════
           网页元素3 核心代码：左下信息区
           （推荐人数胶囊 + 作者行图文标签 + 文案展开）
           作者：24001011029 赵雨欣
      ═══════════════════════════════════════ -->
      <div class="feed-info">
        <a class="feed-rec-pill" href="video.html">%(thumb)s 共2.4万人推荐<span class="chev">&rsaquo;</span></a>
        <p class="feed-nick">@拽爸吴喊喊（酵父）<span class="feed-type">%(photo)s图文</span></p>
        <p class="feed-text ellipsis">从来不指望她能配合拍出一张完美的...<span class="feed-more">展开</span></p>
      </div>
      <!-- ══════════ 网页元素3 核心代码 结束 ══════════ -->

      <div class="feed-progress"><i></i></div>
    </div>
  </div>''' % {'menu': IC_MENU, 'search': IC_SEARCH, 'chevl': IC_CHEV_L,
               'plus': IC_PLUS, 'heartO': IC_HEART_O, 'commentF': IC_COMMENT_F,
               'star': IC_STAR, 'shareF': IC_SHARE_F, 'thumb': IC_THUMB,
               'photo': IC_PHOTO}

    page('index.html', '首页 · 推荐', body, 'index',
         '全屏视频流：汉堡菜单（99+ 徽标）+ 横滑频道 tabs（红点提示）+ 右侧互动栏（描边爱心/白色气泡/'
         '实心星/分享箭头/拍同款圆钮）+ 左下推荐人数胶囊、图文标签、文案展开',
         'home')


# ================================================================
# ② 发现 · 搜索
# ================================================================
def build_discover():
    hots = [
        ('大连东软信息学院开学季', '热', 'hot-tag', '986.2万'),
        ('校园 vlog 怎么拍才好看', '新', 'hot-tag hot-tag--new', '752.4万'),
        ('这段舞蹈翻跳太绝了', '爆', 'hot-tag hot-tag--boom', '631.8万'),
        ('延时摄影入门教程', '', '', '528.5万'),
        ('深夜食堂治愈系美食', '', '', '470.1万'),
        ('周末去哪儿｜山野徒步', '', '', '412.7万'),
        ('猫咪日常萌宠合集', '热', 'hot-tag', '388.9万'),
        ('计算机专业就业指南', '', '', '305.3万'),
    ]
    hot_items = '\n      '.join('''<li class="hot-item">
        <span class="hot-rank">%(i)d</span>
        <span class="hot-body">
          <span class="hot-title">%(t)s%(tag)s</span>
          <span class="hot-sub">抖音热榜 · 实时更新</span>
        </span>
        <span class="hot-heat">%(heat)s</span>
      </li>''' % {'i': i, 't': t, 'heat': heat,
                  'tag': (' <span class="%s">%s</span>' % (cls, tag)) if tag else ''}
                                for i, (t, tag, cls, heat) in enumerate(hots, 1))

    cats = [(IC_LIVE, '直播', '#FE2C55'), (IC_GAME, '游戏', '#7C4DFF'),
            (IC_FOOD, '美食', '#FF7A00'), (IC_MUSIC2, '音乐', '#25D4EE'),
            (IC_CAR, '汽车', '#2DB872'), (IC_PET, '萌宠', '#F472B6'),
            (IC_TRAVEL, '旅行', '#38BDF8'), (IC_STUDY, '知识', '#FFB020')]
    cat_items = '\n      '.join('''<a class="cat-item" href="live.html">
        <span class="cat-icon" style="background:linear-gradient(135deg,%(c)s,#FF7A00)">%(ic)s</span>
        <span>%(name)s</span>
      </a>''' % {'ic': ic, 'name': name, 'c': c} for ic, name, c in cats)

    picks = [(c, t, p) for c, t, p in [
        ('cover02.png', '深夜食堂探店合集', '12.4万'),
        ('cover03.png', '山野徒步完整路线', '8.7万'),
        ('cover05.png', '舞蹈翻跳教学', '23.1万'),
        ('cover09.png', '校园日常记录', '5.6万'),
    ]]
    pick_items = '\n      '.join('''<a class="pick-card" href="video.html">
        <span class="pick-thumb">
          <img src="images/%(c)s" alt="%(t)s">
          <span class="pick-play">%(play)s%(p)s</span>
        </span>
        <span class="pick-meta ellipsis-2">%(t)s</span>
      </a>''' % {'c': c, 't': t, 'p': p, 'play': IC_PLAY} for c, t, p in picks)

    body = '''<div class="app-body">
    <!-- ═══════════════════════════════════════
         网页元素1 核心代码：搜索框（表单控件 + 按钮）
         作者：24001011029 赵雨欣
    ═══════════════════════════════════════ -->
    <div class="search-bar">
      <span class="search-box">
        %(search)s
        <input type="search" placeholder="搜索你感兴趣的内容" aria-label="搜索">
      </span>
      <button class="btn btn-primary btn-sm" type="button">搜索</button>
    </div>
    <!-- ══════════ 网页元素1 核心代码 结束 ══════════ -->

    <!-- 标签云 -->
    <div class="chip-row hide-scrollbar">
      <span class="chip is-active">猜你想搜</span>
      <span class="chip">校园 vlog</span>
      <span class="chip">延时摄影</span>
      <span class="chip">宿舍好物</span>
      <span class="chip">期末复习</span>
      <span class="chip">大连美食</span>
    </div>

    <div class="divider"></div>

    <!-- ═══════════════════════════════════════
         网页元素2 核心代码：抖音热榜（列表，前三名序号高亮）
         作者：24001011029 赵雨欣
    ═══════════════════════════════════════ -->
    <div class="section-head">
      <h2 class="section-title">抖音热榜</h2>
      <a class="section-more" href="discover.html">完整榜单 &rsaquo;</a>
    </div>
    <ul class="list">
      %(hots)s
    </ul>
    <!-- ══════════ 网页元素2 核心代码 结束 ══════════ -->

    <div class="divider"></div>

    <!-- ═══════════════════════════════════════
         网页元素3 核心代码：分类宫格 + 精选卡片网格（栅格布局）
         作者：24001011029 赵雨欣
    ═══════════════════════════════════════ -->
    <div class="section-head">
      <h2 class="section-title">分类浏览</h2>
    </div>
    <div class="cat-grid">
      %(cats)s
    </div>

    <div class="divider"></div>

    <div class="section-head">
      <h2 class="section-title">为你精选</h2>
      <a class="section-more" href="discover.html">换一批 &rsaquo;</a>
    </div>
    <div class="pick-grid">
      %(picks)s
    </div>
    <!-- ══════════ 网页元素3 核心代码 结束 ══════════ -->
  </div>''' % {'search': IC_SEARCH, 'hots': hot_items,
               'cats': cat_items, 'picks': pick_items}

    page('discover.html', '发现 · 搜索', body, 'discover',
         '搜索框 + 标签云 + 抖音热榜列表（前三名序号高亮）+ 分类宫格 + 精选卡片网格',
         'friend')


# ================================================================
# ③ 视频详情 · 评论面板
# ================================================================
def build_video():
    comments = [
        ('avatar01.png', '抖音小助手', '这个延时也太稳了吧，三脚架用的哪一款？', '2 小时前', '1286', True),
        ('avatar02.png', '爱吃辣的小李', '大连的夜景真的绝，下周就去打卡～', '3 小时前', '642', False),
        ('avatar04.png', '摄影阿雨', '参数分享一下呗，ISO 大概多少？', '5 小时前', '388', False),
        ('avatar05.png', '欣欣向荣', '配乐好听，已加入歌单！', '6 小时前', '215', False),
        ('avatar06.png', '李同学的日常', '学长拍得好专业，求教程', '8 小时前', '96', False),
        ('avatar01.png', '路过的风', '看完想立刻出门拍照了', '10 小时前', '54', False),
    ]
    comment_items = '\n      '.join('''<li class="comment">
        <span class="avatar avatar--sm"><img src="images/%(av)s" alt="%(n)s头像"></span>
        <div class="comment-body">
          <p class="comment-name">%(n)s</p>
          <p class="comment-text">%(t)s</p>
          <div class="comment-foot">
            <span>%(time)s</span>
            <span>回复</span>
            <span class="comment-like%(on)s">%(heart)s%(like)s</span>
          </div>
        </div>
      </li>''' % {'av': av, 'n': n, 't': t, 'time': time, 'like': like,
                  'heart': IC_HEART, 'on': ' is-on' if on else ''}
                                for av, n, t, time, like, on in comments)

    body = '''<div class="app-body" style="background-color:#0b0c12">
    <div class="app-nav">
      <a class="nav-back" href="index.html" aria-label="返回">%(back)s</a>
      <span class="nav-title">@赵雨欣
        <span class="nav-sub">大连 · 城市夜景</span>
      </span>
      <a class="nav-more" href="profile.html" aria-label="更多">%(more)s</a>
    </div>

    <!-- ═══════════════════════════════════════
         网页元素1 核心代码：视频区 + 右侧互动栏
         作者：24001011029 赵雨欣
    ═══════════════════════════════════════ -->
    <div style="position:relative;margin:0 12px 12px;aspect-ratio:9/16;
                border-radius:12px;overflow:hidden">
      <img src="images/cover01.png" alt="视频画面" style="width:100%%;height:100%%;object-fit:cover">
      <div class="feed-side" style="bottom:16px">
        <a class="feed-act is-on" href="video.html">%(heart)s<b>3.2万</b></a>
        <a class="feed-act" href="video.html">%(comment)s<b>4826</b></a>
        <a class="feed-act" href="video.html">%(star)s<b>1.1万</b></a>
      </div>
      <div class="feed-info" style="bottom:14px;right:74px;left:14px">
        <p class="feed-nick">@赵雨欣</p>
        <p class="feed-text">大连的夜景真的很治愈，延时拍了 3 个小时
          <span class="feed-topic">#城市夜景</span>
        </p>
      </div>
    </div>
    <!-- ══════════ 网页元素1 核心代码 结束 ══════════ -->

    <!-- ═══════════════════════════════════════
         网页元素2 核心代码：评论面板（评论列表 + 点赞 / 回复）
         作者：24001011029 赵雨欣
    ═══════════════════════════════════════ -->
    <div class="sheet">
      <div class="sheet-head">
        4826 条评论
        <a class="sheet-close" href="index.html" aria-label="关闭">%(close)s</a>
      </div>

      <ul class="list">
        %(comments)s
      </ul>

      <!-- ═══════════════════════════════════════
           网页元素3 核心代码：底部输入栏（表单控件 + 图标按钮）
           作者：24001011029 赵雨欣
      ═══════════════════════════════════════ -->
      <div class="comment-bar">
        <span class="search-box">
          <input type="text" placeholder="善语结善缘，恶言伤人心" aria-label="写评论">
        </span>
        %(heart)s
        %(star)s
        %(share)s
      </div>
      <!-- ══════════ 网页元素3 核心代码 结束 ══════════ -->
    </div>
    <!-- ══════════ 网页元素2 核心代码 结束 ══════════ -->
  </div>''' % {'back': IC_BACK, 'more': IC_MORE, 'close': IC_CLOSE,
               'heart': IC_HEART, 'comment': IC_COMMENT, 'star': IC_STAR,
               'share': IC_SHARE, 'comments': comment_items}

    page('video.html', '视频详情 · 评论', body, 'video',
         '视频区 + 右侧互动栏 + 评论面板（评论列表、点赞、回复、底部输入栏）',
         'home')


# ================================================================
# ④ 消息
# ================================================================
def build_message():
    entries = [
        (IC_FANS, '粉丝', '99+', 'linear-gradient(135deg,#FE2C55,#FF7A00)'),
        (IC_HEART, '赞', '12', 'linear-gradient(135deg,#7C4DFF,#FE2C55)'),
        (IC_AT, '@我的', '3', 'linear-gradient(135deg,#25D4EE,#2DB872)'),
        (IC_COMMENT, '评论', '8', 'linear-gradient(135deg,#FFB020,#FE2C55)'),
    ]
    entry_items = '\n      '.join('''<a class="msg-entry-item" href="message.html">
        <span class="msg-entry-icon" style="background:%(bg)s">%(ic)s%(dot)s</span>
        <span>%(n)s</span>
      </a>''' % {'ic': ic, 'n': n, 'bg': bg,
                 'dot': ('<span class="msg-dot">%s</span>' % d) if d else ''}
                                for ic, n, d, bg in entries)

    def talk(av, name, msg, time, badge, online=False):
        return '''<li class="list-item">
          <span class="avatar avatar--md%(ring)s"><img src="images/%(av)s" alt="%(n)s头像">%(on)s</span>
          <span class="list-body">
            <span class="list-name">%(n)s</span>
            <span class="list-desc ellipsis">%(m)s</span>
          </span>
          <span class="list-extra">%(t)s%(b)s</span>
        </li>''' % {'av': av, 'n': name, 'm': msg, 't': time, 'ring': '',
                    'on': '<i class="online-dot"></i>' if online else '',
                    'b': ('<span class="badge-num">%s</span>' % badge) if badge else ''}

    interact = '\n        '.join([
        talk('avatar01.png', '抖音小助手', '你的作品《城市夜景》已通过审核', '09:32', '2'),
        talk('avatar04.png', '摄影阿雨', '赞了你的评论', '08:57', ''),
        talk('avatar05.png', '欣欣向荣', '关注了你', '昨天', ''),
        talk('avatar06.png', '李同学的日常', '收藏了你的视频', '昨天', ''),
        talk('avatar02.png', '爱吃辣的小李', '@ 你 快来看这个夜景', '周二', '1'),
    ])
    chat = '\n        '.join([
        talk('avatar03.png', '赵雨欣（我）', '[草稿] 明天去拍日出', '09:41', '', True),
        talk('avatar02.png', '爱吃辣的小李', '周末一起去探店吗？', '09:12', '3', True),
        talk('avatar04.png', '摄影阿雨', '三脚架借你，周五还我就行', '昨天', ''),
        talk('avatar06.png', '李同学的日常', '作业写完了吗', '昨天', ''),
    ])
    notice = '\n        '.join([
        talk('avatar01.png', '系统通知', '账号安全提醒：异地登录已拦截', '今天', '1'),
        talk('avatar01.png', '活动中心', '校园创作者计划开始报名', '昨天', ''),
        talk('avatar01.png', '创作服务', '你的播放量已突破 10 万', '3 天前', ''),
    ])

    body = '''<div class="app-body">
    <div class="app-nav">
      <span class="nav-title">消息</span>
      <a class="nav-more" href="discover.html" aria-label="搜索">%(search)s</a>
    </div>

    <!-- 网页元素：宫格入口（图标 + 文字 + 角标） -->
    <div class="msg-entry">
      %(entries)s
    </div>

    <div class="divider"></div>

    <!-- 网页元素：选项卡（纯 CSS radio :checked + :has()，无 id、无 JavaScript） -->
    <div class="tabswitch">
      <div class="tabswitch-nav">
        <label><input type="radio" name="msg-tab" checked>互动</label>
        <label><input type="radio" name="msg-tab">私信</label>
        <label><input type="radio" name="msg-tab">通知</label>
      </div>

      <div class="panels">
        <div class="panel panel-1">
          <ul class="list">
        %(interact)s
          </ul>
        </div>
        <div class="panel panel-2">
          <ul class="list">
        %(chat)s
          </ul>
        </div>
        <div class="panel panel-3">
          <ul class="list">
        %(notice)s
          </ul>
        </div>
      </div>
    </div>
  </div>''' % {'search': IC_SEARCH, 'entries': entry_items,
               'interact': interact, 'chat': chat, 'notice': notice}

    page('message.html', '消息', body, 'message',
         '宫格入口（带角标）+ 纯 CSS 选项卡（互动 / 私信 / 通知）+ 会话列表（在线点、未读数）',
         'msg')


# ================================================================
# ⑤ 个人主页（对照 App 截图：透明状态栏 + 头图浮层 + 白色面板）
# ================================================================
def build_profile():
    funcs = [(IC_CART, '我的订单', 'publish.html'),
             (IC_TIME, '观看历史', 'discover.html'),
             (IC_WALLET, '我的钱包', 'profile.html'),
             (IC_BELL, '我的预约', 'live.html'),
             (IC_GRID, '全部功能', 'discover.html')]
    func_items = '\n      '.join('''<a class="prof-func" href="%(h)s">
        %(ic)s<span>%(n)s</span>
      </a>''' % {'ic': ic, 'n': n, 'h': h} for ic, n, h in funcs)

    body = '''<div class="app-body">
    <!-- ============================================================
         网页元素：头图 + 悬浮操作层 + 白色资料面板
         作者：24001011029 赵雨欣
    ============================================================ -->
    <div class="prof-hero">
      <img src="images/cover03.png" alt="主页头图">

      <div class="prof-top">
        <a class="ov-pill" href="message.html">%(padd)s好友</a>
        <a class="ov-circle" href="discover.html" aria-label="天气">%(umb)s</a>
        <span class="ov-spacer"></span>
        <a class="ov-pill" href="message.html">%(people)s新访客 17</a>
        <a class="ov-circle" href="discover.html" aria-label="搜索">%(search)s</a>
        <a class="ov-circle" href="discover.html" aria-label="菜单">%(menu)s</a>
      </div>

      <div class="prof-id-row">
        <span class="prof-avatar">
          <img src="images/avatar06.png" alt="我的头像">
          <span class="prof-plus">%(plus)s</span>
        </span>
        <span class="prof-names">
          <p class="prof-nick">☀️ 0119</p>
          <p class="prof-uid">抖音号：ozoo06019 %(copy)s</p>
        </span>
      </div>
    </div>

    <!-- 白色圆角面板：数据 + 编辑主页 -->
    <div class="prof-sheet">
      <div class="prof-stat-row">
        <div class="prof-stats">
          <span><b>248</b>获赞</span>
          <span><b>119</b>互关</span>
          <span><b>505</b>关注</span>
          <span><b>130</b>粉丝</span>
        </div>
        <a class="edit-home-btn" href="publish.html">编辑主页</a>
      </div>

      <p class="prof-emoji">🤟</p>

      <div class="prof-tags">
        <span>辽宁·阜新</span>
        <span>女 · 20岁</span>
      </div>

      <!-- 网页元素：功能图标宫格 -->
      <div class="prof-funcs">
        %(funcs)s
      </div>

      <!-- 网页元素：活动横幅 -->
      <a class="prof-banner" href="live.html">签到集音符 音符兑好礼<span class="go">去签到 &rsaquo;</span></a>

      <!-- 网页元素：内容选项卡（横向滚动，作品选中） -->
      <nav class="prof-tabs" aria-label="内容切换">
        <a class="is-active" href="profile.html">作品</a>
        <a href="profile.html">日常</a>
        <a href="profile.html">推荐</a>
        <a href="profile.html">收藏</a>
        <a href="profile.html">喜欢</a>
        <a href="profile.html">足迹</a>
      </nav>

      <div class="private-row">
        <span class="private-lock">%(lock)s</span>
        私密作品
        <span class="num">17 &rsaquo;</span>
      </div>

      <div class="works-grid">
        <a class="work-card" href="video.html">
          <img src="images/cover09.png" alt="作品封面">
          <span class="draft-tag">%(box)s草稿箱 ·17</span>
        </a>
      </div>
    </div>
  </div>''' % {'padd': IC_PERSON_ADD, 'umb': IC_UMBRELLA, 'people': IC_PEOPLE,
               'search': IC_SEARCH, 'menu': IC_MENU, 'plus': IC_PLUS,
               'copy': IC_COPY, 'funcs': func_items, 'lock': IC_LOCK,
               'box': IC_BOX}

    page('profile.html', '我', body, 'profile',
         '透明状态栏 + 头图悬浮操作层（好友/新访客胶囊、搜索/菜单圆钮）+ 大头像与抖音号 + '
         '白色面板（数据区/编辑主页/标签/功能宫格/签到横幅/内容选项卡/私密作品行/草稿箱角标）',
         'me')


# ================================================================
# ⑥ 发布（表单控件全家桶）
# ================================================================
def build_publish():
    topics = ['#城市夜景', '#延时摄影', '#大连', '#校园生活', '#摄影教程']
    topic_items = '\n      '.join(
        '<span class="chip%s">%s</span>' % (' is-active' if i == 0 else '', t)
        for i, t in enumerate(topics))

    body = '''<div class="app-body">
    <div class="app-nav">
      <a class="nav-back" href="index.html" aria-label="返回">%(back)s</a>
      <span class="nav-title">发布视频</span>
      <a class="nav-more" href="publish.html">草稿箱</a>
    </div>

    <!-- 网页元素：封面预览（上传区） -->
    <div class="pub-preview">
      <img src="images/cover01.png" alt="视频封面">
      <p class="pub-cover-tip">点击更换封面 · 建议竖版 9:16，大小不超过 200MB</p>
    </div>

    <!-- 网页元素：表单（input / textarea / chips / select / radio / checkbox / switch） -->
    <div class="pub-card">
      <div class="field">
        <label class="field-block">
          <span class="field-label">标题</span>
          <input class="input" type="text" maxlength="55"
                 value="大连的夜景真的很治愈，延时拍了 3 个小时" placeholder="添加标题，让更多人看到">
          <span class="form-tip field-tip">还可以输入 23 个字符</span>
        </label>
      </div>

      <div class="field">
        <span class="field-label">添加话题</span>
        <div class="pub-topic-row" style="padding:0;flex-wrap:wrap">
          %(topics)s
        </div>
      </div>

      <div class="field">
        <label class="field-block">
          <span class="field-label">简介</span>
          <textarea class="textarea" rows="3"
                    placeholder="补充更多细节，让作品更容易被推荐">拍摄设备：手机 + 三脚架，延时 3 小时，后期调色用了城市夜景预设。</textarea>
        </label>
      </div>

      <div class="field">
        <label class="field-block">
          <span class="field-label">位置</span>
          <span class="search-box" style="border:1px solid var(--dy-border);background:rgba(255,255,255,.06)">
            %(loc)s
            <input type="text" value="辽宁省大连市 · 星海湾" aria-label="位置">
          </span>
        </label>
      </div>
    </div>

    <div class="pub-card">
      <div class="field">
        <span class="field-label">可见范围</span>
        <div class="radio-group">
          <label class="radio"><input type="radio" name="scope" checked>公开</label>
          <label class="radio"><input type="radio" name="scope">好友可见</label>
          <label class="radio"><input type="radio" name="scope">仅自己</label>
        </div>
      </div>

      <div class="field">
        <span class="field-label">发布时间</span>
        <div class="select-group" style="display:flex;gap:10px">
          <select class="select" aria-label="日期">
            <option>今天</option>
            <option selected>明天</option>
            <option>后天</option>
          </select>
          <select class="select" aria-label="时间">
            <option>18:00</option>
            <option selected>20:00</option>
            <option>22:00</option>
          </select>
        </div>
      </div>
    </div>

    <div class="pub-card">
      <div class="pub-row">
        <span>
          <span class="pub-row-title">允许他人下载</span>
          <span class="pub-row-desc">关闭后他人无法保存你的视频</span>
        </span>
        <label class="checkbox"><input type="checkbox" checked></label>
      </div>
      <div class="pub-row">
        <span>
          <span class="pub-row-title">允许他人合拍</span>
          <span class="pub-row-desc">开启后可与你的作品同框互动</span>
        </span>
        <label class="switch">
          <input type="checkbox" checked>
          <span class="switch-track"></span>
        </label>
      </div>
      <div class="pub-row">
        <span>
          <span class="pub-row-title">定时发布</span>
          <span class="pub-row-desc">按上面选择的时间自动发布</span>
        </span>
        <label class="switch">
          <input type="checkbox">
          <span class="switch-track"></span>
        </label>
      </div>
    </div>

    <div class="pub-foot">
      <button class="btn btn-gray" type="reset">存草稿</button>
      <a class="btn btn-primary" href="profile.html">立即发布</a>
    </div>
  </div>''' % {'back': IC_BACK, 'loc': IC_LOCATION, 'topics': topic_items}

    page('publish.html', '发布', body, 'publish',
         '表单元素合集：输入框、文本域、话题标签、下拉框、单选组、复选框、纯 CSS 开关、按钮组',
         'plus')


# ================================================================
# ⑦ 直播广场
# ================================================================
def build_live():
    cats = [(IC_LIVE, '全部'), (IC_GAME, '游戏'), (IC_FOOD, '美食'), (IC_MUSIC2, '音乐'),
            (IC_CAR, '汽车'), (IC_PET, '萌宠'), (IC_TRAVEL, '旅行'), (IC_STUDY, '知识')]
    cat_items = '\n      '.join('''<a class="live-cat-item" href="live.html">
        <span class="live-cat-icon">%(ic)s</span>
        <span>%(n)s</span>
      </a>''' % {'ic': ic, 'n': n} for ic, n in cats)

    def cards(items):
        return '\n      '.join('''<a class="live-card" href="video.html">
        <span class="live-thumb">
          <img src="images/%(c)s" alt="%(t)s">
          <span class="live-tag"><i></i>直播中</span>
          <span class="live-view">%(eye)s%(v)s</span>
        </span>
        <span class="live-info">
          <span class="live-title ellipsis-2">%(t)s</span>
          <span class="live-anchor">
            <span class="avatar avatar--xs"><img src="images/%(av)s" alt=""></span>%(a)s
          </span>
        </span>
      </a>''' % {'c': c, 't': t, 'v': v, 'av': av, 'a': a, 'eye': IC_EYE}
                                    for c, t, v, av, a in items)

    rec = [('cover02.png', '深夜食堂｜一起云吃饭聊天中', '2.3万', 'avatar02.png', '爱吃辣的小李'),
           ('cover05.png', '舞蹈房日常练习，随缘点歌', '1.8万', 'avatar04.png', '摄影阿雨'),
           ('cover10.png', '深夜电台｜点歌连麦进行中', '9865', 'avatar05.png', '欣欣向荣'),
           ('cover03.png', '户外徒步实况，路况直播', '7421', 'avatar06.png', '李同学的日常'),
           ('cover04.png', '猫咖营业中，云吸猫专场', '6520', 'avatar01.png', '抖音小助手'),
           ('cover09.png', '期末复习陪伴直播', '4387', 'avatar03.png', '赵雨欣')]
    follow = [('cover01.png', '城市夜景延时拍摄现场', '1.1万', 'avatar03.png', '赵雨欣'),
              ('cover08.png', '旅行 vlog 剪辑过程直播', '5233', 'avatar04.png', '摄影阿雨')]
    plaza = [('cover06.png', '数码开箱｜新机实测', '1.5万', 'avatar06.png', '李同学的日常'),
             ('cover07.png', '手作木工现场教学', '8210', 'avatar02.png', '爱吃辣的小李'),
             ('cover03.png', '山野露营实况', '6104', 'avatar05.png', '欣欣向荣'),
             ('cover09.png', '校园歌手大赛直播', '3985', 'avatar01.png', '抖音小助手')]

    body = '''<div class="app-body">
    <div class="app-nav">
      <span class="nav-title">直播广场</span>
      <a class="nav-more" href="discover.html" aria-label="搜索">%(search)s</a>
    </div>

    <!-- 网页元素：圆形图标横向滚动分类 -->
    <div class="live-cat hide-scrollbar">
      %(cats)s
    </div>

    <div class="divider"></div>

    <!-- 网页元素：选项卡 + 卡片网格（直播中角标带呼吸动画） -->
    <div class="tabswitch">
      <div class="tabswitch-nav">
        <label><input type="radio" name="live-tab" checked>推荐</label>
        <label><input type="radio" name="live-tab">关注</label>
        <label><input type="radio" name="live-tab">广场</label>
      </div>

      <div class="panels">
        <div class="panel panel-1">
          <div class="live-grid">
        %(rec)s
          </div>
        </div>
        <div class="panel panel-2">
          <div class="live-grid">
        %(follow)s
          </div>
        </div>
        <div class="panel panel-3">
          <div class="live-grid">
        %(plaza)s
          </div>
        </div>
      </div>
    </div>
  </div>''' % {'search': IC_SEARCH, 'cats': cat_items,
               'rec': cards(rec), 'follow': cards(follow), 'plaza': cards(plaza)}

    page('live.html', '直播广场', body, 'live',
         '圆形分类图标横向滚动 + 纯 CSS 选项卡（推荐 / 关注 / 广场）+ 直播卡片网格（直播中呼吸角标、在线人数）',
         'home')


# ================================================================
# ⑧ 拍摄
# ================================================================
def build_camera():
    tools = [(IC_FILTER, '滤镜'), (IC_BEAUTY, '美化'), (IC_SPEED, '速度'), (IC_TIMER, '倒计时')]
    tool_items = '\n      '.join('''<span class="cam-tool">
        %(ic)s<span>%(n)s</span>
      </span>''' % {'ic': ic, 'n': n} for ic, n in tools)

    props = ['原图', '夜景', '胶片', '日系', '黑白', '慢动作', '分屏', '倒放']
    prop_items = '\n      '.join(
        '<span class="chip%s">%s</span>' % (' is-active' if i == 1 else '', p)
        for i, p in enumerate(props))

    body = '''<div class="app-body">
    <!-- ============================================================
         网页元素：拍摄界面（取景框 + 工具栏 + 道具条 + 圆形快门）
         作者：24001011029 赵雨欣
    ============================================================ -->
    <div class="feed" style="height:100%%">
      <div class="cam-view">
        <img src="images/cover01.png" alt="取景画面">
      </div>

      <div class="cam-top">
        <a href="index.html" aria-label="关闭">%(close)s</a>
        <span style="display:flex;gap:16px">
          %(flash)s
          %(flip)s
          %(set)s
        </span>
      </div>

      <div class="cam-effect">
        <span>原片</span>
        <span class="is-on">夜景</span>
        <span>慢动作</span>
      </div>

      <div class="cam-side">
        %(tools)s
      </div>

      <div class="cam-bottom">
        <div class="chip-row hide-scrollbar" style="padding:0 0 12px">
          %(props)s
        </div>

        <div class="cam-shoot">
          <span class="cam-album">
            <span>%(photo)s</span>
            <span>相册</span>
          </span>
          <a class="cam-ring" href="publish.html" aria-label="开始拍摄"><i></i></a>
          <span class="cam-album">
            <span>%(tpl)s</span>
            <span>模板</span>
          </span>
        </div>
      </div>

      <div class="feed-progress"><i style="width:0"></i></div>
    </div>
  </div>''' % {'close': IC_CLOSE, 'flash': IC_FLASH, 'flip': IC_FLIP, 'set': IC_SET,
               'tools': tool_items, 'props': prop_items,
               'photo': IC_PHOTO, 'tpl': IC_TPL}

    page('camera.html', '拍摄', body, 'camera',
         '取景预览 + 顶部工具栏 + 右侧竖排工具 + 特效切换 + 道具横向标签 + 圆形快门按钮',
         'plus')


# ================================================================
# ⑨ 更多页（对照 App 截图：浅色主题）
# ================================================================
def build_more():
    minis = [('mini-01.png', '小美AI生活'), ('mini-02.png', '抖音严选会员'),
             ('mini-03.png', '猫耳电台'), ('mini-04.png', '亲亲唐品品'),
             ('mini-05.png', '躲猫猫大战'), ('mini-06.png', '魅力达人')]
    mini_items = '\n      '.join('''<a class="mini-item" href="discover.html">
        <span class="mini-ic"><img src="images/%(f)s" alt="%(n)s图标"></span>
        <span class="ellipsis">%(n)s</span>
      </a>''' % {'f': f, 'n': n} for f, n in minis)

    visits = [('avatar01.png', '山城小吃'), ('avatar02.png', 'r'),
              ('avatar04.png', '阿雨'), ('avatar05.png', '欣欣')]
    visit_items = '\n      '.join('''<a class="visit-item" href="profile.html">
        <span class="avatar avatar--md"><img src="images/%(av)s" alt=""></span>
        <span class="ellipsis">%(n)s</span>
      </a>''' % {'av': av, 'n': n} for av, n in visits)

    funcs = [('🕐', '观看历史'), ('📺', '直播中心'), ('💬', '帮助反馈'),
             ('📝', '我的草稿'), ('✨', '创作者中心'), ('📡', '直播广场')]
    func_items = '\n      '.join('''<a class="mini-item" href="discover.html">
        <span class="mini-ic">%(e)s</span>
        <span class="ellipsis">%(n)s</span>
      </a>''' % {'e': e, 'n': n} for e, n in funcs)

    body = '''<div class="app-body">
    <div class="more-inner">
      <!-- 网页元素：个人信息卡（头像 + 姓名 + 抖音号 + 班级） -->
      <div class="more-user">
        <span class="avatar avatar--lg"><img src="images/avatar06.png" alt="我的头像"></span>
        <div class="more-user-info">
          <b>赵雨欣</b>
          <span>抖音号：24001011029</span>
          <span>计算机24010班</span>
        </div>
      </div>

      <!-- 网页元素：天气区 + 设置入口 -->
      <div class="more-head">
        <div class="more-weather">
          <b>19°</b>
          <span>晴 大连</span>
        </div>
        <a class="more-set" href="publish.html">%(set)s设置</a>
      </div>

      <!-- 网页元素：快捷入口（深色圆角图标） -->
      <div class="more-quick">
        <a class="mq-item" href="discover.html"><span class="mq-icon">%(scan)s</span>扫一扫</a>
        <a class="mq-item" href="profile.html"><span class="mq-icon">%(wallet)s</span>我的钱包</a>
        <a class="mq-item" href="profile.html"><span class="mq-icon">%(card)s</span>卡包</a>
      </div>

      <!-- 网页元素：通知消息卡片列表 -->
      <section class="more-sec">
        <div class="more-sec-head">
          <h2>通知消息</h2>
          <a class="more-all" href="message.html">全部通知 <span class="badge-num">99+</span></a>
        </div>
        <div class="notice-card">
          <a class="notice-row" href="message.html">
            <span class="notice-ic notice-ic--music">%(musicNote)s</span>
            <span class="notice-txt ellipsis"><b>特色服务</b>：音符等待您提醒</span>
            <span class="notice-time">09:36</span>
          </a>
          <a class="notice-row" href="message.html">
            <span class="notice-ic notice-ic--pay">¥</span>
            <span class="notice-txt ellipsis"><b>支付助手</b>：支付成功 ¥55.99</span>
            <span class="notice-time">22:49</span>
          </a>
        </div>
      </section>

      <!-- 网页元素：小程序宫格 -->
      <section class="more-sec">
        <div class="more-sec-head">
          <h2>常用小程序</h2>
          <a class="more-all" href="discover.html">全部 &rsaquo;</a>
        </div>
        <div class="mini-grid">
      %(minis)s
        </div>
      </section>

      <!-- 网页元素：常访问的人（头像行） -->
      <section class="more-sec">
        <div class="more-sec-head">
          <h2>常访问的人</h2>
          <a class="more-all" href="profile.html">全部 &rsaquo;</a>
        </div>
        <div class="visit-row">
      %(visits)s
        </div>
      </section>

      <!-- 网页元素：常用功能宫格 -->
      <section class="more-sec">
        <div class="more-sec-head">
          <h2>常用功能</h2>
        </div>
        <div class="mini-grid">
      %(funcs)s
        </div>
      </section>
    </div>
  </div>''' % {'set': IC_SET, 'scan': IC_SCAN, 'wallet': IC_WALLET,
               'card': IC_CARDPK, 'musicNote': IC_MUSIC,
               'minis': mini_items, 'visits': visit_items, 'funcs': func_items}

    page('more.html', '更多', body, 'more',
         '浅色主题：天气与设置、扫一扫/钱包/卡包快捷入口、通知消息卡片、常用小程序宫格、'
         '常访问的人、常用功能宫格',
         'me')


def main():
    build_index()
    build_discover()
    build_video()
    build_message()
    build_profile()
    build_more()
    build_publish()
    build_live()
    build_camera()
    print('\n共生成 9 个页面，样式文件：css/common.css + css/app.css + css/pages.css')


if __name__ == '__main__':
    main()
