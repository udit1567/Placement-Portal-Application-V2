<script setup>
import { computed } from "vue"

const props = defineProps({
  companyApplicants: {
    type: Array,
    required: true
  }
})

// Filter for Selected candidates
const placedApplicants = computed(() => {
  return props.companyApplicants.filter(app => app.status === "Selected")
})

function badgeClass(status) {
  switch (status) {
    case "Selected":
      return "badge bg-success-subtle text-success border border-success-subtle rounded-pill px-3 py-1.5"
    default:
      return "badge bg-light text-dark"
  }
}
</script>

<template>
  <div>
    <!-- table to show the applicant who are selected -->
    <h3 class="fw-bold mb-4">Placements & Hired Candidates</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Student Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Placed Job Role</th>
              <th>Date Hired</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in placedApplicants" :key="app.id">
              <td><strong>{{ app.studentName }}</strong></td>
              <td>{{ app.branch }}</td>
              <td>{{ app.cgpa }}</td>
              <td>{{ app.driveTitle }}</td>
              <td>{{ app.appliedDate}}</td>
              <td>
                <span :class="badgeClass(app.status)">Hired / Selected</span>
              </td>
            </tr>
            <tr v-if="placedApplicants.length === 0">
              <td colspan="6" class="text-center py-4 text-muted">No placed candidates yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
