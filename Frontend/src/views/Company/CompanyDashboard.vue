<script setup>
import { ref, computed, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

const token = localStorage.getItem("token")

const companyProfile = ref({})
const companyDrives = ref([])
const companyApplicants = ref([])

const activeReviewApplicant = ref(null)

const activeCompanyDrives = computed(() => {
  return companyDrives.value.filter(d => d.status === "Upcoming" || d.status === "Active")
})


const recentApplicants = computed(() => {
  return companyApplicants.value.filter(app => app.status === "Applied").slice(0, 5)
})

const hiredCount = computed(() => {
  return companyApplicants.value.filter(app => app.status === "Selected").length
})

const profileForm = ref({
  name: "",
  email: "",
  phone: "",
  website: "",
  industry: "",
  description: ""
})

const driveForm = ref({
  name: "",
  job: "",
  location: "",
  salary: "",
  cgpaCriteria: null,
  branchCriteria: "",
  description: ""
})

async function loadData() {
  try {
    const profileRes = await fetch(
      "http://127.0.0.1:5000/api/company/profile",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (profileRes.ok) {

      const data = await profileRes.json()

      companyProfile.value = data.company

      profileForm.value = {
        name: data.company.name,
        email: data.company.email,
        website: data.company.website,
        description: data.company.description
      }
    }

    const drivesRes = await fetch("http://127.0.0.1:5000/api/company/drives", {
      headers: {
        Authorization: token
      }
    })

    if (drivesRes.ok) {
      const data = await drivesRes.json()
      companyDrives.value = data.drives
    }

    const applicantsRes = await fetch("http://127.0.0.1:5000/api/company/applicants", {
      headers: { "Authorization": token }
    })
    if (applicantsRes.ok) {
      companyApplicants.value = await applicantsRes.json()
    }
  } catch (err) {
    console.error(err)
  }
}

onMounted(async () => {
  await loadData()
})

function viewApplicantDetails(app) {
  activeReviewApplicant.value = app
}

function downloadResume() {
  alert("Downloading Resume File...")
}

async function changeApplicantStatus(appId, newStatus) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/company/applications/${appId}/status`, {
      method: "PUT",
      headers: {
        "Authorization": token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ status: newStatus })
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Failed to update status")
      return
    }
    alert(data.message)
    activeReviewApplicant.value = null
    await loadData()
  } catch (err) {
    console.error(err)
  }
}

async function saveProfile() {
  try {
    const res = await fetch("http://127.0.0.1:5000/api/company/profile", {
      method: "PUT",
      headers: {
        "Authorization": token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify(profileForm.value)
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Failed to update profile")
      return
    }
    alert("Profile Updated Successfully!")
    await loadData()
  } catch (err) {
    console.error(err)
  }
}

async function submitDrive() {
  try {
    const res = await fetch("http://127.0.0.1:5000/api/company/drives", {
      method: "POST",
      headers: {
        Authorization: token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        ...driveForm.value,
        eligible_branches: driveForm.value.eligible_branches
          .split(",")
          .map(b => b.trim())
          .filter(Boolean)
      })
    })

    const data = await res.json()

    if (!res.ok) {
      alert(data.error || "Failed to create drive")
      return
    }

    alert(data.message)

    driveForm.value = {
      job_title: "",
      job_description: "",
      eligible_branches: "",
      min_cgpa: "",
      package: "",
      location: "",
      deadline: ""
    }

    await loadData()

  } catch (err) {
    console.error(err)
  }
}

async function changeDriveStatus(driveId, newStatus) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/company/drives/${driveId}/status`, {
      method: "PUT",
      headers: {
        "Authorization": token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ status: newStatus })
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Failed to update drive status")
      return
    }
    alert(data.message)
    await loadData()
  } catch (err) {
    console.error(err)
  }
}

const applicantSearch = ref("")
const selectedDriveFilter = ref("")

