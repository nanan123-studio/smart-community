import { accessibility } from '../../behaviors/accessibility'
import { api, requireLogin, showError } from '../../services/api'

interface Question {
  id: string
  label: string
  allow_unrated: boolean
}

interface EvaluationCommunity {
  id: number
  name: string
  submitted: boolean
}

interface Questionnaire {
  month: string
  questionnaire_version: number
  questions: Question[]
  communities: EvaluationCommunity[]
}

const ratingLabels = ['请选择满意度', '非常满意', '比较满意', '一般', '不太满意', '很不满意', '未体验或不了解']

Page({
  behaviors: [accessibility],
  data: {
    questionnaire: null as Questionnaire | null,
    communityIndex: 0,
    community: null as EvaluationCommunity | null,
    selections: {} as Record<string, number>,
    suggestion: '',
    ratingLabels,
    overallLabels: ratingLabels.slice(0, 6),
    loading: false,
    busy: false,
    error: '',
  },

  onShow() {
    if (requireLogin()) void this.load()
  },

  async load() {
    if (this.data.loading || this.data.busy) return
    this.setData({ loading: true, error: '' })
    try {
      const questionnaire = await api<Questionnaire>('/community-evaluations')
      const community = questionnaire.communities.find(item => item.id === this.data.community?.id)
        ?? questionnaire.communities.find(item => !item.submitted)
        ?? questionnaire.communities[0] ?? null
      const preserveDraft = community?.id === this.data.community?.id
        && questionnaire.month === this.data.questionnaire?.month
        && questionnaire.questionnaire_version === this.data.questionnaire?.questionnaire_version
      this.setData({
        questionnaire,
        community,
        communityIndex: community ? questionnaire.communities.indexOf(community) : 0,
        selections: preserveDraft ? this.data.selections : {},
        suggestion: preserveDraft ? this.data.suggestion : '',
      })
    } catch (error) {
      this.setData({ error: error instanceof Error ? error.message : '问卷加载失败' })
    } finally {
      this.setData({ loading: false })
    }
  },

  selectCommunity(event: WechatMiniprogram.PickerChange) {
    const communityIndex = Number(event.detail.value)
    const community = this.data.questionnaire?.communities[communityIndex]
    if (!community || community.id === this.data.community?.id) return
    this.setData({ community, communityIndex, selections: {}, suggestion: '' })
  },

  selectRating(event: WechatMiniprogram.PickerChange) {
    const id = String(event.currentTarget.dataset.id)
    this.setData({ [`selections.${id}`]: Number(event.detail.value) })
  },

  inputSuggestion(event: WechatMiniprogram.Input) {
    this.setData({ suggestion: event.detail.value })
  },

  async submit() {
    const { questionnaire, community, selections, suggestion, busy, loading, error } = this.data
    if (!questionnaire || !community || community.submitted || busy || loading || error) return
    const ratings: Record<string, number | null> = {}
    for (const question of questionnaire.questions) {
      const choice = selections[question.id]
      if (!choice) {
        showError(new Error(`请选择：${question.label}`))
        return
      }
      ratings[question.id] = choice === 6 ? null : 6 - choice
    }

    this.setData({ busy: true })
    let refresh = false
    try {
      await api('/community-evaluations', 'POST', {
        community_id: community.id,
        month: questionnaire.month,
        questionnaire_version: questionnaire.questionnaire_version,
        ratings,
        suggestion,
      })
      const submitted = { ...community, submitted: true }
      this.setData({
        community: submitted,
        'questionnaire.communities': questionnaire.communities.map(item => item.id === community.id ? submitted : item),
        selections: {},
        suggestion: '',
      })
      wx.showToast({ title: '评价已提交', icon: 'success' })
    } catch (failure) {
      showError(failure)
      refresh = true
    } finally {
      this.setData({ busy: false })
    }
    if (refresh) void this.load()
  },
})
