import { expect, test, type Page } from '@playwright/test'
import { mkdirSync } from 'node:fs'

const residentUrl='http://127.0.0.1:5173', adminUrl='http://127.0.0.1:5174'

function captureErrors(page:Page, errors:string[], label:string){
  page.on('pageerror',e=>errors.push(`${label}: ${e.message}`))
  page.on('console',message=>{if(message.type()==='error')errors.push(`${label}: ${message.text()}`)})
}

async function adminLogin(page:Page) {
  await page.goto(adminUrl+'/login')
  await page.getByLabel('演示账号').fill('manager_a')
  await page.getByRole('button',{name:'登录管理平台'}).click()
  await expect(page.getByRole('heading',{name:'运营总览'})).toBeVisible()
}

async function completeOrder(page:Page, title:string) {
  const row=page.getByRole('row').filter({hasText:title}).first()
  await expect(row).toBeVisible()
  await row.getByRole('button',{name:'接单'}).click()
  await expect(row.getByRole('button',{name:'开始处理'})).toBeVisible()
  await row.getByRole('button',{name:'开始处理'}).click()
  await expect(row.getByRole('button',{name:'完成',exact:true})).toBeVisible()
  await row.getByRole('button',{name:'完成',exact:true}).click()
  await page.getByPlaceholder('例如：演示处理已完成').fill('演示服务已完成')
  await page.getByRole('button',{name:'确认完成'}).click()
  await expect(row.getByText('已完成')).toBeVisible()
}

test('居民注册、核验、管理员审核及报修全过程', async ({browser})=>{
  const mobile=await browser.newContext({viewport:{width:390,height:844}})
  const adminContext=await browser.newContext({viewport:{width:1440,height:900}})
  const resident=await mobile.newPage(), admin=await adminContext.newPage()
  const errors:string[]=[]
  captureErrors(resident,errors,'resident');captureErrors(admin,errors,'admin')
  const name='浏览器演示'+Date.now().toString().slice(-6)
  await resident.goto(residentUrl+'/register')
  await resident.getByLabel('演示昵称').fill(name)
  await resident.getByLabel('楼栋（虚构）').fill('演示1栋')
  await resident.getByLabel('单元（虚构）').fill('演示1单元')
  await resident.getByLabel('房号（虚构）').fill('演示101')
  await resident.getByRole('button',{name:'创建账号'}).click()
  await expect(resident.getByText('账号创建成功')).toBeVisible()
  await resident.getByRole('button',{name:'完成演示核验'}).click()
  await expect(resident.getByText('待审核',{exact:true})).toBeVisible()
  await resident.goto(residentUrl+'/repair')
  await expect(resident.getByRole('button',{name:'提交申请'})).toBeDisabled()

  await adminLogin(admin)
  mkdirSync('data/qa',{recursive:true})
  await admin.screenshot({path:'data/qa/admin-dashboard.png',fullPage:true})
  await admin.getByRole('link',{name:'居民管理'}).click()
  const member=admin.getByRole('row').filter({hasText:name}).first()
  await expect(member).toBeVisible()
  await member.getByRole('button',{name:'通过',exact:true}).click()
  await admin.getByRole('button',{name:'确认',exact:true}).click()
  await expect(member.getByText('已通过')).toBeVisible()

  await resident.goto(residentUrl+'/review')
  await expect(resident.locator('span.status.approved')).toHaveText('已通过')
  await resident.goto(residentUrl+'/repair')
  await resident.getByLabel('报修位置').fill('虚构厨房水槽')
  await resident.getByLabel('问题标题').fill('厨房水龙头漏水')
  await resident.getByLabel('问题描述').fill('演示：水龙头持续滴水')
  await resident.getByRole('button',{name:'提交申请'}).click()
  await expect(resident.getByText('申请已提交')).toBeVisible()
  await admin.getByRole('link',{name:'报修管理'}).click()
  await completeOrder(admin,'厨房水龙头漏水')
  await resident.reload()
  await expect(resident.getByText('已完成',{exact:true}).first()).toBeVisible()
  await resident.goto(residentUrl+'/')
  await resident.screenshot({path:'data/qa/resident-home.png',fullPage:true})
  expect(errors).toEqual([])
  await mobile.close();await adminContext.close()
})

test('居民送餐申请与管理员处理同步',async({browser})=>{
  const mobile=await browser.newContext({viewport:{width:390,height:844}}), adminContext=await browser.newContext({viewport:{width:1440,height:900}})
  const resident=await mobile.newPage(), admin=await adminContext.newPage()
  const errors:string[]=[];captureErrors(resident,errors,'resident');captureErrors(admin,errors,'admin')
  await resident.goto(residentUrl+'/login')
  await resident.getByLabel('演示账号').fill('resident_a')
  await resident.getByRole('button',{name:'登录',exact:true}).click()
  await resident.goto(residentUrl+'/meal')
  await resident.getByLabel('送餐需求说明').fill('演示午餐，需要清淡餐食')
  await resident.getByLabel('餐食份数').fill('2')
  await resident.getByLabel('送餐地址（虚构）').fill('演示一栋一单元101')
  const tomorrow=new Date(Date.now()+86400000)
  const pad=(n:number)=>String(n).padStart(2,'0')
  await resident.getByLabel('期望送达时间').fill(`${tomorrow.getFullYear()}-${pad(tomorrow.getMonth()+1)}-${pad(tomorrow.getDate())}T12:30`)
  await resident.getByRole('button',{name:'提交申请'}).click()
  await expect(resident.getByText('申请已提交')).toBeVisible()
  const requestNo=await resident.locator('.success').innerText()
  await adminLogin(admin);await admin.getByRole('link',{name:'送餐管理'}).click()
  const no=requestNo.match(/DEMO-[A-Z0-9-]+/)?.[0];expect(no).toBeTruthy()
  await completeOrder(admin,no!)
  await resident.reload();await expect(resident.getByText('已完成',{exact:true}).first()).toBeVisible()
  expect(errors).toEqual([])
  await mobile.close();await adminContext.close()
})

