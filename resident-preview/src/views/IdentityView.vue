<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api, errorText } from '../../../shared/http'
import { useSession } from '../stores/session'
const session=useSession(), router=useRouter(), route=useRoute(), error=ref(''), busy=ref(false)
async function load(){try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}}
async function verify(){busy.value=true;error.value='';try{await api('/dev/verify-identity',session.token,{method:'POST'});await session.refresh();await router.push('/review')}catch(e){error.value=errorText(e)}finally{busy.value=false}}
onMounted(load)
</script>
<template><section class="page"><RouterLink class="page-back" to="/">← 返回首页</RouterLink><h1>演示身份核验</h1><p class="subheading">本步骤仅模拟身份核验，不是真实实名认证。</p>
  <div v-if="route.query.new && session.me" class="success" style="margin-bottom:20px">账号创建成功。请记下您的演示账号：<strong>{{ session.me.account_code }}</strong></div>
  <div class="notice">无需上传身份证、手机号或人脸资料。完成演示核验后，还需要社区管理员审核归属。</div>
  <p class="muted">当前状态：<strong>{{ session.me?.identity_status === 'verified' ? '演示核验已通过' : '尚未演示核验' }}</strong></p>
  <div v-if="error" class="error" role="alert">{{ error }} <button class="text-button" @click="load">重试</button></div>
  <button v-if="session.me?.identity_status !== 'verified'" class="btn btn-primary full" :disabled="busy || !session.me" @click="verify">{{ busy ? '处理中…' : '完成演示核验' }}</button>
  <RouterLink v-else class="btn btn-primary full" to="/review">查看社区审核进度</RouterLink>
</section></template>
