<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-building me-2 text-primary"></i>Registered Companies</h4>
      <span class="badge bg-primary fs-6">{{ list.length }}</span>
    </div>
    <div class="card p-3 mb-3">
      <div class="row g-2">
        <div class="col-md-8">
          <div class="input-group">
            <span class="input-group-text"><i class="bi bi-search"></i></span>
            <input v-model="search" type="text" class="form-control" placeholder="Search name or email..." @input="load" />
          </div>
        </div>
        <div class="col-md-4">
          <select v-model="statusFilter" class="form-select" @change="load">
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>
    </div>
    <div v-if="loading" class="text-center py-4"><div class="spinner-border text-primary"></div></div>
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr><th>Company</th><th>HR Contact</th><th>Email</th><th>Status</th><th>Blacklisted</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-if="!list.length"><td colspan="6" class="text-center text-muted py-4">No companies found</td></tr>
            <tr v-for="c in list" :key="c.id">
              <td>
                <div class="fw-semibold">{{ c.company_name }}</div>
                <div class="text-muted small">{{ c.website }}</div>
              </td>
              <td>{{ c.hr_contact }}</td>
              <td>{{ c.email }}</td>
              <td><span class="badge" :class="statusBadge(c.approval_status)">{{ c.approval_status }}</span></td>
              <td>
                <span v-if="c.is_blacklisted" class="badge bg-danger"><i class="bi bi-slash-circle me-1"></i>Blacklisted</span>
                <span v-else class="text-muted small">—</span>
              </td>
              <td>
                <div class="d-flex gap-1 flex-wrap">
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-success" @click="approve(c.id)"><i class="bi bi-check-lg"></i> Approve</button>
                  <button v-if="c.approval_status === 'pending'" class="btn btn-sm btn-danger" @click="reject(c.id)"><i class="bi bi-x-lg"></i> Reject</button>
                  <button v-if="!c.is_blacklisted" class="btn btn-sm btn-outline-danger" @click="openBlacklist(c)">Blacklist</button>
                  <button v-else class="btn btn-sm btn-outline-success" @click="unblacklist(c.id)">Unblacklist</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Blacklist Modal -->
    <div v-if="showModal" class="modal d-block" style="background:rgba(0,0,0,0.5);">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title text-danger">Blacklist Company</h5>
            <button class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <p>Blacklisting <b>{{ selected?.company_name }}</b> will cancel all active drives.</p>
            <textarea v-model="reason" class="form-control" rows="3" placeholder="Reason (optional)"></textarea>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal = false">Cancel</button>
            <button class="btn btn-danger" @click="blacklist">Confirm Blacklist</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'AdminCompanies',
  data() {
    return { list: [], search: '', statusFilter: '', loading: true, showModal: false, selected: null, reason: '' }
  },
  methods: {
    statusBadge(s) { return { pending: 'bg-warning text-dark', approved: 'bg-success', rejected: 'bg-danger' }[s] || 'bg-secondary' },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/admin/companies', { params: { search: this.search, status: this.statusFilter } }); this.list = r.data }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.loading = false }
    },
    async approve(id) { try { await axios.post(`/api/admin/companies/${id}/approve`); this.$emit('toast', 'Company approved'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } },
    async reject(id) { try { await axios.post(`/api/admin/companies/${id}/reject`); this.$emit('toast', 'Company rejected'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } },
    openBlacklist(c) { this.selected = c; this.reason = ''; this.showModal = true },
    async blacklist() {
      try { await axios.post(`/api/admin/companies/${this.selected.id}/blacklist`, { reason: this.reason }); this.$emit('toast', 'Blacklisted'); this.showModal = false; this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    },
    async unblacklist(id) { try { await axios.post(`/api/admin/companies/${id}/unblacklist`); this.$emit('toast', 'Unblacklisted'); this.load() } catch { this.$emit('toast', 'Failed', 'error') } }
  },
  mounted() {
    if (this.$route.query.search) this.search = this.$route.query.search
    this.load()
  }
}
</script>
