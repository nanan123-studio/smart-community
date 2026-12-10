<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { categoryLabels, chinaTime, type Stats } from '../../../shared/contracts'
import StatusBadge from '../components/StatusBadge.vue'
import OrderActions from '../components/OrderActions.vue'
import { User, UserFilled, Document, Clock, Loading, CircleCheck } from '@element-plus/icons-vue'
const session=useSession(), data=ref<Stats|null>(null), error=ref(''), loading=ref(false)
async function load(){loading.value=true;error.value='';try{data.value=await api<Stats>('/admin/stats',session.token)}catch(e){error.value=errorText(e)}finally{loading.value=false}}
onMounted(load)
</script>
<template><div><div class="crumb">社区运营 / 运营总览</div><div class="page-head"><div><h1>运营总览</h1><p>{{ data?.communities.map(c=>c.name).join('、') || '当前授权社区' }} · 数据来自本地演示数据库</p></div><el-button @click="load" :loading="loading">刷新数据</el-button></div>
  <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon style="margin-bottom:20px"><el-button link @click="load">重试</el-button></el-alert>
  <template v-if="data"><div class="metrics"><div class="metric"><div class="metric-label"><User />居民数量</div><div class="metric-value">{{ data.resident_count }}</div></div><div class="metric"><div class="metric-label"><UserFilled />待审核居民</div><div class="metric-value">{{ data.pending_memberships }}</div></div><div class="metric"><div class="metric-label"><Document />今日服务申请</div><div class="metric-value">{{ data.today_requests }}</div></div><div class="metric"><div class="metric-label"><Clock />待接单</div><div class="metric-value">{{ data.submitted }}</div></div><div class="metric"><div class="metric-label"><Loading />处理中</div><div class="metric-value">{{ data.in_progress }}</div></div><div class="metric"><div class="metric-label"><CircleCheck />已完成</div><div class="metric-value">{{ data.completed }}</div></div></div>
  <section class="surface"><div class="table-head"><h2>最近工单</h2><RouterLink to="/repair" style="color:#176fdf;font-size:14px">查看报修管理 →</RouterLink></div><el-table :data="data.recent_requests" stripe empty-text="暂无工单" style="width:100%">
    <el-table-column prop="request_no" label="工单编号" min-width="205" /><el-table-column label="服务类型" min-width="105"><template #default="scope">{{ categoryLabels[scope.row.category as keyof typeof categoryLabels] }}</template></el-table-column><el-table-column prop="resident_name" label="申请人" min-width="110" /><el-table-column label="提交时间" min-width="160"><template #default="scope">{{ chinaTime(scope.row.created_at) }}</template></el-table-column><el-table-column label="当前状态" min-width="110"><template #default="scope"><StatusBadge :status="scope.row.status" /></template></el-table-column><el-table-column label="操作" width="170"><template #default="scope"><RouterLink :to="`/requests/${scope.row.id}`" style="color:#176fdf;margin-right:10px">查看</RouterLink><OrderActions :item="scope.row" @updated="load" /></template></el-table-column>
  </el-table><p class="muted" style="font-size:12px;margin:15px 0 0">居民数量统计已审核通过的不同居民；今日按北京时间计算；处理中仅统计状态为“处理中”的工单。</p></section></template>
</div></template>
