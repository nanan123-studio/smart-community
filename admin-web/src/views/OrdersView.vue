<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { chinaTime, type Category, type ServiceRequest } from '../../../shared/contracts'
import StatusBadge from '../components/StatusBadge.vue'
import OrderActions from '../components/OrderActions.vue'
const props=defineProps<{category:Category}>(), session=useSession(), rows=ref<ServiceRequest[]>([]), filter=ref(''), loading=ref(false), error=ref('')
const title=computed(()=>props.category==='repair'?'报修管理':'送餐管理')
async function load(){loading.value=true;error.value='';try{const query=new URLSearchParams({category:props.category});if(filter.value)query.set('status',filter.value);rows.value=await api<ServiceRequest[]>('/admin/requests?'+query,session.token)}catch(e){error.value=errorText(e)}finally{loading.value=false}}
onMounted(load);watch(()=>props.category,()=>{filter.value='';void load()});watch(filter,load)
</script>
<template><div><div class="crumb">社区运营 / {{ title }}</div><div class="page-head"><div><h1>{{ title }}</h1><p>查看并处理授权社区的{{ category==='repair'?'报修申请':'送餐申请' }}。</p></div><el-button :loading="loading" @click="load">刷新</el-button></div>
  <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon style="margin-bottom:20px"><el-button link @click="load">重试</el-button></el-alert>
  <section class="surface"><div class="table-head"><h2>申请列表</h2><div class="filter-bar"><span class="muted">工单状态</span><el-select v-model="filter" style="width:150px" aria-label="工单状态"><el-option label="全部" value=""/><el-option label="待接单" value="submitted"/><el-option label="已接单" value="accepted"/><el-option label="处理中" value="in_progress"/><el-option label="已完成" value="completed"/><el-option label="已取消" value="cancelled"/></el-select></div></div>
    <el-table :data="rows" v-loading="loading" stripe empty-text="暂无工单"><el-table-column prop="request_no" label="工单编号" min-width="205"/><el-table-column prop="resident_name" label="申请人" min-width="110"/><el-table-column prop="community_name" label="所属社区" min-width="110"/>
      <el-table-column v-if="category==='repair'" prop="repair_type" label="报修类型" min-width="110"/><el-table-column prop="title" label="申请标题" min-width="150" show-overflow-tooltip/><el-table-column prop="description" label="需求说明" min-width="170" show-overflow-tooltip/>
      <el-table-column v-if="category==='meal'" prop="meal_count" label="份数" width="70"/><el-table-column v-if="category==='meal'" label="期望送达" min-width="155"><template #default="scope">{{ chinaTime(scope.row.preferred_time) }}</template></el-table-column>
      <el-table-column label="创建时间" min-width="155"><template #default="scope">{{ chinaTime(scope.row.created_at) }}</template></el-table-column><el-table-column label="状态" min-width="105"><template #default="scope"><StatusBadge :status="scope.row.status" /></template></el-table-column>
      <el-table-column label="操作" fixed="right" min-width="170"><template #default="scope"><RouterLink :to="`/requests/${scope.row.id}`" style="color:#176fdf;margin-right:10px">查看</RouterLink><OrderActions :item="scope.row" @updated="load" /></template></el-table-column>
    </el-table></section></div></template>
