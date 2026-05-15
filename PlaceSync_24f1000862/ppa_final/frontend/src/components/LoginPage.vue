<template>
  <div class="login-wrap d-flex align-items-center justify-content-center p-3" style="min-height:100vh;background:linear-gradient(135deg,#1a73e8,#0d47a1);">
    <div class="card shadow-lg p-4 w-100" style="max-width:400px;">
      <div class="text-center mb-4">
        <i class="bi bi-mortarboard-fill text-primary" style="font-size:3rem;"></i>
        <h4 class="fw-bold mt-2">Placement Portal</h4>
        <p class="text-muted small">Campus Recruitment Management</p>
      </div>
      <div v-if="error" class="alert alert-danger py-2 small">{{ error }}</div>
      <div class="mb-3">
        <label class="form-label fw-semibold small">Username</label>
        <input v-model="form.username" type="text" class="form-control" @keyup.enter="login" placeholder="Enter username" />
      </div>
      <div class="mb-4">
        <label class="form-label fw-semibold small">Password</label>
        <input v-model="form.password" type="password" class="form-control" @keyup.enter="login" placeholder="Enter password" />
      </div>
      <button class="btn btn-primary w-100 py-2 fw-semibold" @click="login" :disabled="loading">
        <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
        <i v-else class="bi bi-box-arrow-in-right me-2"></i>Login
      </button>
      <hr />
      <div class="text-center small">
        <span class="text-muted">Do not have an account?</span>
        <router-link to="/register/student" class="btn btn-link btn-sm py-0">Register as Student</router-link>|
        <router-link to="/register/company" class="btn btn-link btn-sm py-0">Register as Company</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'LoginPage',
  inject: ['setUser'],
  data() {
    return { form: { username: '', password: '' }, loading: false, error: '' }
  },
  methods: {
    async login() {
      this.error = ''
      if (!this.form.username || !this.form.password) { this.error = 'Fill in all fields'; return }
      this.loading = true
      try {
        const r = await axios.post('/api/auth/login', this.form)
        this.setUser(r.data.user)
        this.$emit('toast', 'Welcome, ' + r.data.user.username + '!')
        const dest = { admin: '/admin/dashboard', company: '/company/dashboard', student: '/student/dashboard' }
        this.$router.push(dest[r.data.user.role] || '/')
      } catch (e) {
        this.error = e.response?.data?.error || 'Login failed'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
