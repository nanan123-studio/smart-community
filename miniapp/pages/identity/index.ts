import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin,showError} from '../../services/api'
import type {Me} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{me:null as Me|null,busy:false,isNew:false,error:''},
  onLoad(query:Record<string,string>){this.setData({isNew:query.new==='1'})},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{this.setData({me:await api<Me>('/me'),error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  async verify(){this.setData({busy:true});try{await api('/dev/verify-identity','POST');wx.redirectTo({url:'/pages/review/index'})}catch(e){showError(e)}finally{this.setData({busy:false})}},
  review(){wx.navigateTo({url:'/pages/review/index'})}
})
