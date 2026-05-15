<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-briefcase me-2 text-primary"></i>Placement Drives</h4>
      <span class="badge bg-primary fs-6">{{ list.length }} shown</span>
    </div>
    <div class="card p-3 mb-3">
      <div class="d-flex gap-2 flex-wrap">
        <button v-for="s in ['', 'pending', 'approved', 'closed', 'rejected']" :key="s"
          class="btn btn-sm" :class="statusFilter === s ? 'btn-primary' : 'btn-outline-secondary'"
          @click="statusFilter = s; load()">{{ s || 'All' }}</button>
      </div>
    </div>
    <div v-if="loading" class="text-center py-4"><div class="spinner-border text-primary"></div></div>
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr><th>Sr No.</th><th>Drive Name</th><th>Company</th><th>Job Title</th><th>Deadline</th><th>Applicants</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-if="!list.length"><td colspan="8" class="text-center text-muted py-4">No drives found</td></tr>
            <tr v-for="(d, i) in list" :key="d.id">
              <td class="text-muted small">{{ 1001 + i }}</td>
              <td class="fw-semibold">{{ d.drive_name }}</td>
              <td>{{ d.company_name }}</td>
              <td>{{ d.job_title }}</td>
              <td class="small text-muted">{{ fmtDate(d.application_deadline) }}</td>
              <td><span class="badge bg-primary">{{ d.applicant_count }}</span></td>
              <td><span class="badge" :class="statusBadge(d.status)">{{ d.status }}</span></td>
              <td>
                <div class="d-flex gap-1 flex-wrap">
                  <button v-if="d.status === 'pending'" class="btn btn-sm btn-success" @click="approve(d.id)"><i class="bi bi-check-lg"></i> Approve</button>
                  <button v-if="d.status === 'pending'" class="btn btn-sm btn-danger" @click="reject(d.id)"><i class="bi bi-x-lg"></i> Reject</button>
                  <button v-if="d.status === 'approved'" class="btn btn-sm btn-outline-success" @click="markComplete(d.id)"><i class="bi bi-check2-circle me-1"></i>Mark as Complete</button>
                  <span v-if="d.status === 'closed'" class="badge bg-secondary align-self-center">Completed</span>
                  <span v-if="d.status === 'rejected'" class="badge bg-danger align-self-center">Rejected</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'AdminDrives',
  data() { return { list: [], statusFilter: 'pending', loading: true } },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    statusBadge(s) { return { pending: 'bg-warning text-dark', approved: 'bg-success', rejected: 'bg-danger', closed: 'bg-secondary' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/admin/drives', { params: { status: this.statusFilter } }); this.list = r.data }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.loading = false }
    },
    async approve(id) { try { await axios.post(`/api/admin/drives/${id}/approve`); this.$emit('toast', 'Drive approved'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } },
    async reject(id) { try { await axios.post(`/api/admin/drives/${id}/reject`); this.$emit('toast', 'Drive rejected'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } },
    async markComplete(id) { try { await axios.post(`/api/admin/drives/${id}/close`); this.$emit('toast', 'Marked complete'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } }
  },
  mounted() { this.load() }
}
</script>
