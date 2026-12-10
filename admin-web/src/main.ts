import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { ElAlert, ElButton, ElConfigProvider, ElInput, ElLoading, ElOption, ElSelect, ElTable, ElTableColumn, ElTimeline, ElTimelineItem } from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import './styles/main.css'
const app=createApp(App).use(createPinia()).use(router)
for(const component of [ElAlert,ElButton,ElConfigProvider,ElInput,ElOption,ElSelect,ElTable,ElTableColumn,ElTimeline,ElTimelineItem]) app.use(component)
app.directive('loading',ElLoading.directive)
app.mount('#app')
