import {api,requireLogin,showError} from '../../services/api'
import type {Me,ServiceRequest} from '../../types/contracts'
Page({
  data:{membershipId:0,ready:false,form:{description:'',meal_count:'1',delivery_details:'',date:'',time:''},busy:false,error:''},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{const me=await api<Me>('/me');const m=me.memberships.find(x=>x.review_status==='approved');this.setData({membershipId:m?.id||0,ready:!!m&&me.identity_status==='verified',error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  input(e:WechatMiniprogram.Input){this.setData({[`form.${String(e.currentTarget.dataset.field)}`]:e.detail.value})},
  dateChange(e:WechatMiniprogram.PickerChange){this.setData({'form.date':e.detail.value})},
  timeChange(e:WechatMiniprogram.PickerChange){this.setData({'form.time':e.detail.value})},
  async submit(){if(!this.data.ready)return;const f=this.data.form;const count=Number(f.meal_count);if(!f.description||!f.delivery_details||!f.date||!f.time||!Number.isInteger(count)||count<1){showError(new Error('请完整填写送餐信息'));return}this.setData({busy:true});try{const item=await api<ServiceRequest>('/requests','POST',{membership_id:this.data.membershipId,category:'meal',title:'送餐服务申请',description:f.description,meal_count:count,delivery_details:f.delivery_details,preferred_time:`${f.date}T${f.time}:00+08:00`});wx.redirectTo({url:`/pages/detail/index?id=${item.id}&created=1`})}catch(e){showError(e)}finally{this.setData({busy:false})}}
})
