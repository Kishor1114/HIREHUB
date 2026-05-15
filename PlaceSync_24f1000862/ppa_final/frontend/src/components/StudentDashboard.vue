<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <div>
        <h4 class="fw-bold mb-0"><i class="bi bi-speedometer2 me-2 text-primary"></i>Student Dashboard</h4>
        <p v-if="data" class="text-muted small mb-0">Welcome, {{ data.student.full_name }}</p>
      </div>
      <router-link to="/student/drives" class="btn btn-outline-primary btn-sm"><i class="bi bi-search me-1"></i>Browse All Drives</router-link>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else-if="data">
      <div v-if="data.student.is_blacklisted" class="alert alert-danger">
        <i class="bi bi-slash-circle me-2"></i>Your account has been blacklisted. Contact placement cell.
      </div>

      <!-- Stat Cards -->
      <div class="row g-3 mb-4">
        <div class="col-md-3 col-6">
          <div class="card stat-card p-3"><div class="fs-3 fw-bold text-primary">{{ data.applications.length }}</div><div class="text-muted small">Total Applied</div></div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card stat-card green p-3"><div class="fs-3 fw-bold text-success">{{ data.applications.filter(a => a.status === 'selected').length }}</div><div class="text-muted small">Selected</div></div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card stat-card orange p-3"><div class="fs-3 fw-bold text-warning">{{ data.applications.filter(a => a.status === 'shortlisted').length }}</div><div class="text-muted small">Shortlisted</div></div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card p-3"><div class="fs-3 fw-bold">{{ data.available_drives.length }}</div><div class="text-muted small">Open Drives</div></div>
        </div>
      </div>

      <!-- Organizations / Available Drives (wireframe) -->
      <div class="card mb-4">
        <div class="card-header bg-white d-flex justify-content-between align-items-center">
          <span class="fw-semibold"><i class="bi bi-briefcase me-2 text-primary"></i>Organizations</span>
          <span class="badge bg-primary">{{ data.available_drives.length }} open</span>
        </div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Company</th><th>Drive</th><th>Role</th><th>Deadline</th><th>Actions</th></tr></thead>
            <tbody>
              <tr v-if="!data.available_drives.length"><td colspan="5" class="text-center text-muted py-3">No open drives for your profile</td></tr>
              <tr v-for="d in data.available_drives" :key="d.id">
                <td class="fw-semibold">{{ d.company_name }}</td>
                <td>{{ d.drive_name }}</td>
                <td>{{ d.job_title }}</td>
                <td class="small text-muted">{{ fmtDate(d.application_deadline) }}</td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1" @click="openDetail(d)">View Details</button>
                  <button class="btn btn-sm btn-primary" @click="applyDrive(d.id)" :disabled="applying === d.id">
                    <span v-if="applying === d.id" class="spinner-border spinner-border-sm me-1"></span>Apply
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Applied Drives (wireframe) -->
      <div class="card">
        <div class="card-header bg-white d-flex justify-content-between align-items-center">
          <span class="fw-semibold"><i class="bi bi-clock-history me-2 text-primary"></i>Applied Drives</span>
          <router-link to="/student/history" class="btn btn-sm btn-link">View All</router-link>
        </div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Sr No.</th><th>Drive Name</th><th>Company</th><th>Date</th><th>Action</th></tr></thead>
            <tbody>
              <tr v-if="!data.applications.length"><td colspan="5" class="text-center text-muted py-3">No applications yet</td></tr>
              <tr v-for="(a, i) in data.applications.slice(0, 5)" :key="a.id">
                <td class="text-muted small">{{ i + 1 }}</td>
                <td>{{ a.drive_name }}</td>
                <td>{{ a.company_name }}</td>
                <td class="small text-muted">{{ fmtDate(a.application_date) }}</td>
                <td><router-link to="/student/history" class="btn btn-sm btn-outline-secondary">View Details</router-link></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Drive Detail Modal (wireframe: Drive card with Apply + Go Back) -->
    <div v-if="showModal && selDrive" class="modal d-block" style="background:rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <div>
              <h5 class="modal-title fw-bold">{{ selDrive.job_title }}</h5>
              <p class="text-muted small mb-0">{{ selDrive.company_name }} · {{ selDrive.drive_name }}</p>
            </div>
            <button class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-md-7">
                <h6 class="fw-semibold">Job Description</h6>
                <p class="small text-muted">{{ selDrive.job_description || 'Not provided' }}</p>
              </div>
              <div class="col-md-5">
                <h6 class="fw-semibold">Details</h6>
                <ul class="list-unstyled small">
                  <li><i class="bi bi-currency-rupee text-success me-2"></i>{{ selDrive.salary || 'Not disclosed' }}</li>
                  <li><i class="bi bi-geo-alt text-secondary me-2"></i>{{ selDrive.location || 'Not specified' }}</li>
                  <li><i class="bi bi-calendar text-primary me-2"></i>Deadline: {{ fmtDate(selDrive.application_deadline) }}</li>
                </ul>
                <h6 class="fw-semibold mt-2">Eligibility</h6>
                <ul class="list-unstyled small">
                  <li><i class="bi bi-mortarboard text-warning me-2"></i>Min CGPA: {{ selDrive.eligibility_cgpa || 'None' }}</li>
                  <li><i class="bi bi-calendar-check text-info me-2"></i>Year: {{ selDrive.eligibility_year ? 'Year ' + selDrive.eligibility_year : 'Any' }}</li>
                  <li><i class="bi bi-building text-secondary me-2"></i>{{ selDrive.eligibility_branch || 'All branches' }}</li>
                </ul>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal = false">Go Back</button>
            <button class="btn btn-primary" @click="applyDrive(selDrive.id); showModal = false">Apply</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'StudentDashboard',
  data() { return { data: null, loading: true, applying: null, showModal: false, selDrive: null } },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    openDetail(d) { this.selDrive = d; this.showModal = true },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/student/dashboard'); this.data = r.data }
      catch { this.$emit('toast', 'Failed to load dashboard', 'error') } finally { this.loading = false }
    },
    async applyDrive(id) {
      this.applying = id
      try { await axios.post(`/api/student/apply/${id}`); this.$emit('toast', 'Applied successfully!'); this.load() }
      catch (e) { this.$emit('toast', e.response?.data?.error || 'Failed', 'error') }
      finally { this.applying = null }
    }
  },
  mounted() { this.load() }
}
</script>
