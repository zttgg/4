/**
 * supabase.js —— Supabase REST API 封装
 * 通过 PostgREST 自动生成的接口操作数据库，替代本地 MySQL
 * 作者：24001011029 赵雨欣
 */

const SUPABASE_URL = (process.env.SUPABASE_URL || '').replace(/\/+$/, '');
const SUPABASE_KEY = process.env.SUPABASE_ANON_KEY || '';

function isEnabled() {
  return !!(SUPABASE_URL && SUPABASE_KEY);
}

/** 通用请求 */
async function request(path, options = {}) {
  const url = `${SUPABASE_URL}/rest/v1/${path}`;
  const resp = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      apikey: SUPABASE_KEY,
      Authorization: `Bearer ${SUPABASE_KEY}`,
      ...options.headers
    }
  });

  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(`Supabase ${resp.status}: ${text.slice(0, 200)}`);
  }

  const text = await resp.text();
  return text ? JSON.parse(text) : null;
}

/** 查询记录 */
async function select(table, params = {}) {
  const search = new URLSearchParams();
  if (params.select) search.set('select', params.select);
  if (params.order) search.set('order', params.order);
  if (params.limit) search.set('limit', String(params.limit));
  if (params.filters) {
    Object.entries(params.filters).forEach(([k, v]) => search.set(k, v));
  }
  const qs = search.toString();
  return request(table + (qs ? '?' + qs : ''));
}

/** 插入记录 */
async function insert(table, data) {
  return request(table, {
    method: 'POST',
    headers: { Prefer: 'return=representation' },
    body: JSON.stringify(data)
  });
}

/** 更新记录 */
async function update(table, id, data) {
  return request(`${table}?id=eq.${id}`, {
    method: 'PATCH',
    headers: { Prefer: 'return=representation' },
    body: JSON.stringify(data)
  });
}

/** 删除记录 */
async function remove(table, id) {
  return request(`${table}?id=eq.${id}`, { method: 'DELETE' });
}

module.exports = {
  isEnabled,
  select,
  insert,
  update,
  remove
};
