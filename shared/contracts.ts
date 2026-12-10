export type Category = 'repair' | 'meal'
export type RequestStatus = 'submitted' | 'accepted' | 'in_progress' | 'completed' | 'cancelled'
export interface Community { id: number; code: string; name: string; description: string; status: string }
export interface User { id: number; account_code: string; display_name: string; role: 'resident' | 'admin'; is_active: boolean }
export interface Membership {
  id: number; user_id: number; account_code: string; display_name: string; community_id: number; community_name: string
  building: string; unit: string; room: string; resident_type: string; identity_status: string; identity_provider: string | null
  review_status: 'pending' | 'approved' | 'rejected'; reviewed_at: string | null; created_at: string
}
export interface Me extends User { identity_status: string | null; identity_provider: string | null; memberships: Membership[]; communities: Community[] }
export interface RequestEvent { id: number; actor_id: number; actor_name: string; previous_status: string | null; new_status: RequestStatus; note: string; created_at: string }
export interface ServiceRequest {
  id: number; request_no: string; resident_id: number; resident_name: string; community_id: number; community_name: string
  membership_id: number; category: Category; title: string; description: string; status: RequestStatus; repair_type: string | null
  repair_location: string | null; meal_count: number | null; preferred_time: string | null; delivery_details: string | null
  created_at: string; updated_at: string; completed_at: string | null; is_demo: boolean; events: RequestEvent[]
}
export interface Stats { communities: Community[]; resident_count: number; pending_memberships: number; today_requests: number; submitted: number; in_progress: number; completed: number; recent_requests: ServiceRequest[] }
export interface SessionResponse { token: string; token_type: string; expires_at: string; user: User }
export const statusLabels: Record<RequestStatus, string> = { submitted: '待接单', accepted: '已接单', in_progress: '处理中', completed: '已完成', cancelled: '已取消' }
export const reviewLabels: Record<string, string> = { pending: '待审核', approved: '已通过', rejected: '未通过' }
export const categoryLabels: Record<Category, string> = { repair: '日常报修', meal: '送餐服务' }
export function chinaTime(value: string | null | undefined): string {
  if (!value) return '未填写'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '时间无效'
  return new Intl.DateTimeFormat('zh-CN', { timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false }).format(date)
}
