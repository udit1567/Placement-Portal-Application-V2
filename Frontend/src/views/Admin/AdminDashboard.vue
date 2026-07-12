<script setup>
import { ref, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

import AdminOverview from "./AdminOverview.vue"
import AdminStudents from "./AdminStudents.vue"
import AdminCompanies from "./AdminCompanies.vue"
import AdminDrives from "./AdminDrives.vue"
import AdminApplications from "./AdminApplications.vue"
import AdminReports from "./AdminReports.vue"

const token = localStorage.getItem("token")
// stats shown on the top of the UI in Boxes total-student/total-companies 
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
  overall: { placement_rate: 0 },
  departments: []
})

const activeReviewStudent = ref(null)
const isViewingStudentResume = ref(false)

const activeReviewCompany = ref(null)
const activeReviewDrive = ref(null)

function viewStudentDetails(student) {
  isViewingStudentResume.value = false
  activeReviewStudent.value = student
}

function viewCompanyDetails(company) {
  activeReviewCompany.value = company
}

function viewDriveDetails(drive) {
  activeReviewDrive.value = drive
}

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
      students.value = data.students || data || []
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
      companies.value = data.companies || data || []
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
      drives.value = data.drives || data || []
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
      applications.value = data.applications || data || []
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

async function updateDriveStatus(id, status) {
  try {
    const res = await fetch(
      `http://127.0.0.1:5000/api/admin/drives/status/${id}`,
      {
        method: "PUT",
        headers: {
          "Authorization": token,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ status })
      }
    );

    const data = await res.json();

    if (res.ok) {
      alert(data.message);
      activeReviewDrive.value = null;
      await loadData();
    } else {
      alert(data.message);
    }
  } catch (err) {
    console.error(err);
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
    const data = await res.json()
    if (res.ok) {
      alert(data.message)
      activeReviewStudent.value = null
      isViewingStudentResume.value = false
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

    const data = await res.json()

    if (res.ok) {
      alert(data.message)
      activeReviewCompany.value = null
      await loadData()
    } else {
      alert(data.message)
    }
  } catch (err) {
    console.error(err)
  }
}
</script>

