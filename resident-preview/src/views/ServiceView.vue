<script setup lang="ts">import { Bowl } from '@element-plus/icons-vue';import RepairIcon from '../../../shared/RepairIcon.vue'</script>
<template><section class="page"><h1>社区服务</h1><p class="subheading">选择需要的服务，填写申请后可在“我的申请”中查看进度。</p><div class="list">
  <RouterLink class="service-link" to="/repair"><RepairIcon /><span><strong>日常报修</strong><small>水电、门窗和公共设施问题</small></span></RouterLink>
  <RouterLink class="service-link" to="/meal"><Bowl /><span><strong>送餐服务</strong><small>提交餐食份数和送达时间</small></span></RouterLink>
</div></section></template>
