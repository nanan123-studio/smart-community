<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
import { reviewLabels } from '../../../shared/contracts'
const session=useSession(), router=useRouter(), error=ref('')
async function load(){try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}}
async function logout(){try{await session.logout()}catch{}finally{await router.push('/login')}}
onMounted(load)
</script>
<template><section class="page"><h1>个人中心</h1><p class="subheading">查看您的演示资料和社区审核状态。</p><div class="notice">仅展示演示资料，身份核验结果不用于正式实名认证。</div>
  <div v-if="error" class="error" role="alert">{{ error }} <button class="text-button" @click="load">重试</button></div>
  <div v-if="session.me" class="list-card"><dl class="detail-list"><div class="detail-row"><dt>演示昵称</dt><dd>{{ session.me.display_name }}</dd></div><div class="detail-row"><dt>账号编号</dt><dd>{{ session.me.account_code }}</dd></div><div class="detail-row"><dt>身份核验</dt><dd>{{ session.me.identity_status==='verified' ? '演示核验已通过' : '未核验' }}</dd></div><template v-for="m in session.me.memberships" :key="m.id"><div class="detail-row"><dt>所属社区</dt><dd>{{ m.community_name }}</dd></div><div class="detail-row"><dt>虚构地址</dt><dd>{{ m.building }} {{ m.unit }} {{ m.room }}</dd></div><div class="detail-row"><dt>社区审核</dt><dd>{{ reviewLabels[m.review_status] }}</dd></div></template></dl></div>
  <div class="actions" style="margin-top:20px"><RouterLink class="btn btn-secondary" to="/review">查看审核进度</RouterLink><button class="btn btn-outline" @click="logout">退出登录</button></div>
</section></template>
