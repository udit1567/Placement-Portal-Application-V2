<script setup>
import { ref } from "vue"

const props = defineProps({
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

const emit = defineEmits(['applied'])

const token = localStorage.getItem("token")
const selectedCompany = ref(null)
const selectedDrive = ref(null)
const companyDrives = ref([])

async function selectCompany(org) {
  selectedCompany.value = org
  selectedDrive.value = null
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/student/companies/${org.id}/drives`, {
      headers: { "Authorization": token }
    })
    if (res.ok) {
      const data = await res.json()
      companyDrives.value = data.drives || []
    }
  } catch (err) {
    console.error(err)
  }
}

function selectDrive(drive) {
  selectedDrive.value = drive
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
    const res = await fetch(`http://127.0.0.1:5000/api/student/apply/${driveId}`, {
      method: "POST",
      headers: { "Authorization": token }
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Application failed")
      return
    }
    alert(data.message)
    selectedDrive.value = null
    selectedCompany.value = null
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
      <div class="col-lg-6">
        <div class="card shadow-sm border-0 bg-white mb-4">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">Organizations</strong>
          </div>
          <div class="card-body">
            <div v-for="org in approvedCompanies" :key="org.id" class="company-row">
              <div>{{ org.name }}</div>
              <button class="btn btn-primary btn-sm" @click="selectCompany(org)">View</button>
            </div>
          </div>
        </div>

        <div class="card shadow-sm border-1 bg-white">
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

      <div class="col-lg-6">
        <div v-if="selectedCompany" class="card shadow-sm border-0 bg-white mb-4">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">{{ selectedCompany.name }}</strong>
          </div>
          <div class="card-body">
            <p class="text-secondary">{{ selectedCompany.description }}</p>
            <h6 class="mt-4 fw-bold">Available Drives</h6>
            <div v-for="drive in companyDrives" :key="drive.id" class="company-row">
              <span>{{ drive.job_title }}</span>
              <button class="btn btn-primary btn-sm" @click="selectDrive(drive)">Details</button>
            </div>
            <div v-if="companyDrives.length === 0" class="text-muted">No active drives for this company.</div>
          </div>
        </div>

        <div v-if="selectedDrive" class="card shadow-sm border-0 bg-white">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">{{ selectedDrive.job_title }}</strong>
          </div>
          <div class="card-body">
            <p><b>Role:</b> {{ selectedDrive.job }}</p>
            <p><b>Location:</b> {{ selectedDrive.location }}</p>
            <p><b>Salary:</b> {{ selectedDrive.salary }}</p>
            <p><b>Required CGPA:</b> {{ selectedDrive.cgpaCriteria }}</p>
            <p><b>Eligible Branches:</b> {{ selectedDrive.branchCriteria }}</p>
            <p class="text-secondary">{{ selectedDrive.description }}</p>
            <button class="btn btn-success" :disabled="hasApplied(selectedDrive.id) || !isEligible(selectedDrive)"
              @click="submitApplication(selectedDrive.id)">
              {{ hasApplied(selectedDrive.id) ? 'Applied' : isEligible(selectedDrive) ? 'Apply Now' : 'Not Eligible' }}
            </button>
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

.company-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border: 1px solid #e3e3e3;
  border-radius: 12px;
  margin-bottom: 12px;
  background-color: #ffffff;
}
</style>
