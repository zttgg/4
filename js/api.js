/**
 * api.js —— 前端请求封装：统一打印请求与响应，封装 SSE 流式读取
 * 作者：24001011029 赵雨欣
 */
(function (global) {
  const BASE = '';

  function logRequest(method, url, body) {
    console.log(`[API 请求] ${method} ${url}`, body === undefined ? '' : body);
  }

  function logResponse(url, data) {
    console.log(`[API 响应] ${url}`, data);
  }

  async function request(url, options = {}) {
    const method = options.method || 'GET';
    const body = options.body;
    logRequest(method, url, body ? JSON.parse(body) : undefined);
    const resp = await fetch(BASE + url, Object.assign({ headers: { 'Content-Type': 'application/json' } }, options));
    const json = await resp.json();
    logResponse(url, json);
    if (json.code !== 0) {
      const err = new Error(json.msg || '请求失败');
      err.code = json.code;
      throw err;
    }
    return json.data;
  }

  const get = (url) => request(url);
  const post = (url, data) => request(url, { method: 'POST', body: JSON.stringify(data || {}) });
  const patch = (url, data) => request(url, { method: 'PATCH', body: JSON.stringify(data || {}) });
  const del = (url) => request(url, { method: 'DELETE' });

  /**
   * 流式对话：读取 text/event-stream，逐个事件回调
   * @param {string} url 接口地址
   * @param {object} body 请求体
   * @param {object} handlers { onMeta, onDelta, onDone }
   * @param {AbortSignal} signal 中断信号
   */
  async function stream(url, body, handlers, signal) {
    logRequest('POST', url, body);
    const resp = await fetch(BASE + url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal
    });

    const type = resp.headers.get('content-type') || '';
    if (!type.includes('text/event-stream')) {
      const json = await resp.json();
      logResponse(url, json);
      const err = new Error(json.msg || '请求失败');
      err.code = json.code;
      throw err;
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split('\n\n');
      buffer = blocks.pop() || '';
      for (const block of blocks) {
        let event = 'message';
        let data = '';
        block.split('\n').forEach((line) => {
          if (line.startsWith('event:')) event = line.slice(6).trim();
          else if (line.startsWith('data:')) data += line.slice(5).trim();
        });
        if (!data) continue;
        let payload;
        try {
          payload = JSON.parse(data);
        } catch (e) {
          continue;
        }
        if (event === 'meta') {
          console.log('[SSE meta]', payload);
          handlers.onMeta && handlers.onMeta(payload);
        } else if (event === 'delta') {
          handlers.onDelta && handlers.onDelta(payload.text);
        } else if (event === 'done') {
          console.log('[SSE done]', payload);
          handlers.onDone && handlers.onDone(payload);
        } else if (event === 'error') {
          console.error('[SSE error]', payload);
          const err = new Error(payload.msg || '流式响应失败');
          err.code = payload.code;
          throw err;
        }
      }
    }
  }

  global.API = { get, post, patch, del, request, stream };
})(window);
