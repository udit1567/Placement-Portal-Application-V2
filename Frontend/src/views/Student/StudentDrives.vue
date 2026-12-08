<script setup>
import { API_BASE_URL } from '../../config.js'
import { ref, computed } from "vue"

const props = defineProps({
  drivesList: {
    type: Array,
    required: true
  },
  studentProfile: {
    type: Object,
    required: true
  },
  myApplications: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['applied'])

const token = localStorage.getItem("token")
const searchQuery = ref("")
const selectedDriveDetails = ref(null)

const filteredDrives = computed(() => {
  return props.drivesList.filter(d => {
    const query = searchQuery.value.toLowerCase()
    return d.company.toLowerCase().includes(query) || d.name.toLowerCase().includes(query)
  })
})

function viewDriveDetails(drive) {
  selectedDriveDetails.value = drive
}

function isEligible(drive) {
  const cgpaEligible = props.studentProfile.cgpa >= drive.min_cgpa
  const branchEligible = drive.eligible_branches.includes(props.studentProfile.branch)
  return cgpaEligible && branchEligible
}

function hasApplied(driveId) {
  return props.myApplications.some(app => app.driveId === driveId)
}

async function submitApplication(driveId) {
  if (hasApplied(driveId)) return
  try {
    const res = await fetch(`${API_BASE_URL}/api/student/apply/${driveId}`, {
      method: "POST",
      headers: { "Authorization": token }
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Application failed")
      return
    }
    alert(data.message)
    selectedDriveDetails.value = null
    emit('applied')
  } catch (err) {
    console.error(err)
  }
}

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
    <h3 class="fw-bold mb-4">Placement Drives</h3>
    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="mb-4">
        <input type="text" class="form-control" placeholder="Search by company or job role..."
          v-model="searchQuery" />
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Company</th>
              <th>Job Title</th>
              <th>Location</th>
              <th>Salary</th>
              <th>Min CGPA</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in filteredDrives" :key="drive.id">
              <td><strong>{{ drive.company }}</strong></td>
              <td>{{ drive.job_title }}</td>
              <td>{{ drive.location }}</td>
              <td>{{ drive.package }}</td>
              <td>{{ drive.min_cgpa }}</td>
              <td>{{ drive.deadline }}</td>
              <td>
                <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
              </td>
              <td>
                <button class="btn btn-primary btn-sm" @click="viewDriveDetails(drive)">View Details</button>
              </td>
            </tr>
            <tr v-if="filteredDrives.length === 0">
              <td colspan="7" class="text-center py-4 text-muted">No active or upcoming placement drives found.</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="selectedDriveDetails" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content border-0">
            <div class="modal-header bg-light border-0">
              <h5 class="modal-title fw-bold">{{ selectedDriveDetails.company }}</h5>
              <button type="button" class="btn-close" @click="selectedDriveDetails = null"></button>
            </div>
            <div class="modal-body p-4">
              <p><b>Role:</b> {{ selectedDriveDetails.job_title }}</p>
              <p><b>Location:</b> {{ selectedDriveDetails.location }}</p>
              <p><b>Salary:</b> {{ selectedDriveDetails.package }}</p>
              <p><b>Minimum CGPA Required:</b> {{ selectedDriveDetails.min_cgpa }}</p>
              <p>
                <b>Eligible Branches:</b>
                {{ selectedDriveDetails.eligible_branches.join(", ") }}
              </p>
              <p>
              <b>Application Deadline:</b>
                {{ selectedDriveDetails.deadline }}
              </p>
              <p ><b>Job Description:</b> {{ selectedDriveDetails.job_description }}</p>
            </div>
            <div class="modal-footer border-0 bg-light">
              <button type="button" class="btn btn-secondary" @click="selectedDriveDetails = null">Close</button>
              <button class="btn btn-success"
                :disabled="hasApplied(selectedDriveDetails.id) || !isEligible(selectedDriveDetails)"
                @click="submitApplication(selectedDriveDetails.id)">
                {{ hasApplied(selectedDriveDetails.id) ? 'Applied' : isEligible(selectedDriveDetails) ? 'Apply Now' :
                  'Not Eligible' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
