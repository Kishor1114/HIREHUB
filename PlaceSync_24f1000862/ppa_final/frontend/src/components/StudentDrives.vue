<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-search me-2 text-primary"></i>Browse Placement Drives</h4>
      <span class="badge bg-primary fs-6">{{ list.length }} available</span>
    </div>
    <div class="card p-3 mb-3">
      <div class="input-group">
        <span class="input-group-text"><i class="bi bi-search"></i></span>
        <input v-model="search" type="text" class="form-control" placeholder="Search job title, drive name, company..." @keyup.enter="load" />
        <button class="btn btn-primary" @click="load">Search</button>
      </div>
    </div>
    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>
    <div v-else class="row g-3">
      <div v-if="!list.length" class="col-12 text-center py-5 text-muted">
        <i class="bi bi-briefcase" style="font-size:3rem;opacity:.3;"></i>
        <p class="mt-2">No drives found.</p>
      </div>
      <div v-for="d in list" :key="d.id" class="col-md-6 col-lg-4">
        <div class="card h-100 p-3" style="transition:all .2s;" @mouseenter="$event.target.style.transform='translateY(-2px)'" @mouseleave="$event.target.style.transform=''">
          <div class="d-flex justify-content-between mb-2">
            <div>
              <div class="fw-bold">{{ d.job_title }}</div>
              <div class="text-muted small">{{ d.company_name }}</div>
            </div>
            <span v-if="d.already_applied" class="badge bg-primary align-self-start">Applied</span>
          </div>
          <div class="small text-muted mb-1"><i class="bi bi-briefcase me-1"></i>{{ d.drive_name }}</div>
          <div class="small text-muted mb-1"><i class="bi bi-geo-alt me-1"></i>{{ d.location || 'Not specified' }}</div>
          <div v-if="d.salary" class="small mb-1"><i class="bi bi-currency-rupee me-1 text-success"></i>{{ d.salary }}</div>
          <div class="small text-muted mb-2"><i class="bi bi-calendar me-1"></i>Deadline: {{ fmtDate(d.application_deadline) }}</div>
          <div class="mb-3">
            <span v-if="d.eligibility_cgpa" class="badge bg-light text-dark me-1 small">Min CGPA: {{ d.eligibility_cgpa }}</span>
            <span v-if="d.eligibility_year" class="badge bg-light text-dark me-1 small">Year {{ d.eligibility_year }}</span>
            <span v-if="d.eligibility_branch" class="badge bg-light text-dark small">{{ d.eligibility_branch }}</span>
          </div>
          <div class="mt-auto d-flex gap-2">
            <button class="btn btn-outline-secondary btn-sm" @click="openDetail(d)">View Details</button>
            <button v-if="!d.already_applied" class="btn btn-primary btn-sm flex-fill" @click="applyDrive(d.id)" :disabled="applying === d.id">
              <span v-if="applying === d.id" class="spinner-border spinner-border-sm me-1"></span>Apply Now
            </button>
            <span v-else class="btn btn-success btn-sm flex-fill disabled"><i class="bi bi-check me-1"></i>Applied</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Drive Detail Modal -->
    <div v-if="showModal && sel" class="modal d-block" style="background:rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <div>
              <h5 class="modal-title fw-bold">{{ sel.job_title }}</h5>
              <p class="text-muted small mb-0">{{ sel.company_name }} · {{ sel.drive_name }}</p>
            </div>
            <button class="btn-close" @click="showModal = false"></button>
          </div>
          <div class="modal-body">
            <div class="row g-3">
              <div class="col-md-7">
                <h6 class="fw-semibold">Job Description</h6>
                <p class="small text-muted">{{ sel.job_description || 'Not provided' }}</p>
              </div>
              <div class="col-md-5">
                <h6 class="fw-semibold">Details</h6>
                <ul class="list-unstyled small">
                  <li><i class="bi bi-currency-rupee text-success me-2"></i>{{ sel.salary || 'Not disclosed' }}</li>
                  <li><i class="bi bi-geo-alt text-secondary me-2"></i>{{ sel.location || 'Not specified' }}</li>
                  <li><i class="bi bi-calendar text-primary me-2"></i>Deadline: {{ fmtDate(sel.application_deadline) }}</li>
                </ul>
                <h6 class="fw-semibold mt-2">Eligibility</h6>
                <ul class="list-unstyled small">
                  <li><i class="bi bi-mortarboard text-warning me-2"></i>Min CGPA: {{ sel.eligibility_cgpa || 'None' }}</li>
                  <li><i class="bi bi-calendar-check text-info me-2"></i>Year: {{ sel.eligibility_year ? 'Year ' + sel.eligibility_year : 'Any' }}</li>
                  <li><i class="bi bi-building text-secondary me-2"></i>{{ sel.eligibility_branch || 'All branches' }}</li>
                </ul>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="showModal = false">Go Back</button>
            <button v-if="!sel.already_applied" class="btn btn-primary" @click="applyDrive(sel.id); showModal = false">Apply</button>
            <span v-else class="btn btn-success disabled">Applied</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'StudentDrives',
  data() { return { list: [], search: '', loading: true, applying: null, showModal: false, sel: null } },
  methods: {
    fmtDate(d) { return d ? new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—' },
    openDetail(d) { this.sel = d; this.showModal = true },
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/student/drives', { params: { search: this.search } }); this.list = r.data }
      catch { this.$emit('toast', 'Failed', 'error') } finally { this.loading = false }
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
