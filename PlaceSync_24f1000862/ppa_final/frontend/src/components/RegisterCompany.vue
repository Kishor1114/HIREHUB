<template>
  <div class="d-flex align-items-center justify-content-center p-3" style="min-height:100vh;background:linear-gradient(135deg,#1a73e8,#0d47a1);">
    <div class="card shadow-lg p-4 w-100" style="max-width:480px;">
      <div class="text-center mb-3">
        <i class="bi bi-building-add text-warning" style="font-size:2.5rem;"></i>
        <h5 class="fw-bold mt-2">Company Registration</h5>
        <p class="text-muted small">Admin approval required before creating drives</p>
      </div>
      <div v-if="errors.global" class="alert alert-danger py-2 small">{{ errors.global }}</div>
      <div class="row g-2">
        <div class="col-6">
          <label class="form-label small fw-semibold">Username *</label>
          <input v-model="form.username" type="text" class="form-control" :class="{'is-invalid': errors.username}" />
          <div class="invalid-feedback">{{ errors.username }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">Email *</label>
          <input v-model="form.email" type="email" class="form-control" :class="{'is-invalid': errors.email}" />
          <div class="invalid-feedback">{{ errors.email }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">Password *</label>
          <input v-model="form.password" type="password" class="form-control" :class="{'is-invalid': errors.password}" />
          <div class="invalid-feedback">{{ errors.password }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">Confirm Password *</label>
          <input v-model="form.confirm_password" type="password" class="form-control" :class="{'is-invalid': errors.cp}" />
          <div class="invalid-feedback">{{ errors.cp }}</div>
        </div>
        <div class="col-12">
          <label class="form-label small fw-semibold">Company Name *</label>
          <input v-model="form.company_name" type="text" class="form-control" :class="{'is-invalid': errors.company_name}" />
          <div class="invalid-feedback">{{ errors.company_name }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">HR Contact *</label>
          <input v-model="form.hr_contact" type="text" class="form-control" :class="{'is-invalid': errors.hr_contact}" />
          <div class="invalid-feedback">{{ errors.hr_contact }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">Website</label>
          <input v-model="form.website" type="url" class="form-control" placeholder="https://..." />
        </div>
        <div class="col-12">
          <label class="form-label small fw-semibold">Description</label>
          <textarea v-model="form.description" class="form-control" rows="2"></textarea>
        </div>
      </div>
      <button class="btn btn-warning w-100 mt-3 py-2 fw-semibold text-dark" @click="submit" :disabled="loading">
        <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>Register Company
      </button>
      <div class="text-center mt-2">
        <router-link to="/login" class="btn btn-link btn-sm">Already registered? Login</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'RegisterCompany',
  data() {
    return {
      form: { username: '', email: '', password: '', confirm_password: '', company_name: '', hr_contact: '', website: '', description: '' },
      loading: false, errors: {}
    }
  },
  methods: {
    validate() {
      this.errors = {}
      if (!this.form.username)                                     this.errors.username = 'Required'
      if (!/^[^@]+@[^@]+\.[^@]+$/.test(this.form.email))         this.errors.email = 'Valid email required'
      if (!this.form.password || this.form.password.length < 6)   this.errors.password = 'Min 6 chars'
      if (this.form.password !== this.form.confirm_password)      this.errors.cp = 'Passwords do not match'
      if (!this.form.company_name)                                this.errors.company_name = 'Required'
      if (!this.form.hr_contact)                                  this.errors.hr_contact = 'Required'
      return Object.keys(this.errors).length === 0
    },
    async submit() {
      if (!this.validate()) return
      this.loading = true
      try {
        await axios.post('/api/auth/register/company', this.form)
        this.$emit('toast', 'Company registered! Awaiting admin approval.', 'info')
        this.$router.push('/login')
      } catch (e) {
        this.errors.global = e.response?.data?.error || 'Registration failed'
      } finally { this.loading = false }
    }
  }
}
</script>
