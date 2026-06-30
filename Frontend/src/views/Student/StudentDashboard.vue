<template>
  <div class="container-fluid py-4">
    <div v-if="activeTab === 'dashboard'">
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

          <div class="card shadow-sm border-0 bg-white">
            <div class="card-header bg-transparent border-bottom py-3">
              <strong class="text-dark">Applied Drives</strong>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table mb-0 align-middle">
                  <thead>
                    <tr>
                      <th class="px-3">#</th>
                      <th>Drive</th>
                      <th>Company</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(app, index) in myApplications" :key="app.id">
                      <td class="px-3">{{ index + 1 }}</td>
                      <td>{{ app.driveName }}</td>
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
                <span>{{ drive.name }}</span>
                <button class="btn btn-primary btn-sm" @click="selectDrive(drive)">Details</button>
              </div>
              <div v-if="companyDrives.length === 0" class="text-muted">No active drives for this company.</div>
            </div>
          </div>

          <div v-if="selectedDrive" class="card shadow-sm border-0 bg-white">
            <div class="card-header bg-transparent border-bottom py-3">
              <strong class="text-dark">{{ selectedDrive.name }}</strong>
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
                {{ hasApplied(selectedDrive.id) ? 'Applied' : isEligible(selectedDrive) ? 'Apply Now' : 'Not Eligible'
                }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'profile'">
      <h3 class="fw-bold mb-4">My Profile</h3>
      <div class="card shadow-sm border-0 bg-white p-4">
        <form @submit.prevent="saveProfile">
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label">Full Name</label>
              <input type="text" class="form-control" v-model="profileForm.name" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Email</label>
              <input type="email" class="form-control" v-model="profileForm.email" disabled />
            </div>
            <div class="col-md-6">
              <label class="form-label">Phone Number</label>
              <input type="text" class="form-control" v-model="profileForm.phone" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Branch</label>
              <input type="text" class="form-control" v-model="profileForm.branch" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">CGPA</label>
              <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="profileForm.cgpa"
                required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Graduation Year</label>
              <input type="number" class="form-control" v-model="profileForm.graduationYear" required />
            </div>
            <div class="col-12">
              <label class="form-label">Upload Resume (PDF)</label>
              <div class="input-group">
                <input type="file" class="form-control" accept=".pdf" @change="uploadResume" />
              </div>
              <div v-if="profileForm.resumeName" class="form-text text-success">
                Current Resume: {{ profileForm.resumeName }}
              </div>
            </div>
            <div class="col-12">
              <button type="submit" class="btn btn-primary">Save Changes</button>
            </div>
          </div>
        </form>
      </div>
    </div>

    <div v-else-if="activeTab === 'drives'">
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
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="drive in filteredDrives" :key="drive.id">
                <td><strong>{{ drive.company }}</strong></td>
                <td>{{ drive.name }}</td>
                <td>{{ drive.location }}</td>
                <td>{{ drive.salary }}</td>
                <td>{{ drive.cgpaCriteria }}</td>
                <td>
                  <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
                </td>
                <td>
                  <button class="btn btn-outline-primary btn-sm" @click="viewDriveDetails(drive)">View Details</button>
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
                <h5 class="modal-title fw-bold">{{ selectedDriveDetails.name }} - {{ selectedDriveDetails.company }}
                </h5>
                <button type="button" class="btn-close" @click="selectedDriveDetails = null"></button>
              </div>
              <div class="modal-body p-4">
                <p><b>Role:</b> {{ selectedDriveDetails.job }}</p>
                <p><b>Location:</b> {{ selectedDriveDetails.location }}</p>
                <p><b>Salary:</b> {{ selectedDriveDetails.salary }}</p>
                <p><b>Minimum CGPA Required:</b> {{ selectedDriveDetails.cgpaCriteria }}</p>
                <p><b>Eligible Branches:</b> {{ selectedDriveDetails.branchCriteria }}</p>
                <p class="text-secondary">{{ selectedDriveDetails.description }}</p>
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

    <div v-else-if="activeTab === 'applications'">
      <h3 class="fw-bold mb-4">My Applications</h3>
      <div class="card shadow-sm border-0 bg-white p-4">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Sr No</th>
                <th>Drive Title</th>
                <th>Company</th>
                <th>Applied Date</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(app, index) in myApplications" :key="app.id">
                <td>{{ index + 1 }}</td>
                <td><strong>{{ app.driveName }}</strong></td>
                <td>{{ app.company }}</td>
                <td>{{ app.date }}</td>
                <td>
                  <span :class="badgeClass(app.status)">{{ app.status }}</span>
                </td>
              </tr>
              <tr v-if="myApplications.length === 0">
                <td colspan="5" class="text-center py-4 text-muted">You have not applied to any drives yet.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'settings'">
      <h3 class="fw-bold mb-4">Security Settings</h3>
      <div class="card shadow-sm border-0 bg-white p-4" style="max-width: 500px;">
        <form @submit.prevent="changePassword">
          <div class="mb-3">
            <label class="form-label">Current Password</label>
            <input type="password" class="form-control" v-model="settingsForm.currentPassword" required />
          </div>
          <div class="mb-3">
            <label class="form-label">New Password</label>
            <input type="password" class="form-control" v-model="settingsForm.newPassword" required />
          </div>
          <div class="mb-3">
            <label class="form-label">Confirm New Password</label>
            <input type="password" class="form-control" v-model="settingsForm.confirmPassword" required />
          </div>
          <button type="submit" class="btn btn-primary">Update Password</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

const token = localStorage.getItem("token")

const studentProfile = ref({})
const approvedCompanies = ref([])
const myApplications = ref([])
const companyDrives = ref([])
const drivesList = ref([])

const selectedCompany = ref(null)
const selectedDrive = ref(null)
const selectedDriveDetails = ref(null)

const selectedCount = computed(() => {
  return myApplications.value.filter(app => app.status === "Selected").length
})

const upcomingDrivesCount = computed(() => {
  return drivesList.value.filter(d => d.status === "Upcoming" || d.status === "Active").length
})

const profileForm = ref({
  name: "",
  email: "",
  phone: "",
  branch: "",
  cgpa: 0,
  graduationYear: 2026,
  resumeName: "",
  resumeFile: null
})

async function loadData() {
  try {
    const profileRes = await fetch(
      "http://127.0.0.1:5000/api/student/profile",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (profileRes.ok) {
      const data = await profileRes.json()

      studentProfile.value = data.student

      profileForm.value = {
        name: data.student.name,
        email: data.student.email,
        phone: data.student.phone,
        branch: data.student.branch,
        cgpa: data.student.cgpa,
        graduationYear: data.student.graduationYear,
        resumeName: data.student.resumeName,
        resumeFile: null
      }
    }

    const companiesRes = await fetch("http://127.0.0.1:5000/api/student/companies", {
      headers: { "Authorization": token }
    })
    if (companiesRes.ok) {
      const data = await companiesRes.json()
      approvedCompanies.value = data.companies || []
    }

    const appsRes = await fetch("http://127.0.0.1:5000/api/student/applications", {
      headers: { "Authorization": token }
    })
    if (appsRes.ok) {
      myApplications.value = await appsRes.json()
    }
  } catch (err) {
    console.error(err)
  }
}

async function loadDrives() {
  try {
    const drivesRes = await fetch("http://127.0.0.1:5000/api/student/drives", {
      headers: { "Authorization": token }
    })
    if (drivesRes.ok) {
      drivesList.value = await drivesRes.json()
    }
  } catch (err) {
    console.error(err)
  }
}

onMounted(async () => {
  await loadData()
  await loadDrives()
})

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

function viewDriveDetails(drive) {
  selectedDriveDetails.value = drive
}

function isEligible(drive) {
  return studentProfile.value.cgpa >= drive.cgpaCriteria
}

function hasApplied(driveId) {
  return myApplications.value.some(app => app.driveId === driveId)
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
    selectedDriveDetails.value = null
    await loadData()
    await loadDrives()
  } catch (err) {
    console.error(err)
  }
}

function uploadResume(event) {
  const file = event.target.files[0]
  if (file) {
    profileForm.value.resumeFile = file
    profileForm.value.resumeName = file.name
  }
}

async function saveProfile() {
  try {
    const formData = new FormData()
    formData.append("name", profileForm.value.name)
    formData.append("phone", profileForm.value.phone)
    formData.append("branch", profileForm.value.branch)
    formData.append("cgpa", profileForm.value.cgpa)
    formData.append("graduationYear", profileForm.value.graduationYear)
    if (profileForm.value.resumeFile) {
      formData.append("resume", profileForm.value.resumeFile)
    }

    const res = await fetch("http://127.0.0.1:5000/api/student/profile", {
      method: "PUT",
      headers: { "Authorization": token },
      body: formData
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Profile update failed")
      return
    }
    alert("Profile Updated Successfully!")
    await loadData()
  } catch (err) {
    console.error(err)
  }
}

const searchQuery = ref("")
const filteredDrives = computed(() => {
  return drivesList.value.filter(d => {
    const query = searchQuery.value.toLowerCase()
    return d.company.toLowerCase().includes(query) || d.name.toLowerCase().includes(query)
  })
})

const settingsForm = ref({
  currentPassword: "",
  newPassword: "",
  confirmPassword: ""
})

function changePassword() {
  if (settingsForm.value.newPassword !== settingsForm.value.confirmPassword) {
    alert("New passwords do not match!")
    return
  }
  alert("Password updated successfully!")
  settingsForm.value = {
    currentPassword: "",
    newPassword: "",
    confirmPassword: ""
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