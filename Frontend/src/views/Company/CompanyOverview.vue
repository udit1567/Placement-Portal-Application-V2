<script setup>
import { computed } from "vue"

const props = defineProps({
  companyProfile: {
    type: Object,
    required: true
  },
  companyDrives: {
    type: Array,
    required: true
  },
  companyApplicants: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['reviewApplicant', 'createDrive'])

// filter active or Upcoming drives
const activeCompanyDrives = computed(() => {
  return props.companyDrives.filter(d => d.status === "Upcoming" || d.status === "Active")
})

// filtering recent applicants
const recentApplicants = computed(() => {
  return props.companyApplicants.filter(app => app.status === "Applied").slice(0, 5)
})
//  counting number of studnets with statis = selected
const hiredCount = computed(() => {
  return props.companyApplicants.filter(app => app.status === "Selected").length
})

function badgeClass(status) {
  switch (status) {
    case "Selected":
      return "badge bg-success-subtle text-success border border-success-subtle rounded-pill px-3 py-1.5"
    case "Shortlisted":
      return "badge bg-info-subtle text-info border border-info-subtle rounded-pill px-3 py-1.5"
    case "Applied":
      return "badge bg-primary-subtle text-primary border border-primary-subtle rounded-pill px-3 py-1.5"
    case "Rejected":
      return "badge bg-danger-subtle text-danger border border-danger-subtle rounded-pill px-3 py-1.5"
    case "Active":
      return "badge bg-success"
    case "Upcoming":
      return "badge bg-warning text-dark"
    case "Pending":
      return "badge bg-warning text-dark"
    case "Completed":
      return "badge bg-secondary"
    case "Closed":
      return "badge bg-dark"
    default:
      return "badge bg-light text-dark"
  }
}
</script>

<template>
  <div>
    <div class="mb-4">
      <h1 class="fw-bold text-dark">Dashboard</h1>
      <p class="text-muted">Welcome back, {{ companyProfile.name }}.</p>
    </div>

    <div class="row g-4 mb-4">
      <div class="col-md-4">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ companyDrives.length }}</h2>
          <span class="text-muted">Total Placement Drives</span>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ companyApplicants.length }}</h2>
          <span class="text-muted">Total Applicants</span>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ hiredCount }}</h2>
          <span class="text-muted">Students Hired</span>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-lg-7">
        <div class="card shadow-sm border-0 bg-white mb-4">
          <div
            class="card-header bg-transparent border-bottom py-3 d-flex justify-content-between align-items-center">
            <strong class="text-dark">Active & Upcoming Drives</strong>
            <button class="btn btn-success btn-sm" @click="emit('createDrive')">Create Drive</button>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table mb-0 align-middle">
                <thead>
                  <tr>
                    <th class="px-3">Drive Name</th>
                    <th>Location</th>
                    <th>Package</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="drive in activeCompanyDrives" :key="drive.id">
                    <td class="px-3"><strong>{{ drive.job_title }}</strong></td>
                    <td>{{ drive.location }}</td>
                    <td>{{ drive.package }}</td>
                    <td>
                      <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
                    </td>
                  </tr>
                  <tr v-if="activeCompanyDrives.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">No active or upcoming drives.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-5">
        <div class="card shadow-sm border-0 bg-white mb-4">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">Recent Applicants</strong>
          </div>
          <div class="card-body p-0">
            <ul class="list-group list-group-flush">
              <li v-for="app in recentApplicants" :key="app.id"
                class="list-group-item d-flex justify-content-between align-items-center py-3">
                <div>
                  <div class="fw-bold text-dark">{{ app.studentName }}</div>
                  <small class="text-muted">{{ app.driveTitle }}</small>
                </div>
                <button class="btn btn-primary btn-sm" @click="emit('reviewApplicant', app)">Review</button>
              </li>
              <li v-if="recentApplicants.length === 0" class="list-group-item text-center py-4 text-muted">No
                applications to review.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.stat-card {
  padding: 24px;
  border-radius: 12px;
  text-align: center;
}

.stat-card h2 {
  margin-bottom: 6px;
  font-size: 2.2rem;
}
</style>
