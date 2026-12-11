import { accessibility } from '../../behaviors/accessibility'
import {api,showError} from '../../services/api'
import type {Session} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{account:'resident_a',busy:false},
  input(e:WechatMiniprogram.Input){this.setData({account:e.detail.value})},
  choose(e:WechatMiniprogram.BaseEvent){this.setData({account:String(e.currentTarget.dataset.account)})},
  async login(){this.setData({busy:true});try{const session=await api<Session>('/dev/session','POST',{account_code:this.data.account});if(session.user.role!=='resident'){await api('/session','DELETE',undefined,session.token);throw new Error('请使用居民演示账号')}wx.setStorageSync('smart-community-token',session.token);wx.navigateBack({delta:1,fail(){wx.reLaunch({url:'/pages/index/index'})}})}catch(e){showError(e)}finally{this.setData({busy:false})}},
  register(){wx.navigateTo({url:'/pages/register/index'})}
})
