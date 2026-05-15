<template>
  <div>
    <!-- Navbar -->
    <nav v-if="user" class="navbar navbar-dark px-3 d-flex justify-content-between" style="background:linear-gradient(135deg,#0d47a1,#1a73e8);">
      <span class="navbar-brand fw-bold">
        <i class="bi bi-mortarboard-fill me-2"></i>PlacementPortal
      </span>
      <div class="d-flex align-items-center gap-3">
        <span class="text-white-50 small">
          <i class="bi bi-person-circle me-1"></i>{{ user.username }}
          <span class="badge ms-1" :class="roleBadge">{{ user.role }}</span>
        </span>
        <button class="btn btn-outline-light btn-sm" @click="logout">
          <i class="bi bi-box-arrow-right me-1"></i>Logout
        </button>
      </div>
    </nav>

    <!-- Toast notifications -->
    <div style="position:fixed;top:66px;right:18px;z-index:9999;min-width:280px;">
      <div v-for="t in toasts" :key="t.id" class="toast show align-items-center border-0 mb-2"
        :class="'text-bg-' + (t.type === 'error' ? 'danger' : t.type === 'info' ? 'info' : 'success')">
        <div class="d-flex">
          <div class="toast-body">
            <i class="bi me-2" :class="t.type === 'error' ? 'bi-x-circle' : t.type === 'info' ? 'bi-info-circle' : 'bi-check-circle'"></i>
            {{ t.message }}
          </div>
        </div>
      </div>
    </div>

    <!-- Layout: sidebar + main -->
    <div v-if="user" class="container-fluid">
      <div class="row">
        <nav class="col-md-2 d-none d-md-block py-3" style="min-height:calc(100vh - 56px);background:#fff;border-right:1px solid #e0e0e0;">
          <!-- Admin sidebar -->
          <ul v-if="user.role === 'admin'" class="nav flex-column">
            <li><router-link class="nav-link sidebar-link" to="/admin/dashboard"><i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/admin/companies"><i class="bi bi-building me-2"></i>Companies</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/admin/students"><i class="bi bi-people me-2"></i>Students</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/admin/drives"><i class="bi bi-briefcase me-2"></i>Drives</router-link></li>
          </ul>
          <!-- Company sidebar -->
          <ul v-else-if="user.role === 'company'" class="nav flex-column">
            <li><router-link class="nav-link sidebar-link" to="/company/dashboard"><i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/company/drives/create"><i class="bi bi-plus-circle me-2"></i>Create Drive</router-link></li>
          </ul>
          <!-- Student sidebar -->
          <ul v-else class="nav flex-column">
            <li><router-link class="nav-link sidebar-link" to="/student/dashboard"><i class="bi bi-speedometer2 me-2"></i>Dashboard</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/student/drives"><i class="bi bi-search me-2"></i>Browse Drives</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/student/history"><i class="bi bi-clock-history me-2"></i>My Applications</router-link></li>
            <li><router-link class="nav-link sidebar-link" to="/student/profile"><i class="bi bi-person me-2"></i>My Profile</router-link></li>
          </ul>
        </nav>
        <main class="col-md-10 ms-sm-auto py-4 px-4">
          <router-view @toast="showToast" />
        </main>
      </div>
    </div>

    <!-- Public pages (no sidebar) -->
    <div v-else>
      <router-view @toast="showToast" />
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'App',
  data() {
    return {
      user: null,
      toasts: []
    }
  },
  computed: {
    roleBadge() {
      return { admin: 'bg-danger', company: 'bg-warning text-dark', student: 'bg-success' }[this.user?.role] || 'bg-secondary'
    }
  },
  methods: {
    showToast(msg, type = 'success') {
      const id = Date.now()
      this.toasts.push({ id, message: msg, type })
      setTimeout(() => { this.toasts = this.toasts.filter(t => t.id !== id) }, 4000)
    },
    async logout() {
      await axios.post('/api/auth/logout')
      localStorage.removeItem('ppa_user')
      this.user = null
      this.$router.push('/login')
      this.showToast('Logged out', 'info')
    },
    async checkAuth() {
      try {
        const r = await axios.get('/api/auth/me')
        this.user = r.data.user
        localStorage.setItem('ppa_user', JSON.stringify(this.user))
        this.redirectHome()
      } catch {
        this.user = null
        localStorage.removeItem('ppa_user')
        this.$router.push('/login')
      }
    },
    redirectHome() {
      const dest = { admin: '/admin/dashboard', company: '/company/dashboard', student: '/student/dashboard' }
      this.$router.push(dest[this.user?.role] || '/login')
    }
  },
  provide() {
    return {
      setUser: (u) => { this.user = u; localStorage.setItem('ppa_user', JSON.stringify(u)) },
      getUser: () => this.user
    }
  },
  mounted() {
    this.checkAuth()
  }
}
</script>

<style>
body { background: #f4f6fb; font-family: 'Segoe UI', sans-serif; }
.sidebar-link { color: #444; border-radius: 8px; margin: 2px 8px; padding: 10px 16px; }
.sidebar-link:hover, .sidebar-link.router-link-active { background: #e8f0fe; color: #1a73e8; font-weight: 600; }
.card { border: none; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.07); }
.stat-card { border-left: 4px solid #1a73e8; }
.stat-card.green { border-left-color: #34a853; }
.stat-card.orange { border-left-color: #fbbc04; }
.stat-card.red { border-left-color: #ea4335; }
</style>
