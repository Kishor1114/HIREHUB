<template>
  <div>
    <div class="d-flex align-items-center mb-4 gap-3">
      <router-link to="/company/dashboard" class="btn btn-outline-secondary btn-sm"><i class="bi bi-arrow-left"></i> Back</router-link>
      <div>
        <h4 class="fw-bold mb-0">Update Applications for the Drive</h4>
        <p v-if="data" class="text-muted small mb-0">Job Title: {{ data.drive.job_title }}</p>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else-if="data">
      <!-- Status summary cards -->
      <div class="row g-3 mb-4">
        <div class="col-md-3 col-6" v-for="s in ['applied', 'shortlisted', 'selected', 'rejected']" :key="s">
          <div class="card p-3 text-center">
            <div class="fs-4 fw-bold" :class="{ 'text-primary': s === 'applied', 'text-warning': s === 'shortlisted', 'text-success': s === 'selected', 'text-danger': s === 'rejected' }">
              {{ data.applications.filter(a => a.status === s).length }}
            </div>
            <div class="text-muted small text-capitalize">{{ s }}</div>
          </div>
        </div>
      </div>

      <!-- Received Applications table (wireframe) -->
      <div class="card">
        <div class="card-header bg-white fw-semibold">Received Applications</div>
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr><th>Student</th><th>Department</th><th>Applied On</th><th>Status</th><th>Update Status</th><th>Remarks</th><th>Actions</th></tr>
            </thead>
            <tbody>
              <tr v-if="!data.applications.length"><td colspan="7" class="text-center text-muted py-4">No applications yet</td></tr>
              <tr v-for="app in data.applications" :key="app.id">
                <td class="fw-semibold">{{ app.student_name }}</td>
                <td class="small">{{ app.student_department }}</td>
                <td class="small text-muted">{{ fmtDate(app.application_date) }}</td>
                <td><span class="badge" :class="statusBadge(app.status)">{{ app.status }}</span></td>
                <td>
                  <!-- Wireframe dropdown: Shortlist / Waiting / Reject -->
                  <select class="form-select form-select-sm" style="min-width:120px;"
                    v-model="app.status" :disabled="updating === app.id"
                    @change="updateStatus(app.id, $event.target.value, app.remarks)">
                    <option value="applied">Applied</option>
                    <option value="shortlisted">Shortlist</option>
                    <option value="waiting">Waiting</option>
                    <option value="selected">Selected</option>
                    <option value="rejected">Reject</option>
                  </select>
                </td>
                <td>
                  <input type="text" class="form-control form-control-sm" v-model="app.remarks"
                    placeholder="Remarks..." style="min-width:120px;"
                    @blur="updateStatus(app.id, app.status, app.remarks)" />
                </td>
                <td>
                  <div class="d-flex gap-1">
                    <!-- Wireframe: review application button -->
                    <button class="btn btn-sm btn-outline-primary" @click="openReview(app)">
                      <i class="bi bi-person-lines-fill me-1"></i>Review Application
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Student Application Modal (wireframe) -->
    <div v-if="showModal && selected" class="modal d-block" style="background:rgba(0,0,0,0.5);">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title fw-bold"><i class="bi bi-person-circle me-2 text-primary"></i>Student Application</h5>
            <button class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="d-flex align-items-center gap-3 mb-3">
              <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center"
                style="width:52px;height:52px;font-size:1.4rem;">
                {{ (selected.student_name || '?')[0].toUpperCase() }}
              </div>
              <div>
                <div class="fw-bold fs-5">{{ selected.student_name }}</div>
                <div class="text-muted small">{{ selected.student_department }}</div>
              </div>
            </div>
            <table class="table table-sm table-borderless">
              <tr><td class="fw-semibold text-muted" style="width:40%">Drive</td><td>{{ selected.drive_name }}</td></tr>
              <tr><td class="fw-semibold text-muted">Job Title</td><td>{{ selected.job_title }}</td></tr>
              <tr><td class="fw-semibold text-muted">CGPA</td><td>{{ selected.student_cgpa }}</td></tr>
              <tr><td class="fw-semibold text-muted">Year</td><td>{{ selected.student_year }}</td></tr>
              <tr><td class="fw-semibold text-muted">Status</td>
                <td><span class="badge" :class="statusBadge(selected.status)">{{ selected.status }}</span></td></tr>
              <tr v-if="selected.remarks"><td class="fw-semibold text-muted">Remarks</td><td>{{ selected.remarks }}</td></tr>
            </table>
          </div>
          <div class="modal-footer">
            <!-- Wireframe: view resume button -->
            <button class="btn btn-outline-secondary btn-sm" @click="viewResume(selected.student_id)">
              <i class="bi bi-file-earmark-text me-1"></i>View Resume
            </button>
            <button class="btn btn-secondary btn-sm" @click="showModal = false">Back</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'CompanyApplications',
  data() { return { data: null, loading: true, updating: null, showModal: false, selected: null } },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    statusBadge(s) { return { applied: 'bg-primary', shortlisted: 'bg-warning text-dark', selected: 'bg-success', rejected: 'bg-danger', waiting: 'bg-secondary' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      const id = this.$route.params.driveId
      try { const r = await axios.get(`/api/company/drives/${id}/applications`); this.data = r.data }
      catch { this.$emit('toast', 'Failed to load applications', 'error') } finally { this.loading = false }
    },
    async updateStatus(aid, status, remarks) {
      this.updating = aid
      try { await axios.put(`/api/company/applications/${aid}/status`, { status, remarks }); this.$emit('toast', 'Updated') }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.updating = null }
    },
    openReview(app) { this.selected = app; this.showModal = true },
    viewResume(sid) { window.open(`http://localhost:5000/api/company/students/${sid}/resume`, '_blank') }
  },
  mounted() { this.load() }
}
</script>
