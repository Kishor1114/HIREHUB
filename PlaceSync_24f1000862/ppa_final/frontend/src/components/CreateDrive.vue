<template>
  <div>
    <div class="d-flex align-items-center mb-4 gap-3">
      <router-link to="/company/dashboard" class="btn btn-outline-secondary btn-sm"><i class="bi bi-arrow-left"></i></router-link>
      <h4 class="fw-bold mb-0"><i class="bi bi-plus-circle me-2 text-primary"></i>Create a Drive</h4>
    </div>
    <div class="card p-4" style="max-width:680px;">
      <div class="row g-3">
        <div class="col-md-6">
          <label class="form-label fw-semibold small">Drive Name *</label>
          <input v-model="form.drive_name" type="text" class="form-control" :class="{'is-invalid': errors.drive_name}" placeholder="e.g. Campus Drive 2025" />
          <div class="invalid-feedback">{{ errors.drive_name }}</div>
        </div>
        <div class="col-md-6">
          <label class="form-label fw-semibold small">Job Title *</label>
          <input v-model="form.job_title" type="text" class="form-control" :class="{'is-invalid': errors.job_title}" placeholder="e.g. Software Engineer" />
          <div class="invalid-feedback">{{ errors.job_title }}</div>
        </div>
        <div class="col-12">
          <label class="form-label fw-semibold small">Job Description</label>
          <textarea v-model="form.job_description" class="form-control" rows="4" placeholder="Role, responsibilities, requirements..."></textarea>
        </div>
        <div class="col-md-6">
          <label class="form-label fw-semibold small">Salary (CTC)</label>
          <input v-model="form.salary" type="text" class="form-control" placeholder="e.g. 6 LPA" />
        </div>
        <div class="col-md-6">
          <label class="form-label fw-semibold small">Location</label>
          <input v-model="form.location" type="text" class="form-control" placeholder="e.g. Bangalore, Remote" />
        </div>
        <div class="col-12">
          <hr class="my-1" />
          <p class="fw-semibold small text-uppercase text-muted mb-2">Eligibility Criteria</p>
        </div>
        <div class="col-md-4">
          <label class="form-label fw-semibold small">Min CGPA</label>
          <input v-model="form.eligibility_cgpa" type="number" step="0.1" min="0" max="10" class="form-control" placeholder="e.g. 6.5" />
        </div>
        <div class="col-md-4">
          <label class="form-label fw-semibold small">Year of Study</label>
          <select v-model="form.eligibility_year" class="form-select">
            <option value="">Any Year</option>
            <option value="3">3rd Year</option>
            <option value="4">4th Year (Final)</option>
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label fw-semibold small">Application Deadline *</label>
          <input v-model="form.application_deadline" type="datetime-local" class="form-control" :class="{'is-invalid': errors.deadline}" />
          <div class="invalid-feedback">{{ errors.deadline }}</div>
        </div>
        <div class="col-12">
          <label class="form-label fw-semibold small">Eligible Branches</label>
          <input v-model="form.eligibility_branch" type="text" class="form-control" placeholder="e.g. Computer Science, IT (comma-separated; blank = all)" />
        </div>
        <div class="col-12">
          <button class="btn btn-primary px-4" @click="submit" :disabled="loading">
            <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
            <i v-else class="bi bi-send me-2"></i>Save
          </button>
          <router-link to="/company/dashboard" class="btn btn-outline-secondary ms-2">Cancel</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'CreateDrive',
  data() {
    return {
      form: { drive_name: '', job_title: '', job_description: '', eligibility_branch: '', eligibility_cgpa: '', eligibility_year: '', salary: '', location: '', application_deadline: '' },
      loading: false, errors: {}
    }
  },
  methods: {
    validate() {
      this.errors = {}
      if (!this.form.drive_name) this.errors.drive_name = 'Required'
      if (!this.form.job_title) this.errors.job_title = 'Required'
      if (!this.form.application_deadline) { this.errors.deadline = 'Required' }
      else if (new Date(this.form.application_deadline) <= new Date()) { this.errors.deadline = 'Must be in the future' }
      return Object.keys(this.errors).length === 0
    },
    async submit() {
      if (!this.validate()) return
      this.loading = true
      try {
        await axios.post('/api/company/drives', this.form)
        this.$emit('toast', 'Drive created! Awaiting admin approval.')
        this.$router.push('/company/dashboard')
      } catch (e) {
        this.$emit('toast', e.response?.data?.error || 'Failed', 'error')
      } finally { this.loading = false }
    }
  }
}
</script>
