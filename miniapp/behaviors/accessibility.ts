const STORAGE_KEY = 'smart-community-senior-mode'

export const accessibility = Behavior({
  data: { seniorMode: false },

  pageLifetimes: {
    show() {
      this.setData({ seniorMode: wx.getStorageSync(STORAGE_KEY) === true })
    },
  },

  methods: {
    toggleSeniorMode() {
      const seniorMode = wx.getStorageSync(STORAGE_KEY) !== true
      wx.setStorageSync(STORAGE_KEY, seniorMode)
      this.setData({ seniorMode })
    },
  },
})