const filteredApplicants = computed(() => {
  return companyApplicants.value.filter(app => {
    const matchesSearch = app.studentName.toLowerCase().includes(applicantSearch.value.toLowerCase()) ||
      app.studentCgpa.toString().includes(applicantSearch.value)
    const matchesDrive = selectedDriveFilter.value === "" || app.driveName === selectedDriveFilter.value
    return matchesSearch && matchesDrive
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
  <div class="container-fluid py-4">
    <div v-if="activeTab === 'dashboard'">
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
              <button class="btn btn-success btn-sm" @click="activeTab = 'drives'">Create Drive</button>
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
                    <small class="text-muted">{{ app.driveName }}</small>
                  </div>
                  <button class="btn btn-outline-primary btn-sm" @click="viewApplicantDetails(app)">Review</button>
                </li>
                <li v-if="recentApplicants.length === 0" class="list-group-item text-center py-4 text-muted">No
                  applications to review.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'profile'">
      <h3 class="fw-bold mb-4">Company Profile</h3>
      <div class="card shadow-sm border-0 bg-white p-4">
        <form @submit.prevent="saveProfile">
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label">Company Name</label>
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
              <label class="form-label">Website</label>
              <input type="url" class="form-control" v-model="profileForm.website" required />
            </div>
            <div class="col-md-6">
              <label class="form-label">Industry</label>
              <input type="text" class="form-control" v-model="profileForm.industry" required />
            </div>
            <div class="col-12">
              <label class="form-label">Company Description</label>
              <textarea class="form-control" rows="4" v-model="profileForm.description" required></textarea>
            </div>
            <div class="col-12">
              <button type="submit" class="btn btn-primary">Save Changes</button>
            </div>
          </div>
        </form>
      </div>
    </div>

    <div v-else-if="activeTab === 'drives'">
      <h3 class="fw-bold mb-4">Manage Placement Drives</h3>

      <div class="card shadow-sm border-0 bg-white p-4 mb-4">
        <h5 class="fw-bold mb-3 text-dark">Create Placement Drive</h5>
        <form @submit.prevent="submitDrive">
          <div class="row g-3">

            <div class="col-md-6">
              <label class="form-label">Job Title</label>
              <input type="text" class="form-control" v-model="driveForm.job_title" placeholder="e.g. Software Engineer"
                required />
            </div>

            <div class="col-md-6">
              <label class="form-label">Package (LPA)</label>
              <input type="number" step="0.1" class="form-control" v-model="driveForm.package" placeholder="e.g. 12"
                required />
            </div>

            <div class="col-md-6">
              <label class="form-label">Location</label>
              <input type="text" class="form-control" v-model="driveForm.location" placeholder="e.g. Bangalore / Remote"
                required />
            </div>

            <div class="col-md-6">
              <label class="form-label">Application Deadline</label>
              <input type="datetime-local" class="form-control" v-model="driveForm.deadline" required />
            </div>

            <div class="col-md-6">
              <label class="form-label">Minimum CGPA</label>
              <input type="number" step="0.1" min="0" max="10" class="form-control" v-model="driveForm.min_cgpa"
                placeholder="e.g. 7.5" required />
            </div>

            <div class="col-md-6">
              <label class="form-label">Eligible Branches</label>
              <input type="text" class="form-control" v-model="driveForm.eligible_branches" placeholder="CSE, IT, ECE"
                required />
              <small class="text-muted">
                Separate multiple branches using commas.
              </small>
            </div>

            <div class="col-12">
              <label class="form-label">Job Description</label>
              <textarea rows="5" class="form-control" v-model="driveForm.job_description"
                placeholder="Describe responsibilities, requirements and skills..." required></textarea>
            </div>

            <div class="col-12 text-end">
              <button type="submit" class="btn btn-success">
                <i class="bi bi-send-fill me-2"></i>
                Post Placement Drive
              </button>
            </div>

          </div>
        </form>
      </div>

      <div class="card shadow-sm border-0 bg-white p-4">
        <h5 class="fw-bold mb-3 text-dark">Active Placement Drives</h5>
        <div class="table-responsive">
          <table class="table align-middle">
            <thead>
              <tr>
                <th>Drive Title</th>
                <th>Location</th>
                <th>Salary</th>
                <th>Min CGPA</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="drive in companyDrives" :key="drive.id">
                <td><strong>{{ drive.job_title }}</strong></td>
                <td>{{ drive.location }}</td>
                <td>{{ drive.package }}</td>
                <td>{{ drive.min_cgpa }}</td>
                <td>
                  <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
                </td>
                <td>
                  <div class="btn-group">
                    <button v-if="drive.status === 'Active'" class="btn btn-outline-secondary btn-sm"
                      @click="changeDriveStatus(drive.id, 'Completed')">
                      Complete
                    </button>

                    <button v-if="drive.status === 'Active'" class="btn btn-outline-danger btn-sm"
                      @click="changeDriveStatus(drive.id, 'Closed')">
                      Close
                    </button>

                    <button v-if="drive.status === 'Upcoming'" class="btn btn-outline-warning btn-sm" disabled>
                      Waiting for Admin Approval
                    </button>

                    <button v-if="drive.status === 'Completed' || drive.status === 'Closed'"
                      class="btn btn-outline-primary btn-sm" @click="changeDriveStatus(drive.id, 'Active')">
                      Reopen
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="companyDrives.length === 0">
                <td colspan="6" class="text-center py-4 text-muted">No placement drives created yet.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'applicants'">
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
              <option v-for="drive in companyDrives" :key="drive.id" :value="drive.name">{{ drive.name }}</option>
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
                <td>{{ app.studentBranch }}</td>
                <td>{{ app.studentCgpa }}</td>
                <td>{{ app.driveName }}</td>
                <td>{{ app.date }}</td>
                <td>
                  <span :class="badgeClass(app.status)">{{ app.status }}</span>
                </td>
                <td>
                  <button class="btn btn-outline-primary btn-sm" @click="viewApplicantDetails(app)">Review</button>
                </td>
              </tr>
              <tr v-if="filteredApplicants.length === 0">
                <td colspan="7" class="text-center py-4 text-muted">No applicants found matching filters.</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="activeReviewApplicant" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
          <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content border-0">
              <div class="modal-header bg-light border-0">
                <h5 class="modal-title fw-bold">Review Applicant: {{ activeReviewApplicant.studentName }}</h5>
                <button type="button" class="btn-close" @click="activeReviewApplicant = null"></button>
              </div>
              <div class="modal-body p-4">
                <p><b>Name:</b> {{ activeReviewApplicant.studentName }}</p>
                <p><b>Branch:</b> {{ activeReviewApplicant.studentBranch }}</p>
                <p><b>CGPA:</b> {{ activeReviewApplicant.studentCgpa }}</p>
                <p><b>Applied For:</b> {{ activeReviewApplicant.driveName }}</p>
                <p><b>Application Status:</b> <span :class="badgeClass(activeReviewApplicant.status)">{{
                  activeReviewApplicant.status }}</span></p>
                <hr />
                <p><b>Resume:</b> <a href="#" @click.prevent="downloadResume"
                    class="text-decoration-underline text-primary"><i
                      class="bi bi-file-pdf me-1"></i>View_Resume_Amit_Sharma.pdf</a></p>
              </div>
              <div class="modal-footer border-0 bg-light d-flex justify-content-between">
                <button type="button" class="btn btn-secondary" @click="activeReviewApplicant = null">Close</button>
                <div class="btn-group">
                  <button class="btn btn-warning btn-sm text-dark"
                    @click="changeApplicantStatus(activeReviewApplicant.id, 'Shortlisted')">Shortlist</button>
                  <button class="btn btn-success btn-sm"
                    @click="changeApplicantStatus(activeReviewApplicant.id, 'Selected')">Hire</button>
                  <button class="btn btn-danger btn-sm"
                    @click="changeApplicantStatus(activeReviewApplicant.id, 'Rejected')">Reject</button>
                </div>
              </div>
            </div>
          </div>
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