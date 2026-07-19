/**
 * API 请求封装
 * 使用原生 fetch，无需额外依赖
 */

const BASE = '/api'

async function request(url, options = {}) {
  const config = {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  }

  const res = await fetch(`${BASE}${url}`, config)
  const data = await res.json()

  if (!res.ok) {
    throw new Error(data.detail || 'Request failed')
  }

  return data
}

export const api = {
  // 登录
  login: (body) => request('/login', { method: 'POST', body: JSON.stringify(body) }),

  // 管理员验证（大额交易安全确认）
  verifyAdmin: (body) => request('/admin/verify', { method: 'POST', body: JSON.stringify(body) }),

  // 账户管理
  getAccounts: (search = '') => request(`/accounts?search=${encodeURIComponent(search)}`),
  getAccount: (id) => request(`/accounts/${id}`),
  createAccount: (body) => request('/accounts', { method: 'POST', body: JSON.stringify(body) }),
  updateAccount: (id, body) => request(`/accounts/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  closeAccount: (id) => request(`/accounts/${id}`, { method: 'DELETE' }),
  lockAccount: (id) => request(`/accounts/${id}/lock`, { method: 'PUT' }),
  unlockAccount: (id) => request(`/accounts/${id}/unlock`, { method: 'PUT' }),

  // 交易
  deposit: (id, body) => request(`/accounts/${id}/deposit`, { method: 'POST', body: JSON.stringify(body) }),
  withdraw: (id, body) => request(`/accounts/${id}/withdraw`, { method: 'POST', body: JSON.stringify(body) }),
  transfer: (id, body) => request(`/accounts/${id}/transfer`, { method: 'POST', body: JSON.stringify(body) }),

  // 记录
  getTransactions: (id) => request(`/accounts/${id}/transactions`),
  getAllTransactions: (limit = 200) => request(`/transactions?limit=${limit}`),

  // 统计
  getStatistics: () => request('/statistics'),
}