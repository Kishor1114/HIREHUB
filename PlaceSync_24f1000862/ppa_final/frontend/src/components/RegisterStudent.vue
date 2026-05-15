<template>
  <div class="login-wrap d-flex align-items-center justify-content-center p-3" style="min-height:100vh;background:linear-gradient(135deg,#1a73e8,#0d47a1);">
    <div class="card shadow-lg p-4 w-100" style="max-width:520px;">
      <div class="text-center mb-3">
        <i class="bi bi-person-plus-fill text-primary" style="font-size:2.5rem;"></i>
        <h5 class="fw-bold mt-2">Student Registration</h5>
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
          <label class="form-label small fw-semibold">Full Name *</label>
          <input v-model="form.full_name" type="text" class="form-control" :class="{'is-invalid': errors.full_name}" />
          <div class="invalid-feedback">{{ errors.full_name }}</div>
        </div>
        <div class="col-6">
          <label class="form-label small fw-semibold">Department *</label>
          <select v-model="form.department" class="form-select" :class="{'is-invalid': errors.department}">
            <option value="">Select</option>
            <option>Computer Science</option>
            <option>Computer Science and Engineering</option>
            <option>Information Technology</option>
            <option>Electronics and Communication</option>
            <option>Mechanical Engineering</option>
            <option>Civil Engineering</option>
            <option>Electrical Engineering</option>
          </select>
          <div class="invalid-feedback">{{ errors.department }}</div>
        </div>
        <div class="col-3">
          <label class="form-label small fw-semibold">CGPA *</label>
          <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" :class="{'is-invalid': errors.cgpa}" />
          <div class="invalid-feedback">{{ errors.cgpa }}</div>
        </div>

        <div class="col-3">
          <label class="form-label small fw-semibold">Age *</label>
          <input type="number" />
        </div>
        <div class="col-3">
          <label class="form-label small fw-semibold">Year *</label>
          <select v-model="form.year_of_study" class="form-select" :class="{'is-invalid': errors.year}">
            <option value="">—</option>
            <option value="1">1st</option><option value="2">2nd</option>
            <option value="3">3rd</option><option value="4">4th</option>
          </select>
          <div class="invalid-feedback">{{ errors.year }}</div>
        </div>
        <div class="col-12">
          <label class="form-label small fw-semibold">Phone</label>
          <input v-model="form.phone" type="tel" class="form-control" placeholder="Optional" />
        </div>
      </div>
      <button class="btn btn-primary w-100 mt-3 py-2 fw-semibold" @click="submit" :disabled="loading">
        <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>Register
      </button>
      <div class="text-center mt-2">
        <router-link to="/login" class="btn btn-link btn-sm">Already have an account? Login</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'RegisterStudent',
  data() {
    return {
      form: { username: '', email: '', password: '', confirm_password: '', full_name: '', department: '', cgpa: '', year_of_study: '', phone: '' },
      loading: false, errors: {}
    }
  },
  methods: {
    validate() {
      this.errors = {}
      if (!this.form.username)                                       this.errors.username = 'Required'
      if (!/^[^@]+@[^@]+\.[^@]+$/.test(this.form.email))           this.errors.email = 'Valid email required'
      if (!this.form.password || this.form.password.length < 6)     this.errors.password = 'Min 6 chars'
      if (this.form.password !== this.form.confirm_password)        this.errors.cp = 'Passwords do not match'
      if (!this.form.full_name)                                     this.errors.full_name = 'Required'
      if (!this.form.department)                                    this.errors.department = 'Required'
      if (this.form.cgpa === '' || this.form.cgpa < 0 || this.form.cgpa > 10) this.errors.cgpa = 'Must be 0–10'
      if (!this.form.year_of_study)                                 this.errors.year = 'Required'
      return Object.keys(this.errors).length === 0
    },
    async submit() {
      if (!this.validate()) return
      this.loading = true
      try {
        await axios.post('/api/auth/register/student', this.form)
        this.$emit('toast', 'Registered! Please login.')
        this.$router.push('/login')
      } catch (e) {
        this.errors.global = e.response?.data?.error || 'Registration failed'
      } finally { this.loading = false }
    }
  }
}
</script>
