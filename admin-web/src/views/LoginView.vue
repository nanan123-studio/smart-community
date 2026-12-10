<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
const account=ref('manager_a'), error=ref(''), busy=ref(false), router=useRouter(), session=useSession()
async function submit(){busy.value=true;error.value='';try{await session.login(account.value);await router.push('/')}catch(e){error.value=errorText(e)}finally{busy.value=false}}
</script>
<template><div class="login-screen"><section class="login-card"><div class="login-logo">智慧社区 · 运营管理</div><h1>管理员演示登录</h1><p>使用已授权社区的演示账号进入管理平台。</p><p class="login-note">本地演示无需密码，不可用于正式环境。请勿输入真实个人信息。</p>
  <form @submit.prevent="submit"><label for="admin-account" style="display:block;font-weight:700;margin:20px 0 8px">演示账号</label><el-input id="admin-account" v-model="account" size="large" placeholder="请输入演示账号" />
    <div class="demo-choices"><el-button size="small" @click="account='manager_a'">演示一社区</el-button><el-button size="small" @click="account='manager_b'">演示二社区</el-button></div>
    <el-alert v-if="error" :title="error" type="error" :closable="false" show-icon /><el-button class="full" type="primary" size="large" native-type="submit" :loading="busy">登录管理平台</el-button></form></section></div></template>
