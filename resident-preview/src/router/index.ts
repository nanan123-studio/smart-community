import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import IdentityView from '../views/IdentityView.vue'
import ReviewView from '../views/ReviewView.vue'
import ServiceView from '../views/ServiceView.vue'
import RequestFormView from '../views/RequestFormView.vue'
import RequestsView from '../views/RequestsView.vue'
import RequestDetailView from '../views/RequestDetailView.vue'
import ProfileView from '../views/ProfileView.vue'

const router = createRouter({ history: createWebHistory(), routes: [
  { path: '/', component: HomeView }, { path: '/login', component: LoginView }, { path: '/register', component: RegisterView },
  { path: '/identity', component: IdentityView, meta: { auth: true } }, { path: '/review', component: ReviewView, meta: { auth: true } },
  { path: '/services', component: ServiceView }, { path: '/repair', component: RequestFormView, props: { category: 'repair' }, meta: { auth: true } },
  { path: '/meal', component: RequestFormView, props: { category: 'meal' }, meta: { auth: true } },
  { path: '/requests', component: RequestsView, meta: { auth: true } }, { path: '/requests/:id', component: RequestDetailView, meta: { auth: true } },
  { path: '/profile', component: ProfileView, meta: { auth: true } },
] })
router.beforeEach(to => { if (to.meta.auth && !localStorage.getItem('smart-community-resident-session')) return { path: '/login', query: { next: to.fullPath } } })
export default router
