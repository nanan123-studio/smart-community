<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { categoryLabels, chinaTime, statusLabels, type ServiceRequest } from '../../../shared/contracts'
import StatusBadge from '../components/StatusBadge.vue'
import OrderActions from '../components/OrderActions.vue'
const route=useRoute(), session=useSession(), item=ref<ServiceRequest|null>(null), error=ref('')
async function load(){try{error.value='';item.value=await api<ServiceRequest>(`/admin/requests/${route.params.id}`,session.token)}catch(e){error.value=errorText(e)}}
onMounted(load)
</script>
<template><div><div class="crumb">社区运营 / 工单详情</div><div class="page-head"><div><h1>工单详情</h1><p>查看申请信息和完整处理记录。</p></div><RouterLink :to="item?.category==='meal'?'/meal':'/repair'" style="color:#176fdf">← 返回工单列表</RouterLink></div>
  <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon style="margin-bottom:20px"><el-button link @click="load">重试</el-button></el-alert>
  <template v-if="item"><section class="surface"><div class="table-head"><h2>{{ item.title }}</h2><div><StatusBadge :status="item.status" /> <OrderActions :item="item" @updated="load" /></div></div><div class="detail-grid">
    <div class="detail-row"><span>工单编号</span><strong>{{ item.request_no }}</strong></div><div class="detail-row"><span>申请人</span><strong>{{ item.resident_name }}</strong></div><div class="detail-row"><span>服务类型</span><strong>{{ categoryLabels[item.category] }}</strong></div><div class="detail-row"><span>所属社区</span><strong>{{ item.community_name }}</strong></div><div v-if="item.repair_type" class="detail-row"><span>报修类型</span><strong>{{ item.repair_type }}</strong></div><div v-if="item.repair_location" class="detail-row"><span>报修位置</span><strong>{{ item.repair_location }}</strong></div><div v-if="item.meal_count" class="detail-row"><span>餐食份数</span><strong>{{ item.meal_count }}</strong></div><div v-if="item.delivery_details" class="detail-row"><span>送餐地址</span><strong>{{ item.delivery_details }}</strong></div><div class="detail-row"><span>期望时间</span><strong>{{ chinaTime(item.preferred_time) }}</strong></div><div class="detail-row"><span>提交时间</span><strong>{{ chinaTime(item.created_at) }}</strong></div></div><p style="white-space:pre-wrap;line-height:1.7">{{ item.description }}</p></section>
    <section class="surface"><h2 class="surface-title">处理记录</h2><el-timeline><el-timeline-item v-for="event in item.events" :key="event.id" :timestamp="chinaTime(event.created_at)" placement="top" type="primary"><strong>{{ statusLabels[event.new_status] }}</strong> · {{ event.actor_name }}<p v-if="event.note" class="muted">{{ event.note }}</p></el-timeline-item></el-timeline></section>
  </template></div></template>
