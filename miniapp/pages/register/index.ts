import { accessibility } from '../../behaviors/accessibility'
import {api,showError} from '../../services/api'
import type {Community,Session} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{communities:[] as Community[],communityIndex:0,types:['业主','租户','其他'],typeCodes:['owner','tenant','other'],typeIndex:0,form:{display_name:'',building:'',unit:'',room:''},busy:false,error:''},
  onLoad(){void this.load()},
  async load(){try{const communities=await api<Community[]>('/communities');this.setData({communities,error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  input(e:WechatMiniprogram.Input){const field=String(e.currentTarget.dataset.field);this.setData({[`form.${field}`]:e.detail.value})},
  communityChange(e:WechatMiniprogram.PickerChange){this.setData({communityIndex:Number(e.detail.value)})},
  typeChange(e:WechatMiniprogram.PickerChange){this.setData({typeIndex:Number(e.detail.value)})},
  async submit(){const c=this.data.communities[this.data.communityIndex];if(!c||!this.data.form.display_name||!this.data.form.building||!this.data.form.unit||!this.data.form.room){showError(new Error('请完整填写虚构资料'));return}this.setData({busy:true});try{const result=await api<{account_code:string}>('/dev/register','POST',{...this.data.form,community_id:c.id,resident_type:this.data.typeCodes[this.data.typeIndex]});const session=await api<Session>('/dev/session','POST',{account_code:result.account_code});wx.setStorageSync('smart-community-token',session.token);wx.redirectTo({url:'/pages/identity/index?new=1'})}catch(e){showError(e)}finally{this.setData({busy:false})}}
})
