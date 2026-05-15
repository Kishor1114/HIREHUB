import { createRouter, createWebHistory } from 'vue-router'
import LoginPage      from '../components/LoginPage.vue'
import RegisterStudent from '../components/RegisterStudent.vue'
import RegisterCompany from '../components/RegisterCompany.vue'
import AdminDashboard  from '../components/AdminDashboard.vue'
import AdminCompanies  from '../components/AdminCompanies.vue'
import AdminStudents   from '../components/AdminStudents.vue'
import AdminDrives     from '../components/AdminDrives.vue'
import CompanyDashboard from '../components/CompanyDashboard.vue'
import CompanyApplications from '../components/CompanyApplications.vue'
import CreateDrive     from '../components/CreateDrive.vue'
import StudentDashboard from '../components/StudentDashboard.vue'
import StudentDrives   from '../components/StudentDrives.vue'
import StudentHistory  from '../components/StudentHistory.vue'
import StudentProfile  from '../components/StudentProfile.vue'

const routes = [
  { path: '/',                    redirect: '/login' },
  { path: '/login',               component: LoginPage },
  { path: '/register/student',    component: RegisterStudent },
  { path: '/register/company',    component: RegisterCompany },
  { path: '/admin/dashboard',     component: AdminDashboard,   meta: { role: 'admin' } },
  { path: '/admin/companies',     component: AdminCompanies,   meta: { role: 'admin' } },
  { path: '/admin/students',      component: AdminStudents,    meta: { role: 'admin' } },
  { path: '/admin/drives',        component: AdminDrives,      meta: { role: 'admin' } },
  { path: '/company/dashboard',   component: CompanyDashboard, meta: { role: 'company' } },
  { path: '/company/applications/:driveId', component: CompanyApplications, meta: { role: 'company' } },
  { path: '/company/drives/create', component: CreateDrive,   meta: { role: 'company' } },
  { path: '/student/dashboard',   component: StudentDashboard, meta: { role: 'student' } },
  { path: '/student/drives',      component: StudentDrives,    meta: { role: 'student' } },
  { path: '/student/history',     component: StudentHistory,   meta: { role: 'student' } },
  { path: '/student/profile',     component: StudentProfile,   meta: { role: 'student' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const user = JSON.parse(localStorage.getItem('ppa_user') || 'null')
  if (to.meta.role && (!user || user.role !== to.meta.role)) {
    next('/login')
  } else {
    next()
  }
})

export default router
