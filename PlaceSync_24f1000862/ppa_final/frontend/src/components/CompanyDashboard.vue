<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <div>
        <h4 class="fw-bold mb-0"><i class="bi bi-building me-2 text-primary"></i>Company Dashboard</h4>
        <p v-if="data" class="text-muted small mb-0">{{ data.company.company_name }}</p>
      </div>
      <router-link to="/company/drives/create" class="btn btn-primary"><i class="bi bi-plus-circle me-1"></i>Create Drive</router-link>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else-if="data">
      <div v-if="data.company.approval_status !== 'approved'" class="alert alert-warning">
        <i class="bi bi-exclamation-triangle me-2"></i>Status: <b>{{ data.company.approval_status }}</b>. You can create drives only after admin approval.
      </div>
      <div v-if="data.company.is_blacklisted" class="alert alert-danger">
        <i class="bi bi-slash-circle me-2"></i>Company is blacklisted. All drives have been cancelled.
      </div>

      <!-- Stat Cards -->
      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="card stat-card p-3"><div class="fs-3 fw-bold text-primary">{{ data.total_drives }}</div><div class="text-muted small">Total Drives</div></div>
        </div>
        <div class="col-md-4">
          <div class="card stat-card green p-3"><div class="fs-3 fw-bold text-success">{{ data.total_applicants }}</div><div class="text-muted small">Total Applicants</div></div>
        </div>
        <div class="col-md-4">
          <div class="card stat-card orange p-3">
            <div class="fs-3 fw-bold text-warning">{{ data.drives.filter(d => d.status === 'approved').length }}</div>
            <div class="text-muted small">Active Drives</div>
          </div>
        </div>
      </div>

      <!-- Upcoming Drives (wireframe) -->
      <div class="card mb-3">
        <div class="card-header bg-white fw-semibold"><i class="bi bi-briefcase me-2 text-primary"></i>Upcoming Drives</div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Sr No.</th><th>Drive Name</th><th>Applicants</th><th>Status</th><th>Actions</th></tr></thead>
            <tbody>
              <tr v-if="!upcoming.length"><td colspan="5" class="text-center text-muted py-3">No upcoming drives</td></tr>
              <tr v-for="(d, i) in upcoming" :key="d.id">
                <td class="text-muted small">{{ 1001 + i }}</td>
                <td class="fw-semibold">{{ d.drive_name }}</td>
                <td><span class="badge bg-primary">{{ d.applicant_count }}</span></td>
                <td><span class="badge" :class="statusBadge(d.status)">{{ d.status }}</span></td>
                <td>
                  <router-link :to="'/company/applications/' + d.id" class="btn btn-sm btn-outline-primary me-1"><i class="bi bi-eye me-1"></i>View Details</router-link>
                  <button v-if="d.status === 'approved'" class="btn btn-sm btn-outline-secondary" @click="closeDrive(d.id)">Mark as Complete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Closed Drives (wireframe) -->
      <div class="card">
        <div class="card-header bg-white fw-semibold"><i class="bi bi-archive me-2 text-secondary"></i>Closed Drives</div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Sr No.</th><th>Drive Name</th><th>Actions</th></tr></thead>
            <tbody>
              <tr v-if="!closed.length"><td colspan="3" class="text-center text-muted py-3">No closed drives</td></tr>
              <tr v-for="(d, i) in closed" :key="d.id">
                <td class="text-muted small">{{ 1011 + i }}</td>
                <td class="fw-semibold">{{ d.drive_name }}</td>
                <td>
                  <router-link :to="'/company/applications/' + d.id" class="btn btn-sm btn-outline-secondary">Update</router-link>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'CompanyDashboard',
  data() { return { data: null, loading: true } },
  computed: {
    upcoming() { return (this.data?.drives || []).filter(d => ['approved', 'pending'].includes(d.status)) },
    closed()   { return (this.data?.drives || []).filter(d => ['closed', 'rejected'].includes(d.status)) }
  },
  methods: {
    statusBadge(s) { return { pending: 'bg-warning text-dark', approved: 'bg-success', rejected: 'bg-danger', closed: 'bg-secondary' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/company/dashboard'); this.data = r.data }
      catch { this.$emit('toast', 'Failed to load dashboard', 'error') } finally { this.loading = false }
    },
    async closeDrive(id) {
      try { await axios.post(`/api/company/drives/${id}/close`); this.$emit('toast', 'Drive closed'); this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    }
  },
  mounted() { this.load() }
}
</script>
