/**
 * ai-service.js —— 中华美食街在线客服：平台切换、多轮对话、拒答演示
 * 作者：24001011029 赵雨欣
 */
(function () {
  const $ = (id) => document.getElementById(id);
  const msgsBox = $('msgs');
  const welcome = $('welcome');
  const input = $('input');
  const sendBtn = $('btn-send');
  const platformSelect = $('platform');
  const banner = $('mock-banner');

  const state = {
    sessionId: null,
    sending: false,
    platform: 'ark',
    platforms: []
  };

  /* ---------------- 初始化 ---------------- */
  async function init() {
    bindEvents();
    await loadHealth();
    await loadPlatforms();
  }

  async function loadHealth() {
    try {
      const h = await API.get('/api/health');
      if (h.mock) {
        banner.hidden = false;
        banner.textContent = `本地模拟模式：当前未调用真实大模型（模型名 ${h.model}）。在 backend/.env 填入 LLM_API_KEY 并把 LLM_MOCK 改为 0 即可切换。`;
      }
    } catch (e) {
      banner.hidden = false;
      banner.textContent = '后端服务未连接：请先在 backend 目录执行 npm start。';
      console.error('健康检查失败：', e);
    }
  }

  async function loadPlatforms() {
    try {
      state.platforms = await API.get('/api/ai/platforms');
      platformSelect.innerHTML = '';
      state.platforms.forEach((p) => {
        const opt = document.createElement('option');
        opt.value = p.id;
        opt.textContent = `${p.name} (${p.model})`;
        if (p.id === 'ark') opt.selected = true;
        platformSelect.appendChild(opt);
      });
      if (state.platforms.length === 0) {
        platformSelect.innerHTML = '<option value="">未配置任何平台</option>';
      }
    } catch (e) {
      console.error('加载平台列表失败：', e);
      platformSelect.innerHTML = '<option value="ark">火山引擎方舟</option>';
    }
  }

  /* ---------------- 消息渲染 ---------------- */
  function appendMessage(role, content, scroll = true) {
    const wrap = document.createElement('div');
    wrap.className = 'ai-msg ' + (role === 'user' ? 'ai-msg--user' : 'ai-msg--bot');

    const avatar = document.createElement('span');
    if (role === 'user') {
      avatar.className = 'ai-avatar ai-avatar--img';
      avatar.innerHTML = '<img src="images/avatar03.png" alt="我">';
    } else {
      avatar.className = 'ai-avatar';
      avatar.textContent = '客';
    }

    const bubble = document.createElement('div');
    bubble.className = 'ai-bubble';
    if (role === 'assistant') {
      bubble.classList.add('ai-md');
      bubble.innerHTML = window.renderMarkdown(content);
    } else {
      bubble.textContent = content;
    }

    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    msgsBox.appendChild(wrap);
    if (scroll) scrollBottom();
    return bubble;
  }

  function createPendingBubble() {
    const wrap = document.createElement('div');
    wrap.className = 'ai-msg ai-msg--bot';
    const avatar = document.createElement('span');
    avatar.className = 'ai-avatar';
    avatar.textContent = '客';
    const bubble = document.createElement('div');
    bubble.className = 'ai-bubble ai-md';
    bubble.innerHTML = '<span class="ai-typing"><i></i><i></i><i></i></span>';
    wrap.appendChild(avatar);
    wrap.appendChild(bubble);
    msgsBox.appendChild(wrap);
    scrollBottom();
    return { wrap, bubble };
  }

  function markError(wrap, bubble, text) {
    wrap.classList.add('ai-msg--error');
    bubble.textContent = text;
  }

  function scrollBottom() {
    msgsBox.scrollTop = msgsBox.scrollHeight;
  }

  /* ---------------- 发送 ---------------- */
  async function send() {
    if (state.sending) return;
    const text = input.value.trim();
    if (!text) {
      input.focus();
      return;
    }
    if (welcome && welcome.parentNode) welcome.remove();

    appendMessage('user', text);
    input.value = '';
    autoGrow();

    state.sending = true;
    sendBtn.disabled = true;

    const pending = createPendingBubble();

    try {
      const data = await API.post('/api/ai/service', {
        sessionId: state.sessionId,
        content: text,
        platform: state.platform
      });
      state.sessionId = data.sessionId;
      pending.bubble.innerHTML = window.renderMarkdown(data.reply);
    } catch (e) {
      console.error('[service] 请求失败：', e);
      markError(pending.wrap, pending.bubble, '请求失败：' + e.message);
    } finally {
      state.sending = false;
      sendBtn.disabled = false;
      input.focus();
    }
  }

  /* ---------------- 交互绑定 ---------------- */
  function bindEvents() {
    sendBtn.addEventListener('click', send);

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        send();
      }
    });

    input.addEventListener('input', autoGrow);

    platformSelect.addEventListener('change', (e) => {
      state.platform = e.target.value;
      console.log('[平台切换]', state.platform);
    });

    document.querySelectorAll('#quick button').forEach((btn) => {
      btn.addEventListener('click', () => {
        input.value = btn.dataset.prompt || '';
        input.focus();
        autoGrow();
      });
    });
  }

  function autoGrow() {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 96) + 'px';
  }

  init();
})();
