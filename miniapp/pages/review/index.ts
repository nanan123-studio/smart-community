import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin} from '../../services/api'
import {statusLabel} from '../../utils/display'
import type {Me} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{me:null as Me|null,community:'未选择',review:'未申请',error:''},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{const me=await api<Me>('/me');this.setData({me,community:me.memberships[0]?.community_name||'未选择',review:statusLabel(me.memberships[0]?.review_status||'未申请'),error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  identity(){wx.navigateTo({url:'/pages/identity/index'})}
})
