<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Odometer, User, Bowl, OfficeBuilding } from '@element-plus/icons-vue'
import RepairIcon from '../../shared/RepairIcon.vue'
import { useSession } from './stores/session'
import { errorText } from '../../shared/http'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
const route=useRoute(), router=useRouter(), session=useSession(), error=ref('')
const currentCommunity=computed(()=>session.me?.communities.map(c=>c.name).join('、') || '社区管理')
const active=(path:string)=>path==='/' ? route.path==='/' : route.path.startsWith(path)
async function load(){try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}}
async function logout(){try{await session.logout()}catch{}finally{await router.push('/login')}}
onMounted(()=>{if(session.token)void load()})
</script>
<template><el-config-provider :locale="zhCn"><RouterView v-if="route.path==='/login'" /><div v-else class="admin-shell">
  <header class="topbar"><RouterLink to="/" class="brand"><span class="brand-mark"><OfficeBuilding /></span><span>社区运营管理系统</span></RouterLink><span class="top-community">{{ currentCommunity }}</span>
    <nav class="module-nav" aria-label="平台模块"><RouterLink to="/pending/assessment">评估</RouterLink><RouterLink to="/pending/construction">建设</RouterLink><RouterLink to="/" :class="{'module-active': !route.path.startsWith('/pending') && route.path!=='/community'}">运营</RouterLink><RouterLink to="/community">社区信息</RouterLink></nav>
    <div class="top-account"><span>{{ session.me?.display_name || '演示管理员' }}</span><button @click="logout">退出</button></div></header>
  <div class="admin-body"><aside class="sidebar"><div class="sidebar-label">社区运营</div>
    <RouterLink to="/" :class="{selected:active('/')}" class="side-link"><Odometer /><span>运营总览</span></RouterLink>
    <RouterLink to="/members" :class="{selected:active('/members')}" class="side-link"><User /><span>居民管理</span></RouterLink>
    <RouterLink to="/repair" :class="{selected:active('/repair')}" class="side-link"><RepairIcon /><span>报修管理</span></RouterLink>
    <RouterLink to="/meal" :class="{selected:active('/meal')}" class="side-link"><Bowl /><span>送餐管理</span></RouterLink>
    <div class="sidebar-footer">智慧社区 V1.0<br><span>本地演示环境</span></div></aside>
    <main class="content"><div v-if="error" class="error-banner" role="alert">{{ error }} <button @click="load">重试</button> <RouterLink to="/login">重新登录</RouterLink></div><RouterView /></main></div>
</div></el-config-provider></template>
