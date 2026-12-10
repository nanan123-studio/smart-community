<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { House, Grid, Document, User } from '@element-plus/icons-vue'
import { useSession } from './stores/session'
import { errorText } from '../../shared/http'
const session = useSession()
const connectionError = ref('')
async function refresh() { try { connectionError.value = ''; await session.refresh() } catch (e) { connectionError.value = errorText(e) } }
onMounted(() => { if (session.token) void refresh() })
</script>
<template>
  <div class="phone-shell">
    <header class="topbar"><RouterLink to="/" class="brand"><span class="brand-mark">智</span><span>智慧社区<small>居民服务</small></span></RouterLink><span class="demo-label">本地演示</span></header>
    <div v-if="connectionError" class="global-error" role="alert">{{ connectionError }} <button class="text-button" @click="refresh">重试</button> <RouterLink to="/login">重新登录</RouterLink></div>
    <main class="main-area"><RouterView /></main>
    <nav class="bottom-nav" aria-label="居民端导航">
      <RouterLink to="/" exact-active-class="active"><House /><span>首页</span></RouterLink>
      <RouterLink to="/services" active-class="active"><Grid /><span>服务</span></RouterLink>
      <RouterLink to="/requests" active-class="active"><Document /><span>我的申请</span></RouterLink>
      <RouterLink to="/profile" active-class="active"><User /><span>我的</span></RouterLink>
    </nav>
  </div>
</template>
