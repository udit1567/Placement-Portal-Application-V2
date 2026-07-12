<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  drives: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['updateDriveStatus'])

const driveSearch = ref("")
const filteredDrives = computed(() => {
  const query = driveSearch.value.toLowerCase()

  return props.drives.filter(d =>
    d.job_title.toLowerCase().includes(query) ||
    d.company.name.toLowerCase().includes(query) ||
    d.location.toLowerCase().includes(query)
  )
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
    <h3 class="fw-bold mb-4">Monitor Placement Drives</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="mb-4">
        <input type="text" class="form-control" placeholder="Search by drive title or company..."
          v-model="driveSearch" />
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Job Title</th>
              <th>Company</th>
              <th>Location</th>
              <th>Salary</th>
              <th>CGPA Requirement</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in filteredDrives" :key="drive.id">
              <td><strong>{{ drive.job_title }}</strong></td>
              <td>{{ drive.company.name }}</td>
              <td>{{ drive.location }}</td>
              <td>{{ drive.package }}</td>
              <td>{{ drive.min_cgpa }}</td>
              <td>
                <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
              </td>
              <td>
                <button v-if="drive.status === 'Active'" class="btn btn-warning btn-sm"
                  @click="emit('updateDriveStatus', drive.id, 'Completed')">Mark Completed</button>
                  <button v-if="drive.status === 'Completed'" class="btn btn-primary btn-sm"
                  @click="emit('updateDriveStatus', drive.id, 'Active')">Reopen</button>
              </td>
            </tr>
            <tr v-if="filteredDrives.length === 0">
              <td colspan="7" class="text-center py-4 text-muted">No placement drives found matching search.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
