<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { categoryLabels, chinaTime, statusLabels, type ServiceRequest } from '../../../shared/contracts'
const session=useSession(), items=ref<ServiceRequest[]>([]), error=ref(''), loading=ref(true)
async function load(){loading.value=true;error.value='';try{items.value=await api<ServiceRequest[]>('/requests',session.token)}catch(e){error.value=errorText(e)}finally{loading.value=false}}
onMounted(load)
</script>
<template><section class="page"><h1>我的申请</h1><p class="subheading">查看您提交的服务申请和最新进度。</p>
  <div v-if="error" class="error" role="alert">{{ error }} <button class="text-button" @click="load">重试</button></div><div v-else-if="loading" class="empty">正在加载申请…</div>
  <div v-else-if="!items.length" class="empty">您还没有提交申请。<br><RouterLink style="color:#176fdf" to="/services">去选择社区服务</RouterLink></div>
  <div v-else class="list"><RouterLink v-for="item in items" :key="item.id" :to="`/requests/${item.id}`" class="list-card"><div class="list-heading"><span>{{ item.title }}</span><span class="status" :class="item.status">{{ statusLabels[item.status] }}</span></div><p>{{ categoryLabels[item.category] }} · {{ item.request_no }}</p><p>提交时间 {{ chinaTime(item.created_at) }}</p></RouterLink></div>
</section></template>
