import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin,showError} from '../../services/api'
import {statusLabel} from '../../utils/display'
import type {Me} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{me:null as Me|null,community:'未选择',address:'未填写',review:'未申请',error:''},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{const me=await api<Me>('/me');const m=me.memberships[0];this.setData({me,community:m?.community_name||'未选择',address:m?`${m.building} ${m.unit} ${m.room}`:'未填写',review:statusLabel(m?.review_status||'未申请'),error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  async logout(){try{await api('/session','DELETE')}catch(e){showError(e)}finally{wx.removeStorageSync('smart-community-token');wx.reLaunch({url:'/pages/index/index'})}},
  review(){wx.navigateTo({url:'/pages/review/index'})}
})
