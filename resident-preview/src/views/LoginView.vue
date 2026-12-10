<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
const account = ref('resident_a'), error = ref(''), busy = ref(false)
const session = useSession(), router = useRouter(), route = useRoute()
async function submit(){busy.value=true;error.value='';try{await session.login(account.value);await router.push(typeof route.query.next === 'string' && route.query.next.startsWith('/') ? route.query.next : '/')}catch(e){error.value=errorText(e)}finally{busy.value=false}}
</script>
<template><section class="page"><RouterLink class="page-back" to="/">← 返回首页</RouterLink><h1>居民演示登录</h1><p class="subheading">输入演示账号，进入您的社区服务。</p>
  <div class="notice">演示账号不使用密码，仅供本机开发验证。请勿输入真实个人信息。</div>
  <form class="form" @submit.prevent="submit"><div class="field"><label for="account">演示账号</label><input id="account" v-model.trim="account" required autocomplete="off" placeholder="输入演示账号"></div>
    <div><div class="help" style="margin-bottom:8px">可选择一个预置账号</div><div class="quick-accounts"><button type="button" @click="account='resident_a'">一社区居民</button><button type="button" @click="account='resident_pending'">待审核居民</button><button type="button" @click="account='resident_b'">二社区居民</button></div></div>
    <div v-if="error" class="error" role="alert">{{ error }}</div><button class="btn btn-primary full" :disabled="busy">{{ busy ? '登录中…' : '登录' }}</button>
  </form><p class="muted">还没有账号？<RouterLink style="color:#176fdf;font-weight:700" to="/register">注册演示账号</RouterLink></p></section></template>
