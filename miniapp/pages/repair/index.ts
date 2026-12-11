import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin,showError} from '../../services/api'
import type {Me,ServiceRequest} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{membershipId:0,ready:false,types:['水电维修','门窗维修','公共设施','其他问题'],typeIndex:0,form:{title:'',description:'',repair_location:''},busy:false,error:''},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{const me=await api<Me>('/me');const m=me.memberships.find(x=>x.review_status==='approved');this.setData({membershipId:m?.id||0,ready:!!m&&me.identity_status==='verified',error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  input(e:WechatMiniprogram.Input){this.setData({[`form.${String(e.currentTarget.dataset.field)}`]:e.detail.value})},
  typeChange(e:WechatMiniprogram.PickerChange){this.setData({typeIndex:Number(e.detail.value)})},
  async submit(){if(!this.data.ready)return;const f=this.data.form;if(!f.title||!f.description||!f.repair_location){showError(new Error('请完整填写报修信息'));return}this.setData({busy:true});try{const result=await api<ServiceRequest>('/requests','POST',{membership_id:this.data.membershipId,category:'repair',...f,repair_type:this.data.types[this.data.typeIndex]});wx.redirectTo({url:`/pages/detail/index?id=${result.id}&created=1`})}catch(e){showError(e)}finally{this.setData({busy:false})}}
})
