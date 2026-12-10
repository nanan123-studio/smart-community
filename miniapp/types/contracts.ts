export type Category = 'repair' | 'meal'
export interface Community { id:number; code:string; name:string; description:string }
export interface Membership { id:number; community_id:number; community_name:string; building:string; unit:string; room:string; review_status:string }
export interface Me { id:number; account_code:string; display_name:string; role:string; identity_status:string|null; memberships:Membership[] }
export interface RequestEvent { id:number; actor_name:string; new_status:string; note:string; created_at:string }
export interface ServiceRequest { id:number; request_no:string; title:string; category:Category; description:string; status:string; community_name:string; repair_location:string|null; meal_count:number|null; preferred_time:string|null; delivery_details:string|null; created_at:string; events:RequestEvent[] }
export interface Session { token:string; user:{role:string;account_code:string} }
