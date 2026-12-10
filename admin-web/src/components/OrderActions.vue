<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api, errorText } from '../../../shared/http'
import type { ServiceRequest } from '../../../shared/contracts'
import { useSession } from '../stores/session'
const props=defineProps<{item:ServiceRequest}>(), emit=defineEmits<{updated:[]}>(), session=useSession(), busy=ref(false)
async function advance(){
  const next:Record<string,string>={submitted:'accepted',accepted:'in_progress',in_progress:'completed'}
  const status=next[props.item.status];if(!status)return
  let note=''
  if(status==='completed'){
    try{const result=await ElMessageBox.prompt('请填写本次服务的完成说明。','完成处理',{confirmButtonText:'确认完成',cancelButtonText:'取消',inputType:'textarea',inputPlaceholder:'例如：演示处理已完成',inputValidator:(value:string)=>!!value?.trim() || '请填写完成说明'});note=result.value.trim()}catch{return}
  }
  busy.value=true
  try{await api(`/admin/requests/${props.item.id}/status`,session.token,{method:'PATCH',body:JSON.stringify({status,note})});ElMessage.success('工单状态已更新');emit('updated')}
  catch(e){ElMessage.error(errorText(e))}finally{busy.value=false}
}
</script>
<template><el-button v-if="item.status==='submitted'" type="primary" size="small" :loading="busy" @click="advance">接单</el-button><el-button v-else-if="item.status==='accepted'" type="primary" size="small" :loading="busy" @click="advance">开始处理</el-button><el-button v-else-if="item.status==='in_progress'" type="primary" size="small" :loading="busy" @click="advance">完成</el-button></template>
