import { accessibility } from '../../behaviors/accessibility'
import {api,requireLogin,showError} from '../../services/api'
import {chinaTime,statusLabel} from '../../utils/display'
import type {ServiceRequest} from '../../types/contracts'
type ViewItem=ServiceRequest & {statusText:string;createdText:string;preferredText:string;categoryText:string;eventViews:Array<{id:number;statusText:string;actor_name:string;note:string;createdText:string}>}
Page({
  behaviors: [accessibility],
  data:{id:0,item:null as ViewItem|null,created:false,error:''},
  onLoad(query:Record<string,string>){this.setData({id:Number(query.id),created:query.created==='1'})},
  onShow(){if(requireLogin())void this.load()},
  async load(){try{const x=await api<ServiceRequest>(`/requests/${this.data.id}`);this.setData({item:{...x,statusText:statusLabel(x.status),createdText:chinaTime(x.created_at),preferredText:chinaTime(x.preferred_time),categoryText:x.category==='repair'?'日常报修':'送餐服务',eventViews:x.events.map(e=>({id:e.id,statusText:statusLabel(e.new_status),actor_name:e.actor_name,note:e.note,createdText:chinaTime(e.created_at)}))},error:''})}catch(e){this.setData({error:e instanceof Error?e.message:'加载失败'})}},
  cancel(){wx.showModal({title:'取消申请',content:'确定取消这条待接单申请吗？',success:res=>{if(res.confirm)void this.doCancel()}})},
  async doCancel(){try{await api(`/requests/${this.data.id}/cancel`,'POST');await this.load()}catch(e){showError(e)}}
})
