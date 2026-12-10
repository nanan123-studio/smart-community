<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorText } from '../../../shared/http'
import type { Community } from '../../../shared/contracts'
import { useSession } from '../stores/session'
const session=useSession(), router=useRouter(), communities=ref<Community[]>([]), error=ref(''), busy=ref(false)
const form=reactive({display_name:'',community_id:0,building:'',unit:'',room:'',resident_type:'owner'})
async function load(){try{error.value='';communities.value=await api<Community[]>('/communities');if(!form.community_id && communities.value[0])form.community_id=communities.value[0].id}catch(e){error.value=errorText(e)}}
onMounted(load)
async function submit(){busy.value=true;error.value='';try{const result=await api<{account_code:string}>('/dev/register','',{method:'POST',body:JSON.stringify(form)});await session.login(result.account_code);await router.push('/identity?new=1')}catch(e){error.value=errorText(e)}finally{busy.value=false}}
</script>
<template><section class="page"><RouterLink class="page-back" to="/login">← 返回登录</RouterLink><h1>注册演示账号</h1><p class="subheading">填写虚构资料，提交后由社区管理员审核。</p>
  <div class="notice">仅用于本机演示，请勿填写真实身份证、手机号或其他真实个人信息。</div>
  <form class="form" @submit.prevent="submit">
    <div class="field"><label for="display-name">演示昵称</label><input id="display-name" v-model.trim="form.display_name" required maxlength="40" placeholder="例如：演示居民"></div>
    <div class="field"><label for="community">所属社区</label><select id="community" v-model.number="form.community_id" required><option :value="0" disabled>请选择社区</option><option v-for="c in communities" :key="c.id" :value="c.id">{{ c.name }}</option></select></div>
    <div class="field"><label for="building">楼栋（虚构）</label><input id="building" v-model.trim="form.building" required maxlength="40" placeholder="例如：1栋"></div>
    <div class="field"><label for="unit">单元（虚构）</label><input id="unit" v-model.trim="form.unit" required maxlength="40" placeholder="例如：1单元"></div>
    <div class="field"><label for="room">房号（虚构）</label><input id="room" v-model.trim="form.room" required maxlength="40" placeholder="例如：101"></div>
    <div class="field"><label for="resident-type">居民类型</label><select id="resident-type" v-model="form.resident_type"><option value="owner">业主</option><option value="tenant">租户</option><option value="other">其他</option></select></div>
    <div v-if="error" class="error" role="alert">{{ error }} <button type="button" class="text-button" @click="load">重新加载社区</button></div>
    <button class="btn btn-primary full" :disabled="busy || !communities.length">{{ busy ? '创建中…' : '创建账号' }}</button>
  </form></section></template>
