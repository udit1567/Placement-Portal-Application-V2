<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  applications: {
    type: Array,
    required: true
  }
})

const applicationSearch = ref("")
const filteredApplications = computed(() => {
  return props.applications.filter(app => {
    const query = applicationSearch.value.toLowerCase()
    return app.studentName.toLowerCase().includes(query) ||
      app.company.toLowerCase().includes(query) ||
      app.driveName.toLowerCase().includes(query)
  })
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
    <h3 class="fw-bold mb-4">Student Applications Tracker</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="mb-4">
        <input type="text" class="form-control" placeholder="Search by student, company, or job role..."
          v-model="applicationSearch" />
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Student Name</th>
              <th>Branch</th>
              <th>Drive Name</th>
              <th>Company</th>
              <th>Applied Date</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in filteredApplications" :key="app.id">
              <td><strong>{{ app.studentName }}</strong></td>
              <td>{{ app.branch }}</td>
              <td>{{ app.driveName }}</td>
              <td>{{ app.company }}</td>
              <td>{{ app.appliedDate }}</td>
              <td>
                <span :class="badgeClass(app.status)">{{ app.status }}</span>
              </td>
            </tr>
            <tr v-if="filteredApplications.length === 0">
              <td colspan="6" class="text-center py-4 text-muted">No student applications found.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
