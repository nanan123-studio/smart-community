import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import LoginView from '../views/LoginView.vue'
import MembersView from '../views/MembersView.vue'
import OrdersView from '../views/OrdersView.vue'
import OrderDetailView from '../views/OrderDetailView.vue'
import CommunityView from '../views/CommunityView.vue'
import PendingView from '../views/PendingView.vue'
const router=createRouter({history:createWebHistory(),routes:[
  {path:'/login',component:LoginView,meta:{public:true}}, {path:'/',component:DashboardView}, {path:'/members',component:MembersView},
  {path:'/repair',component:OrdersView,props:{category:'repair'}}, {path:'/meal',component:OrdersView,props:{category:'meal'}},
  {path:'/requests/:id',component:OrderDetailView}, {path:'/community',component:CommunityView},
  {path:'/pending/:module',component:PendingView},
]})
router.beforeEach(to=>{if(!to.meta.public&&!localStorage.getItem('smart-community-admin-session'))return {path:'/login'}})
export default router
