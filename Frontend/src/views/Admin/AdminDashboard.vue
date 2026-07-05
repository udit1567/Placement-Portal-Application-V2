<script setup>
import { ref, computed, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

const token = localStorage.getItem("token")

const stats = ref({
  studentsCount: 0,
  companiesCount: 0,
  activeDrivesCount: 0,
  placedStudentsCount: 0
})

const pendingCompanies = ref([])
const pendingDrives = ref([])
const students = ref([])
const companies = ref([])
const drives = ref([])
const applications = ref([])
const reportsData = ref({
  placementRate: 0,
  branchStats: []

})

async function loadData() {
  try {
    const statsRes = await fetch(
      "http://127.0.0.1:5000/api/admin/stats",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (statsRes.ok) {
      const data = await statsRes.json()
      stats.value = data
    }

    const pendingCompaniesRes = await fetch(
      "http://127.0.0.1:5000/api/admin/companies/pending",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (pendingCompaniesRes.ok) {
      const data = await pendingCompaniesRes.json()
      pendingCompanies.value = data.companies || []
    }

    const pendingDriveRes = await fetch(
      "http://127.0.0.1:5000/api/admin/drives/pending",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (pendingDriveRes.ok) {
      const data = await pendingDriveRes.json()
      pendingDrives.value = data.drives || []
    }

    const studentsRes = await fetch(
      "http://127.0.0.1:5000/api/admin/students",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (studentsRes.ok) {
      const data = await studentsRes.json()
      students.value = data.students || []
    }

    const companiesRes = await fetch(
      "http://127.0.0.1:5000/api/admin/companies",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (companiesRes.ok) {
      const data = await companiesRes.json()
      companies.value = data.companies || []
    }

    const drivesRes = await fetch(
      "http://127.0.0.1:5000/api/admin/drives",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (drivesRes.ok) {
      const data = await drivesRes.json()
      drives.value = data.drives || []
    }

    const appsRes = await fetch(
      "http://127.0.0.1:5000/api/admin/applications",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (appsRes.ok) {
      const data = await appsRes.json()
      applications.value = data.applications || []
    }

    const reportsRes = await fetch(
      "http://127.0.0.1:5000/api/admin/reports",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (reportsRes.ok) {
      const data = await reportsRes.json()
      reportsData.value = data
    }
  } catch (err) {
    console.error(err)
  }
}

onMounted(async () => {
  await loadData()
})

async function approveCompany(id) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/admin/companies/approve/${id}`, {
      method: "PUT",
      headers: { "Authorization": token }
    })
    if (res.ok) {
      alert("Company registration approved!")
      await loadData()
    }
  } catch (err) {
    console.error(err)
  }
}

async function rejectCompany(id) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/admin/companies/reject/${id}`, {
      method: "DELETE",
      headers: { "Authorization": token }
    })
    if (res.ok) {
      alert("Company registration rejected.")
      await loadData()
    }
  } catch (err) {
    console.error(err)
  }
}

async function approveDrive(id) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/admin/drives/activate/${id}`, {
      method: "PUT",
      headers: { "Authorization": token }
    })
    if (res.ok) {
      alert("Placement drive approved!")
      await loadData()
    }
  } catch (err) {
    console.error(err)
  }
}

async function rejectDrive(id) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/admin/drives/reject/${id}`, {
      method: "DELETE",
      headers: { "Authorization": token }
    })
    if (res.ok) {
      alert("Placement drive request rejected.")
      await loadData()
    }
  } catch (err) {
    console.error(err)
  }
}

async function updateStudentStatus(id, status) {
  try {
    const res = await fetch(
      `http://127.0.0.1:5000/api/admin/students/status/${id}`,
      {
        method: "PUT",
        headers: {
          Authorization: token,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ status })
      }
    )

    if (res.ok) {
      await loadData()
    } else {
      console.error(await res.text())
    }
  } catch (err) {
    console.error(err)
  }
}

async function updateCompanyStatus(id, status) {
  try {
    const res = await fetch(
      `http://127.0.0.1:5000/api/admin/companies/status/${id}`,
      {
        method: "PUT",
        headers: {
          Authorization: token,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ status })
      }
    )

    if (res.ok) {
      await loadData()
    } else {
      console.error(await res.text())
    }
  } catch (err) {
    console.error(err)
  }
}

async function completeDrive(id) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/admin/drives/complete/${id}`, {
      method: "PUT",
      headers: { "Authorization": token }
    })
    if (res.ok) {
      alert("Drive marked completed!")
      await loadData()
    }
  } catch (err) {
    console.error(err)
  }
}

const studentSearch = ref("")
const filteredStudents = computed(() => {
  return students.value.filter(s => {
    const query = studentSearch.value.toLowerCase()
    return s.name.toLowerCase().includes(query) || s.branch.toLowerCase().includes(query)
  })
})

const companySearch = ref("")
const filteredCompanies = computed(() => {
  return companies.value.filter(c => {
    const query = companySearch.value.toLowerCase()
    return c.name.toLowerCase().includes(query) || c.industry.toLowerCase().includes(query)
  })
})

const driveSearch = ref("")
const filteredDrives = computed(() => {
  const query = driveSearch.value.toLowerCase()

  return drives.value.filter(d =>
    d.job_title.toLowerCase().includes(query) ||
    d.company.name.toLowerCase().includes(query) ||
    d.location.toLowerCase().includes(query)
  )
})

const applicationSearch = ref("")
const filteredApplications = computed(() => {
  return applications.value.filter(app => {
    const query = applicationSearch.value.toLowerCase()
    return app.studentName.toLowerCase().includes(query) ||
      app.company.toLowerCase().includes(query) ||
      app.driveName.toLowerCase().includes(query)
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
        <h1 class="fw-bold text-dark">Admin Dashboard</h1>
        <p class="text-muted">Welcome back, Administrator.</p>
      </div>

      <div class="row g-4 mb-4">
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.studentsCount }}</h2>
            <span class="text-muted">Total Students</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.companiesCount }}</h2>
            <span class="text-muted">Total Companies</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.activeDrivesCount }}</h2>
            <span class="text-muted">Active Drives</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.placedStudentsCount }}</h2>
            <span class="text-muted">Placed Students</span>
          </div>
        </div>
      </div>

      <div class="row">
        <div class="col-lg-6">
          <div class="card shadow-sm border-0 bg-white mb-4">
            <div class="card-header bg-transparent border-bottom py-3">
              <strong class="text-dark">Company Registrations Pending Approval</strong>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table mb-0 align-middle">
                  <thead>
                    <tr>
                      <th class="px-3">Company</th>
                      <th>Industry</th>
                      <th>Website</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="company in pendingCompanies" :key="company.id">
                      <td class="px-3"><strong>{{ company.name }}</strong></td>
                      <td>{{ company.industry }}</td>
                      <td><a :href="company.website" target="_blank" class="text-decoration-none">{{ company.website
                          }}</a></td>
                      <td>
                        <div class="btn-group">
                          <button class="btn btn-success btn-sm" @click="approveCompany(company.id)">Approve</button>
                          <button class="btn btn-danger btn-sm" @click="rejectCompany(company.id)">Reject</button>
                        </div>
                      </td>
                    </tr>
                    <tr v-if="pendingCompanies.length === 0">
                      <td colspan="4" class="text-center py-4 text-muted">No pending company registrations.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>

        <div class="col-lg-6">
          <div class="card shadow-sm border-0 bg-white">
            <div class="card-header bg-transparent border-bottom py-3">
              <strong class="text-dark">Placement Drive Approvals Pending</strong>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive">
                <table class="table mb-0 align-middle">
                  <thead>
                    <tr>
                      <th class="px-3">Job Title</th>
                      <th>Company</th>
                      <th>Salary</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="drive in pendingDrives" :key="drive.id">
                      <td class="px-3"><strong>{{ drive.job_title }}</strong></td>
                      <td>{{ drive.company }}</td>
                      <td>{{ drive.package }}</td>
                      <td>
                        <div class="btn-group">
                          <button class="btn btn-success btn-sm" @click="approveDrive(drive.id)">Approve</button>
                          <button class="btn btn-danger btn-sm" @click="rejectDrive(drive.id)">Reject</button>
                        </div>
                      </td>
                    </tr>
                    <tr v-if="pendingDrives.length === 0">
                      <td colspan="4" class="text-center py-4 text-muted">No pending placement drive requests.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'students'">
      <h3 class="fw-bold mb-4">Manage Students</h3>

      <div class="card shadow-sm border-0 bg-white p-4">
        <div class="mb-4">
          <input type="text" class="form-control" placeholder="Search by student name or branch..."
            v-model="studentSearch" />
        </div>
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Student Name</th>
                <th>Branch</th>
                <th>CGPA</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in filteredStudents" :key="s.id">
                <td><strong>{{ s.name }}</strong></td>
                <td>{{ s.branch }}</td>
                <td>{{ s.cgpa }}</td>

                <td>
                  <span :class="s.status === 'Active' ? 'badge bg-success' : 'badge bg-danger'">
                    {{ s.status }}
                  </span>
                </td>

                <td>
                  <button class="btn btn-sm" :class="s.status === 'Active'
                    ? 'btn-outline-danger'
                    : 'btn-outline-success'" @click="updateStudentStatus(
                      s.id,
                      s.status === 'Active' ? 'Blocked' : 'Active'
                    )">
                    {{ s.status === 'Active' ? 'Block' : 'Unblock' }}
                  </button>
                </td>
              </tr>

              <tr v-if="filteredStudents.length === 0">
                <td colspan="5" class="text-center py-4 text-muted">
                  No students found matching your query.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'companies'">
      <h3 class="fw-bold mb-4">Manage Companies</h3>

      <div class="card shadow-sm border-0 bg-white p-4">
        <div class="mb-4">
          <input type="text" class="form-control" placeholder="Search by company name or industry..."
            v-model="companySearch" />
        </div>
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Company Name</th>
                <th>Industry</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="c in filteredCompanies" :key="c.id">
                <td><strong>{{ c.name }}</strong></td>
                <td>{{ c.industry }}</td>

                <td>
                  <span :class="{
                    'badge bg-success': c.status === 'Approved',
                    'badge bg-warning text-dark': c.status === 'Pending',
                    'badge bg-danger': c.status === 'Blocked' || c.status === 'Rejected'
                  }">
                    {{ c.status }}
                  </span>
                </td>

                <td>
                  <button class="btn btn-sm" :class="c.status === 'Approved'
                    ? 'btn-outline-danger'
                    : 'btn-outline-success'" @click="updateCompanyStatus(
                      c.id,
                      c.status === 'Approved' ? 'Blocked' : 'Approved'
                    )">
                    {{ c.status === 'Approved' ? 'Block' : 'Approve' }}
                  </button>
                </td>
              </tr>

              <tr v-if="filteredCompanies.length === 0">
                <td colspan="4" class="text-center py-4 text-muted">
                  No companies found matching your query.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div v-else-if="activeTab === 'drives'">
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
                  <button v-if="drive.status === 'Active'" class="btn btn-outline-secondary btn-sm"
                    @click="completeDrive(drive.id)">Mark Completed</button>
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

    <div v-else-if="activeTab === 'applications'">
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

    <div v-else-if="activeTab === 'reports'">
      <div class="row g-4 mb-4">
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.studentsCount }}</h2>
            <span class="text-muted">Total Students</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.companiesCount }}</h2>
            <span class="text-muted">Total Companies</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.activeDrivesCount }}</h2>
            <span class="text-muted">Active Drives</span>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card stat-card shadow-sm border-0 bg-white">
            <h2 class="fw-bold text-dark">{{ stats.placedStudentsCount }}</h2>
            <span class="text-muted">Placed Students</span>
          </div>
        </div>
      </div>
      <h3 class="fw-bold mb-4">Placement Analytics Reports</h3>

      <div class="row g-4 mb-4">

        <div class="col-md-6">
          <div class="card shadow-sm border-0 bg-white p-4 text-center">
            <h5 class="fw-bold text-dark mb-2">
              Overall Student Placement Rate
            </h5>

            <div class="display-3 fw-bold text-success">
              {{ reportsData.overall?.placement_rate ?? 0 }}%
            </div>

            <p class="text-muted mt-2">
              Percentage of students selected through portal drives.
            </p>
          </div>
        </div>

        <div class="col-md-6">
          <div class="card shadow-sm border-0 bg-white p-4">
            <h5 class="fw-bold text-dark mb-4 text-center">
              Placement Progress by Department
            </h5>

            <div v-for="stat in reportsData.departments" :key="stat.branch" class="mb-3">
              <div class="d-flex justify-content-between mb-1">
                <small class="fw-bold text-secondary">
                  {{ stat.branch }}
                </small>

                <small class="text-muted">
                  {{ stat.placed }} / {{ stat.students }}
                  Placed ({{ stat.placement_rate }}%)
                </small>
              </div>

              <div class="progress" style="height:10px;">
                <div class="progress-bar bg-primary" role="progressbar" :style="{ width: stat.placement_rate + '%' }">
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