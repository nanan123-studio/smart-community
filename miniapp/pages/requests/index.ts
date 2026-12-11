import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin} from '../../services/api'
import {chinaTime,statusLabel} from '../../utils/display'
import type {ServiceRequest} from '../../types/contracts'
Page({
  behaviors: [accessibility],
  data:{items:[] as Array<ServiceRequest & {statusText:string;createdText:string;categoryText:string}>,loading:false,error:''},
  onShow(){if(requireLogin())void this.load()},
  async load(){this.setData({loading:true});try{const items=await api<ServiceRequest[]>('/requests');this.setData({items:items.map(x=>({...x,statusText:statusLabel(x.status),createdText:chinaTime(x.created_at),categoryText:x.category==='repair'?'日常报修':'送餐服务'})),error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}finally{this.setData({loading:false})}},
  detail(e:WechatMiniprogram.BaseEvent){wx.navigateTo({url:`/pages/detail/index?id=${Number(e.currentTarget.dataset.id)}`})}
})