test('指定页面可打开并具备响应式布局',async({browser})=>{
  const mobile=await browser.newContext({viewport:{width:390,height:844}}), desktop=await browser.newContext({viewport:{width:1440,height:900}})
  const resident=await mobile.newPage(), admin=await desktop.newPage()
  await resident.goto(residentUrl+'/login');await resident.getByLabel('演示账号').fill('resident_a');await resident.getByRole('button',{name:'登录',exact:true}).click()
  for(const [path,heading] of [['/','社区服务'],['/register','注册演示账号'],['/repair','日常报修'],['/meal','送餐服务'],['/requests','我的申请']] as const){await resident.goto(residentUrl+path);await expect(resident.getByRole('heading',{name:heading})).toBeVisible()}
  await adminLogin(admin)
  for(const [path,heading] of [['/','运营总览'],['/members','居民管理'],['/repair','报修管理'],['/meal','送餐管理']] as const){await admin.goto(adminUrl+path);await expect(admin.getByRole('heading',{name:heading})).toBeVisible()}
  expect(await resident.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy()
  expect(await admin.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy()
  await mobile.close();await desktop.close()
})

test('真实 HTTP 接口阻止跨社区访问和非法状态',async({request})=>{
  const base='http://127.0.0.1:8000/api/v1'
  const login=async(account_code:string)=>{
    const response=await request.post(base+'/dev/session',{data:{account_code}});expect(response.ok()).toBeTruthy()
    const body=await response.json();return {Authorization:`Bearer ${body.token}`}
  }
  expect((await request.get(base+'/requests')).status()).toBe(401)
  const a=await login('resident_a'),b=await login('resident_b'),managerA=await login('manager_a'),managerB=await login('manager_b')
  const me=await (await request.get(base+'/me',{headers:a})).json()
  const created=await request.post(base+'/requests',{headers:a,data:{membership_id:me.memberships[0].id,category:'repair',title:'演示权限隔离检查',description:'虚构工单',repair_type:'水电维修',repair_location:'演示位置'}})
  expect(created.status()).toBe(201);const order=await created.json()
  expect((await request.get(base+`/requests/${order.id}`,{headers:b})).status()).toBe(404)
  expect((await request.get(base+`/admin/requests/${order.id}`,{headers:managerB})).status()).toBe(404)
  expect((await request.patch(base+`/admin/requests/${order.id}/status`,{headers:managerB,data:{status:'accepted'}})).status()).toBe(404)
  expect((await request.patch(base+`/admin/requests/${order.id}/status`,{headers:managerA,data:{status:'completed',note:'不允许跳过步骤'}})).status()).toBe(409)
  expect((await request.post(base+`/requests/${order.id}/cancel`,{headers:a})).status()).toBe(200)
  expect((await request.patch(base+`/admin/requests/${order.id}/status`,{headers:managerA,data:{status:'accepted'}})).status()).toBe(409)
})

test('窄屏下导航和内容无横向溢出',async({browser})=>{
  const mobile=await browser.newContext({viewport:{width:360,height:800}}), narrow=await browser.newContext({viewport:{width:768,height:900}})
  const resident=await mobile.newPage(),admin=await narrow.newPage(),errors:string[]=[]
  captureErrors(resident,errors,'resident');captureErrors(admin,errors,'admin')
  await resident.goto(residentUrl+'/');await expect(resident.getByRole('heading',{name:'社区服务'})).toBeVisible()
  expect(await resident.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy()
  await adminLogin(admin);await expect(admin.getByRole('heading',{name:'运营总览'})).toBeVisible()
  expect(await admin.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBeTruthy()
  expect(errors).toEqual([])
  await mobile.close();await narrow.close()
})

test('API 文档无需外部 CDN 即可在浏览器渲染',async({page})=>{
  const errors:string[]=[],external:string[]=[];captureErrors(page,errors,'docs')
  await page.route('**/*',route=>{if(!route.request().url().startsWith('http://127.0.0.1:8000/')){external.push(route.request().url());return route.abort()}return route.continue()})
  await page.goto('http://127.0.0.1:8000/docs')
  await expect(page.locator('.swagger-ui .info')).toBeVisible()
  await expect(page.getByText('智慧社区统一 API').first()).toBeVisible()
  expect(errors).toEqual([]);expect(external).toEqual([])
})
