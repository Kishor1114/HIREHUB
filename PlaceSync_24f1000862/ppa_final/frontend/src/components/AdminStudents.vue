<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-people me-2 text-primary"></i>Registered Students</h4>
      <span class="badge bg-primary fs-6">{{ list.length }}</span>
    </div>
    <div class="card p-3 mb-3">
      <div class="input-group">
        <span class="input-group-text"><i class="bi bi-search"></i></span>
        <input v-model="search" type="text" class="form-control" placeholder="Search name, department, email..." @input="load" />
      </div>
    </div>
    <div v-if="loading" class="text-center py-4"><div class="spinner-border text-primary"></div></div>
    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0">
          <thead class="table-light">
            <tr><th>Name</th><th>Department</th><th>CGPA</th><th>Year</th><th>Email</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            <tr v-if="!list.length"><td colspan="7" class="text-center text-muted py-4">No students found</td></tr>
            <tr v-for="s in list" :key="s.id">
              <td class="fw-semibold">{{ s.full_name }}</td>
              <td>{{ s.department }}</td>
              <td>
                <span class="badge" :class="s.cgpa >= 7 ? 'bg-success' : s.cgpa >= 5 ? 'bg-warning text-dark' : 'bg-danger'">{{ s.cgpa }}</span>
              </td>
              <td>Year {{ s.year_of_study }}</td>
              <td>{{ s.email }}</td>
              <td>
                <span v-if="s.is_blacklisted" class="badge bg-danger"><i class="bi bi-slash-circle me-1"></i>Blacklisted</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button v-if="!s.is_blacklisted" class="btn btn-sm btn-outline-danger" @click="openBlacklist(s)">Blacklist</button>
                <button v-else class="btn btn-sm btn-outline-success" @click="unblacklist(s.id)">Unblacklist</button>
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
            <h5 class="modal-title text-danger">Blacklist Student</h5>
            <button class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <p>Blacklisting <b>{{ selected?.full_name }}</b> will deactivate their account.</p>
            <textarea v-model="reason" class="form-control" rows="3" placeholder="Reason (optional)"></textarea>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal = false">Cancel</button>
            <button class="btn btn-danger" @click="blacklist">Confirm</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'AdminStudents',
  data() {
    return { list: [], search: '', loading: true, showModal: false, selected: null, reason: '' }
  },
  methods: {
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/admin/students', { params: { search: this.search } }); this.list = r.data }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.loading = false }
    },
    openBlacklist(s) { this.selected = s; this.reason = ''; this.showModal = true },
    async blacklist() {
      try { await axios.post(`/api/admin/students/${this.selected.id}/blacklist`, { reason: this.reason }); this.$emit('toast', 'Student blacklisted'); this.showModal = false; this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    },
    async unblacklist(id) {
      try { await axios.post(`/api/admin/students/${id}/unblacklist`); this.$emit('toast', 'Unblacklisted'); this.load() }
      catch { this.$emit('toast', 'Failed', 'error') }
    }
  },
  mounted() {
    if (this.$route.query.search) this.search = this.$route.query.search
    this.load()
  }
}
</script>
