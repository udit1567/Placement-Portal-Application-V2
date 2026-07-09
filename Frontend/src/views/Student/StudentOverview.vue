<script setup>
defineProps({
  studentProfile: {
    type: Object,
    required: true
  },
  approvedCompanies: {
    type: Array,
    required: true
  },
  myApplications: {
    type: Array,
    required: true
  },
  selectedCount: {
    type: Number,
    required: true
  },
  upcomingDrivesCount: {
    type: Number,
    required: true
  }
})

defineEmits(['applied'])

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
      <p class="text-muted">Welcome back, {{ studentProfile.name }}.</p>
    </div>

    <div class="row g-4 mb-4">
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ approvedCompanies.length }}</h2>
          <span class="text-muted">Total Companies</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ myApplications.length }}</h2>
          <span class="text-muted">Applied</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ selectedCount }}</h2>
          <span class="text-muted">Selected</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ upcomingDrivesCount }}</h2>
          <span class="text-muted">Upcoming</span>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-12">
        <div class="card shadow-sm border-0 bg-white">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">Applied Drives</strong>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table mb-0 align-middle">
                <thead>
                  <tr>
                    <th class="px-3">id.</th>
                    <th>Drive</th>
                    <th>Company</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(app, index) in myApplications" :key="app.id">
                    <td class="px-3">{{ index + 1 }}</td>
                    <td>{{ app.jobTitle }}</td>
                    <td>{{ app.company }}</td>
                    <td>
                      <span :class="badgeClass(app.status)">{{ app.status }}</span>
                    </td>
                  </tr>
                  <tr v-if="myApplications.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">No applications submitted yet.</td>
                  </tr>
                </tbody>
              </table>
            </div>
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
