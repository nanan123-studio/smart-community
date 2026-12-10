<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Bowl, Document, User } from '@element-plus/icons-vue'
import RepairIcon from '../../../shared/RepairIcon.vue'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
const session = useSession()
const error = ref('')
const membership = computed(() => session.me?.memberships[0])
async function refresh(){try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}}
onMounted(()=>{if(session.token && !session.me)void refresh()})
</script>
<template>
  <section class="home-intro"><div class="community-card"><div class="community-line"><span>当前社区</span><strong>{{ membership?.community_name || '尚未选择社区' }}</strong></div>
    <h1>{{ session.me ? '您好，' + session.me.display_name : '欢迎来到智慧社区' }}</h1>
    <p v-if="!session.me">在这里办理日常报修、送餐申请，随时查看处理进度。</p>
    <p v-else-if="session.me.identity_status !== 'verified'">请先完成演示身份核验，社区审核通过后即可申请服务。</p>
    <p v-else-if="membership?.review_status !== 'approved'">演示身份核验已完成，社区归属{{ membership?.review_status === 'rejected' ? '未通过审核' : '正在审核中' }}。</p>
    <p v-else>演示身份核验及社区审核均已通过，您可以申请社区服务。</p>
    <div v-if="!session.me" class="actions"><RouterLink class="btn btn-primary" to="/login">居民登录</RouterLink><RouterLink class="btn btn-secondary" to="/register">注册演示账号</RouterLink></div>
    <div v-else-if="session.me.identity_status !== 'verified'" class="actions"><RouterLink class="btn btn-primary" to="/identity">去演示核验</RouterLink></div>
    <div v-else-if="membership?.review_status !== 'approved'" class="actions"><RouterLink class="btn btn-secondary" to="/review">查看审核进度</RouterLink></div>
  </div></section>
  <section class="home-services"><h2 class="section-title">社区服务</h2><div class="service-grid">
    <RouterLink class="service-tile" to="/repair"><RepairIcon /><span>日常报修</span></RouterLink><RouterLink class="service-tile" to="/meal"><Bowl /><span>送餐服务</span></RouterLink>
    <RouterLink class="service-tile" to="/requests"><Document /><span>我的申请</span></RouterLink><RouterLink class="service-tile" to="/profile"><User /><span>个人中心</span></RouterLink>
  </div><div v-if="error" class="error" style="margin-top:16px">{{ error }} <button class="text-button" @click="refresh">重试</button></div></section>
  <p class="home-note">本页面为本地功能演示，请使用虚构资料。演示核验不等于正式实名认证。</p>
</template>
