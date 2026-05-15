<template>
  <div>
    <div class="d-flex justify-content-between mb-4">
      <h4 class="fw-bold mb-0"><i class="bi bi-person me-2 text-primary"></i>My Profile</h4>
      <div>
        <button v-if="!editMode" class="btn btn-outline-primary btn-sm me-2" @click="editMode = true"><i class="bi bi-pencil me-1"></i>Edit Profile</button>
        <router-link to="/student/history" class="btn btn-outline-secondary btn-sm"><i class="bi bi-clock-history me-1"></i>History</router-link>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else-if="profile" class="row g-4">
      <!-- Left: Avatar + Resume -->
      <div class="col-md-4">
        <div class="card p-4 text-center">
          <div class="rounded-circle bg-primary text-white d-flex align-items-center justify-content-center mx-auto mb-3"
            style="width:80px;height:80px;font-size:2rem;">
            {{ (profile.full_name || '?')[0].toUpperCase() }}
          </div>
          <h5 class="fw-bold">{{ profile.full_name }}</h5>
          <p class="text-muted small mb-1">{{ profile.email }}</p>
          <p class="text-muted small mb-3">{{ profile.department }}</p>
          <div class="d-flex justify-content-center gap-4">
            <div class="text-center">
              <div class="fw-bold text-primary fs-5">{{ profile.cgpa }}</div>
              <div class="text-muted" style="font-size:.7rem;">CGPA</div>
            </div>
            <div class="text-center">
              <div class="fw-bold text-primary fs-5">{{ profile.year_of_study }}</div>
              <div class="text-muted" style="font-size:.7rem;">Year</div>
            </div>
          </div>
          <span v-if="profile.is_blacklisted" class="badge bg-danger mt-2">Blacklisted</span>
        </div>

        <!-- Resume card -->
        <div class="card p-3 mt-3">
          <h6 class="fw-semibold mb-3"><i class="bi bi-file-earmark-text me-2 text-primary"></i>Resume</h6>
          <div v-if="profile.resume_filename" class="alert alert-success py-2 small mb-2">
            <i class="bi bi-check-circle me-1"></i>
            <a :href="'http://localhost:5000/api/student/resume/' + profile.resume_filename" target="_blank">{{ profile.resume_filename }}</a>
          </div>
          <div v-else class="alert alert-warning py-2 small mb-2">
            <i class="bi bi-exclamation-triangle me-1"></i>No resume uploaded
          </div>
          <input type="file" class="form-control form-control-sm mb-2" accept=".pdf,.doc,.docx" @change="onFileChange" />
          <button class="btn btn-primary btn-sm w-100" @click="uploadResume" :disabled="uploading || !resumeFile">
            <span v-if="uploading" class="spinner-border spinner-border-sm me-1"></span>
            <i v-else class="bi bi-upload me-1"></i>Upload Resume
          </button>
        </div>
      </div>

      <!-- Right: Profile form -->
      <div class="col-md-8">
        <div class="card p-4">
          <h6 class="fw-semibold mb-3">Profile Details</h6>
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label small fw-semibold">Full Name</label>
              <input v-model="form.full_name" type="text" class="form-control" :disabled="!editMode" />
            </div>
            <div class="col-md-6">
              <label class="form-label small fw-semibold">Phone</label>
              <input v-model="form.phone" type="tel" class="form-control" :disabled="!editMode" />
            </div>
            <div class="col-md-6">
              <label class="form-label small fw-semibold">Department</label>
              <select v-model="form.department" class="form-select" :disabled="!editMode">
                <option>Computer Science</option>
                <option>Computer Science and Engineering</option>
                <option>Information Technology</option>
                <option>Electronics and Communication</option>
                <option>Mechanical Engineering</option>
                <option>Civil Engineering</option>
                <option>Electrical Engineering</option>
              </select>
            </div>
            <div class="col-md-3">
              <label class="form-label small fw-semibold">CGPA</label>
              <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" :disabled="!editMode" />
            </div>
            <div class="col-md-3">
              <label class="form-label small fw-semibold">Year</label>
              <select v-model="form.year_of_study" class="form-select" :disabled="!editMode">
                <option value="1">1st</option><option value="2">2nd</option>
                <option value="3">3rd</option><option value="4">4th</option>
              </select>
            </div>
          </div>
          <div v-if="editMode" class="d-flex gap-2 mt-3">
            <button class="btn btn-primary" @click="save" :disabled="saving">
              <span v-if="saving" class="spinner-border spinner-border-sm me-1"></span>Save
            </button>
            <button class="btn btn-outline-secondary" @click="cancelEdit">Cancel</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'StudentProfile',
  data() { return { profile: null, form: {}, loading: true, saving: false, uploading: false, editMode: false, resumeFile: null } },
  methods: {
    async load() {
      this.loading = true
      try { const r = await axios.get('/api/student/dashboard'); this.profile = r.data.student; this.form = { ...r.data.student } }
      catch { this.$emit('toast', 'Failed to load profile', 'error') } finally { this.loading = false }
    },
    async save() {
      this.saving = true
      try {
        const r = await axios.put('/api/student/profile', this.form)
        this.profile = r.data.student; this.editMode = false; this.$emit('toast', 'Profile updated')
      } catch (e) { this.$emit('toast', e.response?.data?.error || 'Failed', 'error') } finally { this.saving = false }
    },
    cancelEdit() { this.editMode = false; this.form = { ...this.profile } },
    onFileChange(e) { this.resumeFile = e.target.files[0] },
    async uploadResume() {
      if (!this.resumeFile) return
      this.uploading = true
      const fd = new FormData(); fd.append('resume', this.resumeFile)
      try {
        await axios.post('/api/student/resume', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
        this.$emit('toast', 'Resume uploaded'); this.resumeFile = null; this.load()
      } catch (e) { this.$emit('toast', e.response?.data?.error || 'Upload failed', 'error') }
      finally { this.uploading = false }
    }
  },
  mounted() { this.load() }
}
</script>
