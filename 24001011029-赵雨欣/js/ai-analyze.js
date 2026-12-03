/**
 * ai-analyze.js —— 抖音评论情感分析：批量调用后端，渲染结构化结果与原始 JSON
 * 作者：24001011029 赵雨欣
 */
(function () {
  const $ = (id) => document.getElementById(id);
  const input = $('comments');
  const results = $('results');
  const progress = $('progress');
  const analyzeBtn = $('btn-analyze');
  const banner = $('mock-banner');
  const historyBox = $('history');

  const SAMPLE = `物流太慢了，等了六天才到，不过衣服质量是真的好，版型也显瘦。
笑死，这就是你们说的次日达？包装都压烂了，客服还一直已读不回。
姐妹们这个粉底真的可以，上脸通透不假白，已经回购第二瓶了。
直播间说的赠品呢？收到货只有主体，客服说活动结束了，有点失望。`;

  const SENTIMENT = {
    positive: { label: '正面', cls: 'ai-tag--positive' },
    neutral: { label: '中性', cls: 'ai-tag--neutral' },
    negative: { label: '负面', cls: 'ai-tag--negative' }
  };

  async function init() {
    $('btn-analyze').addEventListener('click', analyzeAll);
    $('btn-sample').addEventListener('click', () => {
      input.value = SAMPLE;
    });
    $('btn-clear').addEventListener('click', () => {
      input.value = '';
      results.innerHTML = '';
      progress.textContent = '';
    });

    try {
      const h = await API.get('/api/health');
      if (h.mock) {
        banner.hidden = false;
        banner.textContent = `本地模拟模式：当前未调用真实大模型（模型名 ${h.model}）。在 backend/.env 填入 LLM_API_KEY 并把 LLM_MOCK 改为 0 即可切换。`;
      }
    } catch (e) {
      banner.hidden = false;
      banner.textContent = '后端服务未连接：请先在 backend 目录执行 npm start。';
    }

    loadHistory();
  }

  async function analyzeAll() {
    const lines = input.value
      .split(/\n/)
      .map((t) => t.trim())
      .filter(Boolean);

    if (!lines.length) {
      progress.textContent = '请先输入评论';
      return;
    }
    if (lines.length > 20) {
      progress.textContent = '每次最多 20 条';
      return;
    }

    analyzeBtn.disabled = true;
    results.innerHTML = '';
    let done = 0;

    for (const line of lines) {
      progress.textContent = `分析中 ${done + 1}/${lines.length}`;
      try {
        const data = await API.post('/api/ai/analyze', { text: line });
        results.appendChild(renderCard(data));
        done += 1;
      } catch (e) {
        console.error('分析失败：', e);
        const err = document.createElement('div');
        err.className = 'ai-result';
        err.innerHTML = `<p style="font-size:13px">「${escapeText(line)}」分析失败：${escapeText(e.message)}</p>`;
        results.appendChild(err);
      }
      progress.textContent = `已完成 ${done}/${lines.length}`;
    }

    analyzeBtn.disabled = false;
    progress.textContent = `完成 ${done}/${lines.length} 条`;
    loadHistory();
  }

  function escapeText(str) {
    const d = document.createElement('div');
    d.textContent = str;
    return d.innerHTML;
  }

  function renderCard(data) {
    const a = data.analysis || {};
    const s = SENTIMENT[a.sentiment] || SENTIMENT.neutral;
    const card = document.createElement('div');
    card.className = 'ai-result';

    const head = document.createElement('div');
    head.className = 'ai-result-head';
    const p = document.createElement('p');
    p.textContent = data.raw_text;
    const tag = document.createElement('span');
    tag.className = 'ai-tag ' + s.cls;
    tag.textContent = s.label;
    head.appendChild(p);
    head.appendChild(tag);
    card.appendChild(head);

    const pct = Math.round((a.confidence || 0) * 100);
    const metrics = document.createElement('div');
    metrics.className = 'ai-metrics';
    metrics.innerHTML =
      `<span>置信度 ${pct}%</span><span class="ai-bar"><i style="width:${pct}%"></i></span>` +
      `<span>${data.latency_ms}ms · 尝试 ${data.attempts} 次${data.source === 'fallback' ? ' · 兜底' : ''}</span>`;
    card.appendChild(metrics);

    card.appendChild(field('评价维度', (a.aspects || []).map((x) => tagOf(x))));
    card.appendChild(
      field(
        '实体',
        (a.entities || []).map((e) => tagOf(`${e.name}（${e.type}）`))
      )
    );
    card.appendChild(field('一句话摘要', [tagOf(a.summary || '')]));

    if (a.need_review) {
      const review = document.createElement('div');
      review.className = 'ai-field';
      review.innerHTML = '<span class="ai-review">需要人工复核</span>';
      card.appendChild(review);
    }

    const details = document.createElement('details');
    details.className = 'ai-json';
    details.innerHTML =
      '<summary>查看结构化 JSON 与模型原始输出</summary>' +
      `<pre>${escapeText(JSON.stringify(a, null, 2))}</pre>` +
      `<pre>${escapeText(data.raw_output || '')}</pre>`;
    card.appendChild(details);

    return card;
  }

  function field(label, nodes) {
    const row = document.createElement('div');
    row.className = 'ai-field';
    const name = document.createElement('span');
    name.textContent = label + '：';
    row.appendChild(name);
    nodes.forEach((n) => row.appendChild(n));
    return row;
  }

  function tagOf(text) {
    const tag = document.createElement('span');
    tag.className = 'ai-mini-tag';
    tag.textContent = text;
    return tag;
  }

  async function loadHistory() {
    try {
      const list = await API.get('/api/ai/analyses?limit=5');
      historyBox.innerHTML = '';
      if (!list.length) {
        historyBox.innerHTML = '<p class="empty">暂无记录</p>';
        return;
      }
      list.forEach((item) => {
        const s = SENTIMENT[item.sentiment] || SENTIMENT.neutral;
        const row = document.createElement('div');
        row.className = 'ai-history-item';

        const tag = document.createElement('span');
        tag.className = 'ai-tag ' + s.cls;
        tag.textContent = s.label;

        const p = document.createElement('p');
        p.textContent = item.raw_text;

        const time = document.createElement('span');
        time.textContent = String(item.created_at || '').slice(5, 16);

        row.appendChild(tag);
        row.appendChild(p);
        row.appendChild(time);
        row.addEventListener('click', () => {
          input.value = item.raw_text;
        });
        historyBox.appendChild(row);
      });
    } catch (e) {
      console.error('读取历史记录失败：', e);
      historyBox.innerHTML = '<p class="empty">历史记录读取失败</p>';
    }
  }

  init();
})();
