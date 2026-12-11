import { accessibility } from '../../behaviors/accessibility'
import { api } from '../../services/api'
import type { Me } from '../../types/contracts'

Page({
  behaviors: [accessibility],
  data: {
    me: null as Me | null,
    community: '',
    ready: false,
    loading: false,
    error: '',
    services: [
      { page: 'repair', title: '日常报修', description: '提交故障与设施问题', icon: 'repair' },
      { page: 'meal', title: '送餐服务', description: '填写送餐需求', icon: 'meal' },
    ],
    shortcuts: [
      { page: 'requests', title: '我的申请', description: '查看服务办理进度', icon: 'requests' },
      { page: 'evaluation', title: '居民评价', description: '填写社区满意度问卷', icon: 'evaluation' },
      { page: 'profile', title: '个人中心', description: '查看账号与社区归属', icon: 'profile' },
    ],
  },

  onShow() {
    void this.load()
  },

  async load() {
    if (!wx.getStorageSync('smart-community-token')) {
      this.setData({ me: null, community: '', ready: false, error: '' })
      return
    }
    this.setData({ loading: true, error: '' })
    try {
      const me = await api<Me>('/me')
      const approved = me.memberships.find(membership => membership.review_status === 'approved')
      this.setData({
        me,
        community: approved?.community_name ?? me.memberships[0]?.community_name ?? '',
        ready: me.identity_status === 'verified' && !!approved,
      })
    } catch (error) {
      this.setData({ error: error instanceof Error ? error.message : '加载失败' })
    } finally {
      this.setData({ loading: false })
    }
  },
})
