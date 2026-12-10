import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '../../../shared/http'
import type { Me, SessionResponse } from '../../../shared/contracts'
const KEY='smart-community-admin-session'
export const useSession=defineStore('admin-session',()=>{
  const token=ref(localStorage.getItem(KEY)||''), me=ref<Me|null>(null)
  async function refresh(){if(token.value)me.value=await api<Me>('/me',token.value);else me.value=null;return me.value}
  async function login(account_code:string){const result=await api<SessionResponse>('/dev/session','',{method:'POST',body:JSON.stringify({account_code})});if(result.user.role!=='admin'){await api('/session',result.token,{method:'DELETE'});throw new Error('请使用社区管理员演示账号。')}token.value=result.token;localStorage.setItem(KEY,token.value);await refresh()}
  async function logout(){try{if(token.value)await api('/session',token.value,{method:'DELETE'})}finally{token.value='';me.value=null;localStorage.removeItem(KEY)}}
  return {token,me,refresh,login,logout}
})
