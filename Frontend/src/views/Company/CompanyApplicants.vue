<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  companyApplicants: {
    type: Array,
    required: true
  },
  companyDrives: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['reviewApplicant'])

const applicantSearch = ref("")
const selectedDriveFilter = ref("")

// filter applicants on basis of student-name or cgpa or even by drive-title
const filteredApplicants = computed(() => {
  return props.companyApplicants.filter(app => {
    const search = applicantSearch.value.toLowerCase()

    const matchesSearch =
      app.studentName.toLowerCase().includes(search) ||
      app.cgpa.toString().includes(search)

    const matchesDrive =
      selectedDriveFilter.value === "" ||
      app.driveTitle === selectedDriveFilter.value

    return matchesSearch && matchesDrive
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
    <!-- Table to review all the applicants appplied to placement drives -->
    <h3 class="fw-bold mb-4">Applicants & Review</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <input type="text" class="form-control" placeholder="Search by student name or CGPA..."
            v-model="applicantSearch" />
        </div>
        <div class="col-md-6">
          <select class="form-select" v-model="selectedDriveFilter">
            <option value="">All Drives</option>
            <option v-for="drive in companyDrives" :key="drive.id" :value="drive.job_title">{{ drive.job_title }}
            </option>
          </select>
        </div>
      </div>

      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Student Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Drive Applied</th>
              <th>Date Applied</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in filteredApplicants" :key="app.id">
              <td><strong>{{ app.studentName }}</strong></td>
              <td>{{ app.branch }}</td>
              <td>{{ app.cgpa }}</td>
              <td>{{ app.driveTitle }}</td>
              <td>{{ app.appliedDate }}</td>
              <td>
                <span :class="badgeClass(app.status)">{{ app.status }}</span>
              </td>
              <td>
                <button class="btn btn-primary btn-sm" @click="emit('reviewApplicant', app)">Review</button>
              </td>
            </tr>
            <tr v-if="filteredApplicants.length === 0">
              <td colspan="7" class="text-center py-4 text-muted">No applicants found matching filters.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
