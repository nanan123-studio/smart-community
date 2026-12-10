<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { categoryLabels, chinaTime, statusLabels, type ServiceRequest } from '../../../shared/contracts'
const session=useSession(), route=useRoute(), item=ref<ServiceRequest|null>(null), error=ref(''), busy=ref(false)
async function load(){try{error.value='';item.value=await api<ServiceRequest>(`/requests/${route.params.id}`,session.token)}catch(e){error.value=errorText(e)}}
async function cancel(){if(!window.confirm('确定取消这条待接单申请吗？'))return;busy.value=true;try{error.value='';item.value=await api<ServiceRequest>(`/requests/${route.params.id}/cancel`,session.token,{method:'POST'})}catch(e){error.value=errorText(e)}finally{busy.value=false}}
onMounted(load);watch(()=>route.params.id,load)
</script>
<template><section class="page"><RouterLink class="page-back" to="/requests">← 返回我的申请</RouterLink><h1>申请详情</h1><p class="subheading">查看申请内容和社区处理记录。</p>
  <div v-if="route.query.created && item" class="success" style="margin-bottom:16px">申请已提交，工单编号：{{ item.request_no }}</div>
  <div v-if="error" class="error" role="alert">{{ error }} <button class="text-button" @click="load">重试</button></div>
  <template v-if="item"><div class="list-card"><div class="list-heading"><span>{{ item.title }}</span><span class="status" :class="item.status">{{ statusLabels[item.status] }}</span></div><dl class="detail-list">
    <div class="detail-row"><dt>工单编号</dt><dd>{{ item.request_no }}</dd></div><div class="detail-row"><dt>服务类型</dt><dd>{{ categoryLabels[item.category] }}</dd></div><div class="detail-row"><dt>所属社区</dt><dd>{{ item.community_name }}</dd></div>
    <div v-if="item.repair_location" class="detail-row"><dt>报修位置</dt><dd>{{ item.repair_location }}</dd></div><div v-if="item.meal_count" class="detail-row"><dt>餐食份数</dt><dd>{{ item.meal_count }}</dd></div><div v-if="item.delivery_details" class="detail-row"><dt>送餐地址</dt><dd>{{ item.delivery_details }}</dd></div><div v-if="item.preferred_time" class="detail-row"><dt>期望时间</dt><dd>{{ chinaTime(item.preferred_time) }}</dd></div><div class="detail-row"><dt>提交时间</dt><dd>{{ chinaTime(item.created_at) }}</dd></div></dl><p style="white-space:pre-wrap">{{ item.description }}</p></div>
    <h2 style="margin-top:26px">处理记录</h2><div class="timeline"><div v-for="event in item.events" :key="event.id" class="timeline-item"><strong>{{ statusLabels[event.new_status] }}</strong><p>{{ chinaTime(event.created_at) }} · {{ event.actor_name }}</p><p v-if="event.note">{{ event.note }}</p></div></div>
    <button v-if="item.status==='submitted'" class="btn btn-danger full" :disabled="busy" @click="cancel">取消申请</button>
  </template>
</section></template>
