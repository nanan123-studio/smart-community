const labels:Record<string,string>={submitted:'待接单',accepted:'已接单',in_progress:'处理中',completed:'已完成',cancelled:'已取消',pending:'待审核',approved:'已通过',rejected:'未通过'}
export function statusLabel(status:string){return labels[status]||status}
export function chinaTime(value:string|null|undefined){if(!value)return '未填写';const d=new Date(new Date(value).getTime()+8*60*60*1000);if(Number.isNaN(d.getTime()))return '时间无效';const pad=(n:number)=>String(n).padStart(2,'0');return `${d.getUTCFullYear()}-${pad(d.getUTCMonth()+1)}-${pad(d.getUTCDate())} ${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`}
