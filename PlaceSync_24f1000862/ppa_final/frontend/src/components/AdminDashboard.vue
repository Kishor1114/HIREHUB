<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h4 class="fw-bold mb-0"><i class="bi bi-speedometer2 me-2 text-primary"></i>Admin Dashboard</h4>
        <p class="text-muted small mb-0">Welcome Admin — Institute Placement Cell</p>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else-if="stats">
      <!-- Stat Cards -->
      <div class="row g-3 mb-4">
        <div class="col-md-3 col-6">
          <div class="card stat-card p-3 d-flex flex-row align-items-center gap-3">
            <i class="bi bi-people-fill text-primary" style="font-size:2rem;"></i>
            <div><div class="fs-4 fw-bold">{{ stats.total_students }}</div><div class="text-muted small">Students</div></div>
          </div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card stat-card green p-3 d-flex flex-row align-items-center gap-3">
            <i class="bi bi-building text-success" style="font-size:2rem;"></i>
            <div><div class="fs-4 fw-bold">{{ stats.total_companies }}</div><div class="text-muted small">Companies</div></div>
          </div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card stat-card orange p-3 d-flex flex-row align-items-center gap-3">
            <i class="bi bi-briefcase-fill text-warning" style="font-size:2rem;"></i>
            <div><div class="fs-4 fw-bold">{{ stats.total_drives }}</div><div class="text-muted small">Drives</div></div>
          </div>
        </div>
        <div class="col-md-3 col-6">
          <div class="card stat-card red p-3 d-flex flex-row align-items-center gap-3">
            <i class="bi bi-check-circle-fill text-danger" style="font-size:2rem;"></i>
            <div><div class="fs-4 fw-bold">{{ stats.selected_students }}</div><div class="text-muted small">Selected</div></div>
          </div>
        </div>
      </div>

      <!-- Search bar (wireframe) -->
      <div class="card p-3 mb-3 d-flex flex-row gap-2">
        <input v-model="search" type="text" class="form-control" placeholder="Search student or organization..." />
        <button class="btn btn-primary" @click="doSearch"><i class="bi bi-search me-1"></i>Search</button>
      </div>

      <!-- Pending Approvals -->
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <div class="card p-3 h-100">
            <h6 class="fw-semibold mb-3"><i class="bi bi-clock text-warning me-2"></i>Pending Approvals</h6>
            <div class="d-flex gap-3">
              <div class="flex-fill p-3 rounded text-center" style="background:#fff3cd;">
                <div class="fs-3 fw-bold text-warning">{{ stats.pending_companies }}</div>
                <div class="small text-muted">Companies</div>
                <router-link to="/admin/companies" class="btn btn-sm btn-outline-warning mt-2">Review</router-link>
              </div>
              <div class="flex-fill p-3 rounded text-center" style="background:#cfe2ff;">
                <div class="fs-3 fw-bold text-primary">{{ stats.pending_drives }}</div>
                <div class="small text-muted">Drives</div>
                <router-link to="/admin/drives" class="btn btn-sm btn-outline-primary mt-2">Review</router-link>
              </div>
            </div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="card p-3 h-100">
            <h6 class="fw-semibold mb-3"><i class="bi bi-bar-chart text-primary me-2"></i>Placement Stats</h6>
            <div class="d-flex justify-content-between mb-1">
              <span class="small text-muted">Total Applications</span>
              <span class="badge bg-primary">{{ stats.total_applications }}</span>
            </div>
            <div class="d-flex justify-content-between mb-2">
              <span class="small text-muted">Students Selected</span>
              <span class="badge bg-success">{{ stats.selected_students }}</span>
            </div>
            <div class="progress" style="height:8px;">
              <div class="progress-bar bg-success"
                :style="'width:' + placementRate + '%'"></div>
            </div>
            <div class="small text-muted mt-1">{{ placementRate }}% placement rate</div>
          </div>
        </div>
      </div>

      <!-- Registered Companies (wireframe) -->
      <div class="card mb-3">
        <div class="card-header bg-white d-flex justify-content-between align-items-center">
          <span class="fw-semibold"><i class="bi bi-building me-2 text-primary"></i>Registered Companies</span>
          <router-link to="/admin/companies" class="btn btn-sm btn-link">View All</router-link>
        </div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <tbody>
              <tr v-if="!companies.length"><td class="text-center text-muted py-3">No companies</td></tr>
              <tr v-for="c in companies.slice(0,4)" :key="c.id">
                <td class="fw-semibold">{{ c.company_name }}</td>
                <td><span class="badge" :class="statusBadge(c.approval_status)">{{ c.approval_status }}</span></td>
                <td>
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-success me-1" @click="approveCompany(c.id)">Approve</button>
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-danger" @click="rejectCompany(c.id)">Reject</button>
                  <span v-if="c.is_blacklisted" class="badge bg-danger ms-1">Blacklisted</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Ongoing Drives (wireframe) -->
      <div class="card mb-3">
        <div class="card-header bg-white d-flex justify-content-between align-items-center">
          <span class="fw-semibold"><i class="bi bi-briefcase me-2 text-primary"></i>Ongoing Drives</span>
          <router-link to="/admin/drives" class="btn btn-sm btn-link">View All</router-link>
        </div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Sr No.</th><th>Drive Name</th><th>Company</th><th>Applicants</th><th>Actions</th></tr></thead>
            <tbody>
              <tr v-if="!ongoingDrives.length"><td colspan="5" class="text-center text-muted py-3">No ongoing drives</td></tr>
              <tr v-for="(d, i) in ongoingDrives" :key="d.id">
                <td class="text-muted small">{{ 1001 + i }}</td>
                <td class="fw-semibold">{{ d.drive_name }}</td>
                <td>{{ d.company_name }}</td>
                <td><span class="badge bg-primary">{{ d.applicant_count }}</span></td>
                <td>
                  <router-link to="/admin/drives" class="btn btn-sm btn-outline-secondary me-1"><i class="bi bi-eye me-1"></i>View Details</router-link>
                  <button class="btn btn-sm btn-outline-success" @click="markComplete(d.id)"><i class="bi bi-check2-circle me-1"></i>Mark as Complete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Student Applications (wireframe) -->
      <div class="card">
        <div class="card-header bg-white d-flex justify-content-between align-items-center">
          <span class="fw-semibold"><i class="bi bi-people me-2 text-primary"></i>Student Applications</span>
          <router-link to="/admin/students" class="btn btn-sm btn-link">View All</router-link>
        </div>
        <div class="table-responsive">
          <table class="table table-hover mb-0">
            <thead class="table-light"><tr><th>Sr No.</th><th>Name</th><th>Drive</th><th>Company</th><th>Date</th><th>Action</th></tr></thead>
            <tbody>
              <tr v-if="!recentApps.length"><td colspan="6" class="text-center text-muted py-3">No applications</td></tr>
              <tr v-for="(a, i) in recentApps" :key="a.id">
                <td class="text-muted small">{{ i + 1 }}</td>
                <td class="fw-semibold">{{ a.student_name }}</td>
                <td>{{ a.drive_name }}</td>
                <td>{{ a.company_name }}</td>
                <td class="small text-muted">{{ fmtDate(a.application_date) }}</td>
                <td><button class="btn btn-sm btn-outline-primary">View</button></td>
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
  name: 'AdminDashboard',
  data() {
    return { stats: null, companies: [], ongoingDrives: [], recentApps: [], search: '', loading: true }
  },
  computed: {
    placementRate() {
      if (!this.stats?.total_applications) return 0
      return Math.round(this.stats.selected_students / this.stats.total_applications * 100)
    }
  },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    statusBadge(s) { return { pending: 'bg-warning text-dark', approved: 'bg-success', rejected: 'bg-danger', closed: 'bg-secondary' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      try {
        const [s, c, d, a] = await Promise.all([
          axios.get('/api/admin/dashboard'),
          axios.get('/api/admin/companies', { params: { status: 'pending' } }),
          axios.get('/api/admin/drives', { params: { status: 'approved' } }),
          axios.get('/api/admin/applications', { params: { per_page: 5 } })
        ])
        this.stats = s.data
        this.companies = c.data
        this.ongoingDrives = d.data.slice(0, 5)
        this.recentApps = a.data.applications || []
      } catch { this.$emit('toast', 'Failed to load dashboard', 'error') }
      finally { this.loading = false }
    },
    async approveCompany(id) {
      try { await axios.post(`/api/admin/companies/${id}/approve`); this.$emit('toast', 'Company approved'); this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    },
    async rejectCompany(id) {
      try { await axios.post(`/api/admin/companies/${id}/reject`); this.$emit('toast', 'Company rejected'); this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    },
    async markComplete(id) {
      try { await axios.post(`/api/admin/drives/${id}/close`); this.$emit('toast', 'Drive marked complete'); this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    },
    doSearch() {
      if (this.search.trim()) this.$router.push({ path: '/admin/students', query: { search: this.search } })
    }
  },
  mounted() { this.load() }
}
</script>
