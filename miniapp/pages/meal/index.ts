import { accessibility } from '../../behaviors/accessibility'
import { api, requireLogin, showError } from '../../services/api'
import type { Me, ServiceRequest } from '../../types/contracts'

const MENU = [
  { id: 'tomato-egg', name: '番茄炒蛋', source: '社区助餐点' },
  { id: 'rice', name: '米饭', source: '社区助餐点' },
  { id: 'noodles', name: '葱油拌面', source: '邻里面馆' },
  { id: 'steamed-egg', name: '蒸蛋羹', source: '社区助餐点' },
  { id: 'bok-choy', name: '清炒小白菜', source: '邻里家常菜馆' },
  { id: 'congee', name: '白粥', source: '社区助餐点' },
  { id: 'mantou', name: '白面馒头', source: '社区助餐点' },
  { id: 'dumplings', name: '水饺', source: '邻里面馆' },
  { id: 'braised-pork', name: '红烧肉', source: '邻里家常菜馆' },
  { id: 'mapo-tofu', name: '麻婆豆腐', source: '邻里家常菜馆' },
  { id: 'tomato-egg-soup', name: '番茄蛋汤', source: '社区助餐点' },
]
const MAX_PORTIONS = 100

Page({
  behaviors: [accessibility],
  data: {
    menu: MENU.map(item => ({ ...item, quantity: 0 })),
    total: 0,
    portionOptions: Array.from({ length: MAX_PORTIONS + 1 }, (_, quantity) => `${quantity} 份`),
    membershipId: 0,
    ready: false,
    loading: false,
    busy: false,
    error: '',
    form: { note: '', delivery: '', date: '', time: '' },
  },

  onShow() {
    if (requireLogin()) void this.load()
  },

  async load() {
    this.setData({ loading: true, error: '' })
    try {
      const me = await api<Me>('/me')
      const membership = me.memberships.find(item => item.review_status === 'approved')
      this.setData({ membershipId: membership?.id ?? 0, ready: !!membership && me.identity_status === 'verified' })
    } catch (error) {
      this.setData({ ready: false, error: error instanceof Error ? error.message : '加载失败' })
    } finally {
      this.setData({ loading: false })
    }
  },

  changeQuantity(event: WechatMiniprogram.PickerChange) {
    const index = Number(event.currentTarget.dataset.index)
    const quantity = Number(event.detail.value)
    const { menu, total, busy } = this.data
    const item = menu[index]
    if (busy || !item || !Number.isInteger(quantity) || quantity < 0 || quantity > MAX_PORTIONS) return

    const nextTotal = total - item.quantity + quantity
    if (nextTotal > MAX_PORTIONS) {
      showError(new Error(`合计最多 ${MAX_PORTIONS} 份，该餐食还可选至 ${MAX_PORTIONS - total + item.quantity} 份`))
      return
    }
    this.setData({ [`menu[${index}].quantity`]: quantity, total: nextTotal })
  },

  input(event: WechatMiniprogram.Input) {
    this.setData({ [`form.${String(event.currentTarget.dataset.field)}`]: event.detail.value })
  },

  dateChange(event: WechatMiniprogram.PickerChange) {
    this.setData({ 'form.date': event.detail.value })
  },

  timeChange(event: WechatMiniprogram.PickerChange) {
    this.setData({ 'form.time': event.detail.value })
  },

  async submit() {
    const { ready, busy, loading, menu, form, membershipId, total } = this.data
    if (!ready || busy || loading) return
    const selected = menu.filter(item => item.quantity > 0)
    if (!selected.length) {
      showError(new Error('请先选择餐食'))
      return
    }

    const delivery = form.delivery.trim()
    if (!delivery || !form.date || !form.time) {
      showError(new Error('请填写送餐地址和期望送达日期、时间'))
      return
    }

    const description = selected.map(item => `${item.name} × ${item.quantity} 份（来源：${item.source}）`)
    if (form.note.trim()) description.push(`备注：${form.note.trim()}`)

    this.setData({ busy: true })
    try {
      const item = await api<ServiceRequest>('/requests', 'POST', {
        membership_id: membershipId,
        category: 'meal',
        title: `送餐：${selected.map(dish => dish.name).join('、')}`,
        description: description.join('\n'),
        meal_count: total,
        delivery_details: delivery,
        preferred_time: `${form.date}T${form.time}:00+08:00`,
      })
      wx.redirectTo({ url: `/pages/detail/index?id=${item.id}&created=1` })
    } catch (error) {
      showError(error)
    } finally {
      this.setData({ busy: false })
    }
  },
})