<template>
  <div class="container-fluid py-4">
    <AdminOverview v-if="activeTab === 'dashboard'" :stats="stats" :pending-companies="pendingCompanies"
      :pending-drives="pendingDrives" @update-company-status="updateCompanyStatus"
      @update-drive-status="updateDriveStatus" @view-company="viewCompanyDetails" @view-drive="viewDriveDetails" />

    <AdminStudents v-else-if="activeTab === 'students'" :students="students"
      @update-student-status="updateStudentStatus" @view-student="viewStudentDetails" />

    <AdminCompanies v-else-if="activeTab === 'companies'" :companies="companies"
      @update-company-status="updateCompanyStatus" @view-company="viewCompanyDetails" />

    <AdminDrives v-else-if="activeTab === 'drives'" :drives="drives" @update-drive-status="updateDriveStatus" />

    <AdminApplications v-else-if="activeTab === 'applications'" :applications="applications" />

    <AdminReports v-else-if="activeTab === 'reports'" :stats="stats" :reports-data="reportsData" />
  </div>


  <!-- Popup modal to review Student details -->
  <div v-if="activeReviewStudent" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
    <div class="modal-dialog modal-dialog-centered" :class="isViewingStudentResume ? 'modal-xl' : 'modal-md'">
      <div class="modal-content border-0">
        <div class="modal-header bg-light border-0 d-flex justify-content-between align-items-center">
          <div class="d-flex align-items-center gap-2">
            <button v-if="isViewingStudentResume" class="btn btn-secondary btn-sm"
              @click="isViewingStudentResume = false">
              <i class="bi bi-arrow-left"></i> Back
            </button>
            <h5 class="modal-title fw-bold mb-0">
              {{ isViewingStudentResume ? 'Resume: ' : 'Student Details: ' }}{{ activeReviewStudent.name }}
            </h5>
          </div>
          <button type="button" class="btn-close"
            @click="activeReviewStudent = null; isViewingStudentResume = false"></button>
        </div>

        <div class="modal-body p-4">
          <div v-if="!isViewingStudentResume">
            <p><b>Name:</b> {{ activeReviewStudent.name }}</p>
            <p><b>Branch:</b> {{ activeReviewStudent.branch }}</p>
            <p><b>CGPA:</b> {{ activeReviewStudent.cgpa }}</p>
            <p><b>Graduation Year:</b> {{ activeReviewStudent.graduationYear || 'N/A' }}</p>
            <p><b>Phone:</b> {{ activeReviewStudent.phone || 'N/A' }}</p>
            <p><b>Email:</b> {{ activeReviewStudent.email || 'N/A' }}</p>
            <p><b>Status:</b>
              <span :class="activeReviewStudent.status === 'Active' ? 'badge bg-success' : 'badge bg-danger'">
                {{ activeReviewStudent.status }}
              </span>
            </p>

            <h6 class="fw-bold mt-4 mb-3">Resume</h6>
            <button v-if="activeReviewStudent.resumeUrl"
              class="btn btn-primary w-100 py-3 d-flex align-items-center justify-content-center gap-2"
              @click="isViewingStudentResume = true">
              <i class="bi bi-file-pdf fs-4"></i> View Resume Fullscreen
            </button>
            <p v-else class="text-muted text-center py-2">No resume uploaded by student.</p>
          </div>

          <div v-else>
            <iframe :src="`http://127.0.0.1:5000/api/company/resumes/${activeReviewStudent.resumeUrl}`" width="100%"
              height="700" style="border:1px solid #ddd;border-radius:8px;"></iframe>
          </div>
        </div>

        <div class="modal-footer border-0 bg-light d-flex justify-content-between">
          <button type="button" class="btn btn-secondary"
            @click="activeReviewStudent = null; isViewingStudentResume = false">Close</button>

          <button class="btn btn-sm" :class="activeReviewStudent.status === 'Active' ? 'btn-danger' : 'btn-success'"
            @click="updateStudentStatus(activeReviewStudent.id, activeReviewStudent.status === 'Active' ? 'Blocked' : 'Active')">
            {{ activeReviewStudent.status === 'Active' ? 'Block Student' : 'Unblock Student' }}
          </button>
        </div>
      </div>
    </div>
  </div>


  <!-- Popup modal to review Company details to approve it -->
  <div v-if="activeReviewCompany" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0">
        <div class="modal-header bg-light border-0">
          <h5 class="modal-title fw-bold">Company Details: {{ activeReviewCompany.name }}</h5>
          <button type="button" class="btn-close" @click="activeReviewCompany = null"></button>
        </div>
        <div class="modal-body p-4">
          <p><b>Name:</b> {{ activeReviewCompany.name }}</p>
          <p><b>Industry:</b> {{ activeReviewCompany.industry || 'N/A' }}</p>
          <p><b>Website:</b>
            <a v-if="activeReviewCompany.website"
              :href="activeReviewCompany.website.startsWith('http') ? activeReviewCompany.website : 'http://' + activeReviewCompany.website"
              target="_blank">
              {{ activeReviewCompany.website }}
            </a>
            <span v-else>N/A</span>
          </p>
          <p><b>Phone:</b> {{ activeReviewCompany.phone || 'N/A' }}</p>
          <p><b>Created At:</b> {{ activeReviewCompany.created_at || 'N/A' }}</p>
          <p><b>Status:</b>
            <span :class="activeReviewCompany.status === 'Approved' ? 'badge bg-success' : 'badge bg-danger'">
              {{ activeReviewCompany.status }}
            </span>
          </p>

          <h6 class="fw-bold mt-4 mb-2">Description</h6>
          <p class="text-secondary bg-light p-3 rounded" style="white-space: pre-wrap;">
            {{ activeReviewCompany.description || 'No description provided.' }}
          </p>
        </div>
        <div class="modal-footer border-0 bg-light d-flex justify-content-between">
          <button type="button" class="btn btn-secondary" @click="activeReviewCompany = null">Close</button>

          <button class="btn btn-sm" :class="activeReviewCompany.status === 'Approved' ? 'btn-danger' : 'btn-success'"
            @click="updateCompanyStatus(activeReviewCompany.id, activeReviewCompany.status === 'Approved' ? 'Blocked' : 'Approved')">
            {{ activeReviewCompany.status === 'Approved' ? 'Block Company' : 'Approve Company' }}
          </button>
        </div>
      </div>
    </div>
  </div>
  <!-- Popup modal to review Drive details details -->
  <div v-if="activeReviewDrive" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0">
        <div class="modal-header bg-light border-0">
          <h5 class="modal-title fw-bold">Placement Drive Details</h5>
          <button type="button" class="btn-close" @click="activeReviewDrive = null"></button>
        </div>
        <div class="modal-body p-4">
          <p><b>Company:</b> {{ activeReviewDrive.company }}</p>
          <p><b>Job Title:</b> {{ activeReviewDrive.job_title }}</p>
          <p><b>Salary Package:</b> {{ activeReviewDrive.package }}</p>
          <p><b>Location:</b> {{ activeReviewDrive.location || 'N/A' }}</p>
          <p><b>Minimum CGPA:</b> {{ activeReviewDrive.min_cgpa }}</p>
          <p><b>Eligible Branches:</b>
            <span v-for="branch in activeReviewDrive.eligible_branches" :key="branch"
              class="badge bg-secondary-subtle text-secondary me-1">
              {{ branch }}
            </span>
          </p>
          <p><b>Application Deadline:</b> {{ activeReviewDrive.deadline }}</p>
          <p><b>Status:</b>
            <span class="badge bg-warning text-dark">{{ activeReviewDrive.status }}</span>
          </p>

          <h6 class="fw-bold mt-4 mb-2">Job Description</h6>
          <p class="text-secondary bg-light p-3 rounded" style="white-space: pre-wrap;">
            {{ activeReviewDrive.job_description || 'No description provided.' }}
          </p>
        </div>
        <div class="modal-footer border-0 bg-light d-flex justify-content-between">
          <button type="button" class="btn btn-secondary" @click="activeReviewDrive = null">Close</button>

          <div class="d-flex gap-2">
            <button class="btn btn-success" @click="updateDriveStatus(activeReviewDrive.id, 'Active')">Approve
              Drive</button>
            <button class="btn btn-danger" @click="updateDriveStatus(activeReviewDrive.id, 'Rejected')">Reject
              Drive</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>