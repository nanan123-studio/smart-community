import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Me, SessionResponse } from '../../../shared/contracts'
import { api } from '../../../shared/http'

const KEY = 'smart-community-resident-session'
export const useSession = defineStore('resident-session', () => {
  const token = ref(localStorage.getItem(KEY) || '')
  const me = ref<Me | null>(null)
  async function refresh() { if (token.value) me.value = await api<Me>('/me', token.value); else me.value = null; return me.value }
  async function login(account_code: string) {
    const session = await api<SessionResponse>('/dev/session', '', { method: 'POST', body: JSON.stringify({ account_code }) })
    if (session.user.role !== 'resident') { await api('/session', session.token, { method: 'DELETE' }); throw new Error('请使用居民演示账号登录。') }
    token.value = session.token; localStorage.setItem(KEY, token.value); await refresh()
  }
  async function logout() { try { if (token.value) await api('/session', token.value, { method: 'DELETE' }) } finally { token.value = ''; me.value = null; localStorage.removeItem(KEY) } }
  return { token, me, refresh, login, logout }
})
