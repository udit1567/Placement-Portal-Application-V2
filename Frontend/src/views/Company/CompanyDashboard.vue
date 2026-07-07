<script setup>
import { ref, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

// Import subcomponents
import CompanyOverview from "./CompanyOverview.vue"
import CompanyProfile from "./CompanyProfile.vue"
import CompanyDrives from "./CompanyDrives.vue"
import CompanyApplicants from "./CompanyApplicants.vue"

const token = localStorage.getItem("token")

const companyProfile = ref({})
const companyDrives = ref([])
const companyApplicants = ref([])

const activeReviewApplicant = ref(null)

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

    const applicantsRes = await fetch(
      "http://127.0.0.1:5000/api/company/applicants",
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (applicantsRes.ok) {
      const data = await applicantsRes.json()
      companyApplicants.value = data.applicants || []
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
    <CompanyOverview
      v-if="activeTab === 'dashboard'"
      :company-profile="companyProfile"
      :company-drives="companyDrives"
      :company-applicants="companyApplicants"
      @review-applicant="viewApplicantDetails"
      @create-drive="activeTab = 'drives'"
    />

    <CompanyProfile
      v-else-if="activeTab === 'profile'"
      :company-profile="companyProfile"
      @profile-saved="loadData"
    />

    <CompanyDrives
      v-else-if="activeTab === 'drives'"
      :company-drives="companyDrives"
      @drive-created="loadData"
      @drive-status-changed="loadData"
    />

    <CompanyApplicants
      v-else-if="activeTab === 'applicants'"
      :company-applicants="companyApplicants"
      :company-drives="companyDrives"
      @review-applicant="viewApplicantDetails"
    />

    <CompanySettings
      v-else-if="activeTab === 'settings'"
    />
  </div>

  <!-- Global Applicant Review Modal -->
  <div v-if="activeReviewApplicant" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0">
        <div class="modal-header bg-light border-0">
          <h5 class="modal-title fw-bold">Review Applicant: {{ activeReviewApplicant.studentName }}</h5>
          <button type="button" class="btn-close" @click="activeReviewApplicant = null"></button>
        </div>
        <div class="modal-body p-4">
          <p><b>Name:</b> {{ activeReviewApplicant.studentName }}</p>
          <p><b>Branch:</b> {{ activeReviewApplicant.branch }}</p>
          <p><b>CGPA:</b> {{ activeReviewApplicant.cgpa }}</p>
          <p><b>Applied For:</b> {{ activeReviewApplicant.driveTitle }}</p>
          <p><b>Application Status:</b> <span :class="badgeClass(activeReviewApplicant.status)">{{
            activeReviewApplicant.status }}</span></p>

          <h6 class="fw-bold mb-3">Resume</h6>
          <iframe :src="`http://127.0.0.1:5000/api/company/resumes/${activeReviewApplicant.resumeUrl}`" width="100%"
            height="500" style="border:1px solid #ddd;border-radius:8px;"></iframe>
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
</template>