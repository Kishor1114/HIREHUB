<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <div>
        <h4 class="fw-bold mb-0"><i class="bi bi-clock-history me-2 text-primary"></i>Student Application History</h4>
        <p class="text-muted small mb-0">All your placement applications</p>
      </div>
      <button class="btn btn-outline-primary btn-sm" @click="exportCSV" :disabled="exporting">
        <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
        <i v-else class="bi bi-download me-1"></i>Export CSV
      </button>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else>
      <div v-if="!apps.length" class="text-center py-5 text-muted">
        <i class="bi bi-inbox" style="font-size:3rem;opacity:.3;"></i>
        <p class="mt-2">No applications yet.</p>
        <router-link to="/student/drives" class="btn btn-primary">Browse Drives</router-link>
      </div>

      <div v-else>
        <!-- Status summary (wireframe footer) -->
        <div class="d-flex gap-2 mb-3 flex-wrap">
          <div v-for="s in ['applied','shortlisted','selected','rejected','waiting']" :key="s" class="card p-2 px-3 text-center">
            <span class="badge mb-1" :class="statusBadge(s)">{{ apps.filter(a => a.status === s).length }}</span>
            <div class="small text-muted text-capitalize">{{ s }}</div>
          </div>
        </div>

        <!-- History table with wireframe columns -->
        <div class="card">
          <div class="table-responsive">
            <table class="table table-hover mb-0">
              <thead class="table-light">
                <tr>
                  <th>Drive No.</th>
                  <th>Interview</th>
                  <th>Job Title</th>
                  <th>Company</th>
                  <th>Applied On</th>
                  <th>Results</th>
                  <th>Remark</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(a, i) in apps" :key="a.id">
                  <td class="text-muted small">{{ i + 1 }}</td>
                  <td class="small">{{ a.interview_type || 'In-person' }}</td>
                  <td class="fw-semibold">{{ a.job_title }}</td>
                  <td>{{ a.company_name }}</td>
                  <td class="small text-muted">{{ fmtDate(a.application_date) }}</td>
                  <td><span class="badge" :class="statusBadge(a.status)">{{ a.status }}</span></td>
                  <td class="small text-muted">{{ a.remarks || 'None' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'StudentHistory',
  data() { return { apps: [], loading: true, exporting: false } },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    statusBadge(s) { return { applied: 'bg-primary', shortlisted: 'bg-warning text-dark', selected: 'bg-success', rejected: 'bg-danger', waiting: 'bg-secondary' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/student/applications'); this.apps = r.data }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.loading = false }
    },
    async exportCSV() {
      this.exporting = true
      try { await axios.post('/api/student/applications/export'); this.$emit('toast', 'Export queued! Email coming shortly.', 'info') }
      catch (e) { this.$emit('toast', e.response?.data?.error || 'Export failed', 'error') }
      finally { this.exporting = false }
    }
  },
  mounted() { this.load() }
}
</script>
