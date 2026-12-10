<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useSession } from '../stores/session'
import { errorText } from '../../../shared/http'
const session=useSession(), error=ref('')
async function load(){try{error.value='';await session.refresh()}catch(e){error.value=errorText(e)}}
onMounted(load)
</script>
<template><div><div class="crumb">社区信息</div><div class="page-head"><div><h1>社区信息</h1><p>当前账号获授权的社区基本信息。</p></div><el-button @click="load">刷新</el-button></div><el-alert v-if="error" :title="error" type="error" :closable="false" show-icon/><section v-for="community in session.me?.communities || []" :key="community.id" class="surface"><h2 class="surface-title">{{ community.name }}</h2><div class="detail-grid"><div class="detail-row"><span>社区编号</span><strong>{{ community.code }}</strong></div><div class="detail-row"><span>状态</span><strong>{{ community.status==='active'?'启用':'停用' }}</strong></div><div class="detail-row"><span>社区简介</span><strong>{{ community.description }}</strong></div></div></section><div v-if="session.me && !session.me.communities.length" class="empty-note">当前管理员尚未获得社区授权。</div></div></template>
