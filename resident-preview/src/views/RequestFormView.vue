<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import type { Category, ServiceRequest } from '../../../shared/contracts'
import { api, errorText } from '../../../shared/http'
import { useSession } from '../stores/session'
const props=defineProps<{category:Category}>(), session=useSession(), router=useRouter(), error=ref(''), busy=ref(false)
const form=reactive({membership_id:0,title:'',description:'',repair_type:'水电维修',repair_location:'',meal_count:1,preferred_time:'',delivery_details:'',note:''})
const approved=computed(()=>session.me?.memberships.filter(m=>m.review_status==='approved')||[])
const ready=computed(()=>session.me?.identity_status==='verified' && approved.value.length>0)
async function load(){try{error.value='';await session.refresh();if(approved.value[0] && !form.membership_id)form.membership_id=approved.value[0].id}catch(e){error.value=errorText(e)}}
onMounted(load)
async function submit(){busy.value=true;error.value='';try{
  const payload:Record<string,unknown>={membership_id:form.membership_id,category:props.category,title:props.category==='meal' ? '送餐服务申请' : form.title,description:form.description+(form.note ? '\n备注：'+form.note : '')}
  if(props.category==='repair'){payload.repair_type=form.repair_type;payload.repair_location=form.repair_location;if(form.preferred_time)payload.preferred_time=new Date(form.preferred_time).toISOString()}
  else{payload.meal_count=form.meal_count;payload.delivery_details=form.delivery_details;payload.preferred_time=new Date(form.preferred_time).toISOString()}
  const result=await api<ServiceRequest>('/requests',session.token,{method:'POST',body:JSON.stringify(payload)})
  await router.push(`/requests/${result.id}?created=1`)
}catch(e){error.value=errorText(e)}finally{busy.value=false}}
</script>
<template><section class="page"><RouterLink class="page-back" to="/services">← 返回服务</RouterLink><h1>{{ category==='repair' ? '日常报修' : '送餐服务' }}</h1><p class="subheading">{{ category==='repair' ? '请描述遇到的问题，社区工作人员会跟进处理。' : '填写演示送餐需求，社区工作人员会跟进处理。' }}</p>
  <div v-if="!ready" class="notice warning">提交申请需要完成演示身份核验，并通过社区归属审核。<RouterLink style="text-decoration:underline" to="/review">查看审核进度</RouterLink></div>
  <form class="form" @submit.prevent="submit">
    <div class="field"><label for="membership">服务社区</label><select id="membership" v-model.number="form.membership_id" required><option :value="0" disabled>请选择已审核社区</option><option v-for="m in approved" :key="m.id" :value="m.id">{{ m.community_name }} · {{ m.building }} {{ m.unit }} {{ m.room }}</option></select></div>
    <template v-if="category==='repair'"><div class="field"><label for="repair-type">报修类型</label><select id="repair-type" v-model="form.repair_type"><option>水电维修</option><option>门窗维修</option><option>公共设施</option><option>其他问题</option></select></div>
      <div class="field"><label for="repair-location">报修位置</label><input id="repair-location" v-model.trim="form.repair_location" required maxlength="200" placeholder="例如：厨房水槽"></div>
      <div class="field"><label for="repair-title">问题标题</label><input id="repair-title" v-model.trim="form.title" required maxlength="120" placeholder="例如：水龙头漏水"></div></template>
    <div class="field"><label for="description">{{ category==='repair' ? '问题描述' : '送餐需求说明' }}</label><textarea id="description" v-model.trim="form.description" required maxlength="2000" :placeholder="category==='repair' ? '请简单描述需要维修的问题' : '请填写演示餐食需求'"></textarea></div>
    <template v-if="category==='meal'"><div class="field"><label for="meal-count">餐食份数</label><input id="meal-count" v-model.number="form.meal_count" type="number" min="1" max="100" required></div>
      <div class="field"><label for="delivery">送餐地址（虚构）</label><input id="delivery" v-model.trim="form.delivery_details" required maxlength="300" placeholder="请输入虚构的送餐地址"></div></template>
    <div class="field"><label for="preferred-time">{{ category==='repair' ? '期望上门时间（可选）' : '期望送达时间' }}</label><input id="preferred-time" v-model="form.preferred_time" type="datetime-local" :required="category==='meal'"></div>
    <div v-if="category==='meal'" class="field"><label for="note">备注（可选）</label><textarea id="note" v-model.trim="form.note" maxlength="500" placeholder="可填写其他演示需求"></textarea></div>
    <div v-if="error" class="error" role="alert">{{ error }} <button type="button" class="text-button" @click="load">重试</button></div>
    <button class="btn btn-primary full" :disabled="busy || !ready">{{ busy ? '提交中…' : '提交申请' }}</button>
  </form><p class="help">本次申请为演示数据，不涉及支付或真实配送。</p>
</section></template>
