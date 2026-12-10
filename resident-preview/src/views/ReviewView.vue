<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
import { reviewLabels } from '../../../shared/contracts'
const session=useSession(), error=ref(''), loading=ref(false), membership=computed(()=>session.me?.memberships[0])
async function refresh(){loading.value=true;try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}finally{loading.value=false}}
onMounted(refresh)
</script>
<template><section class="page"><RouterLink class="page-back" to="/">← 返回首页</RouterLink><h1>社区审核进度</h1><p class="subheading">演示身份核验和社区归属审核分别进行。</p>
  <div class="list-card"><dl class="detail-list"><div class="detail-row"><dt>所属社区</dt><dd>{{ membership?.community_name || '未选择' }}</dd></div><div class="detail-row"><dt>演示身份核验</dt><dd>{{ session.me?.identity_status === 'verified' ? '已通过' : '未核验' }}</dd></div><div class="detail-row"><dt>社区归属审核</dt><dd><span class="status" :class="membership?.review_status">{{ membership ? reviewLabels[membership.review_status] : '未申请' }}</span></dd></div></dl></div>
  <p class="muted">{{ membership?.review_status === 'approved' ? '社区审核已通过。身份核验和社区审核均通过后即可申请服务。' : membership?.review_status === 'rejected' ? '演示申请未通过，请联系社区管理员了解情况。' : '请等待社区管理员审核，审核后可点击下方按钮查看最新状态。' }}</p>
  <div v-if="error" class="error" role="alert">{{ error }}</div><div class="actions"><button class="btn btn-secondary" :disabled="loading" @click="refresh">{{ loading ? '刷新中…' : '刷新审核状态' }}</button><RouterLink class="btn btn-primary" to="/">返回首页</RouterLink></div>
</section></template>
