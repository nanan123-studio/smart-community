import { existsSync, readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root=dirname(fileURLToPath(import.meta.url))
const app=JSON.parse(readFileSync(join(root,'app.json'),'utf8'))
JSON.parse(readFileSync(join(root,'project.config.json'),'utf8'))
if(!Array.isArray(app.pages) || !app.pages.length) throw new Error('app.json 缺少页面列表')
for(const page of app.pages){
  for(const extension of ['.ts','.wxml','.json']){
    const path=join(root,page+extension)
    if(!existsSync(path)) throw new Error(`页面文件不存在: ${path}`)
    if(extension==='.json') JSON.parse(readFileSync(path,'utf8'))
  }
}
console.log(`小程序配置 JSON 和 ${app.pages.length} 组页面文件检查通过；原生编译仍需微信开发者工具。`)
