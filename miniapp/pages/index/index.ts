import {api,showError} from '../../services/api'
import type {Me} from '../../types/contracts'
Page({
  data:{me:null as Me|null,community:'尚未选择社区',ready:false,error:''},
  onShow(){void this.load()},
  async load(){if(!wx.getStorageSync('smart-community-token')){this.setData({me:null,community:'尚未选择社区',ready:false});return}try{const me=await api<Me>('/me');this.setData({me,community:me.memberships[0]?.community_name||'尚未选择社区',ready:me.identity_status==='verified'&&me.memberships.some(m=>m.review_status==='approved'),error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  open(e:WechatMiniprogram.BaseEvent){const page=String(e.currentTarget.dataset.page);wx.navigateTo({url:`/pages/${page}/index`})},
  retry(){void this.load()},
})
