<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useSession } from '../stores/session'
import { api, errorText } from '../../../shared/http'
import { chinaTime, type Membership } from '../../../shared/contracts'
import StatusBadge from '../components/StatusBadge.vue'
const session=useSession(), rows=ref<Membership[]>([]), filter=ref(''), error=ref(''), loading=ref(false)
async function load(){loading.value=true;error.value='';try{rows.value=await api<Membership[]>('/admin/memberships'+(filter.value?'?review_status='+filter.value:''),session.token)}catch(e){error.value=errorText(e)}finally{loading.value=false}}
async function review(item:Membership, review_status:'approved'|'rejected'){
  try{await ElMessageBox.confirm(`确认${review_status==='approved'?'通过':'拒绝'} ${item.display_name} 的社区归属申请吗？`,'审核确认',{type:'warning',confirmButtonText:'确认',cancelButtonText:'取消'})}catch{return}
  try{await api(`/admin/memberships/${item.id}/review`,session.token,{method:'PATCH',body:JSON.stringify({review_status})});ElMessage.success('审核结果已保存');await load()}catch(e){ElMessage.error(errorText(e))}
}
onMounted(load);watch(filter,load)
</script>
<template><div><div class="crumb">社区运营 / 居民管理</div><div class="page-head"><div><h1>居民管理</h1><p>查看本社区演示居民并审核社区归属。</p></div><el-button :loading="loading" @click="load">刷新</el-button></div>
  <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon style="margin-bottom:20px"><el-button link @click="load">重试</el-button></el-alert>
  <section class="surface"><div class="table-head"><h2>居民档案</h2><div class="filter-bar"><span class="muted">审核状态</span><el-select v-model="filter" style="width:150px" aria-label="审核状态"><el-option label="全部" value=""/><el-option label="待审核" value="pending"/><el-option label="已通过" value="approved"/><el-option label="未通过" value="rejected"/></el-select></div></div>
    <el-table :data="rows" v-loading="loading" stripe empty-text="暂无居民记录"><el-table-column prop="account_code" label="演示居民编号" min-width="150"/><el-table-column prop="display_name" label="演示昵称" min-width="120"/><el-table-column prop="community_name" label="所属社区" min-width="120"/>
      <el-table-column label="楼栋房号" min-width="150"><template #default="scope">{{ scope.row.building }} {{ scope.row.unit }} {{ scope.row.room }}</template></el-table-column><el-table-column label="演示身份核验" min-width="130"><template #default="scope">{{ scope.row.identity_status==='verified' ? '已核验' : '未核验' }}</template></el-table-column><el-table-column label="社区审核" min-width="110"><template #default="scope"><StatusBadge :status="scope.row.review_status" /></template></el-table-column><el-table-column label="申请时间" min-width="160"><template #default="scope">{{ chinaTime(scope.row.created_at) }}</template></el-table-column>
      <el-table-column label="操作" min-width="155" fixed="right"><template #default="scope"><template v-if="scope.row.review_status==='pending'"><el-button type="primary" size="small" @click="review(scope.row,'approved')">通过</el-button><el-button size="small" @click="review(scope.row,'rejected')">拒绝</el-button></template><span v-else class="muted">已处理</span></template></el-table-column>
    </el-table></section></div></template>
