// 仅供开发者工具在本机连接；真机和正式环境需配置合法的 HTTPS 服务域名。
const BASE = 'http://127.0.0.1:8000/api/v1'
type Method = 'GET' | 'POST' | 'DELETE'
export function api<T>(path:string, method:Method='GET', data?:Record<string,unknown>, overrideToken?:string):Promise<T>{
  const token=overrideToken || (wx.getStorageSync('smart-community-token') as string || '')
  return new Promise((resolve,reject)=>wx.request({
    url: BASE+path, method, data, header: token ? { 'content-type':'application/json', Authorization:'Bearer '+token } : { 'content-type':'application/json' },
    success(response){
      if(response.statusCode>=200 && response.statusCode<300){resolve(response.data as T);return}
      const body=response.data as {error?:{message?:string;details?:Array<{message:string}>}}
      reject(new Error(body?.error?.details?.[0]?.message || body?.error?.message || `请求失败（${response.statusCode}）`))
    },fail(){reject(new Error('无法连接后台，请确认本机服务已启动。'))}
  }))
}
export function showError(error:unknown){wx.showToast({title:error instanceof Error ? error.message : '操作失败，请重试',icon:'none',duration:3000})}
export function requireLogin():boolean{if(wx.getStorageSync('smart-community-token'))return true;wx.navigateTo({url:'/pages/login/index'});return false}
