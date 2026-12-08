<script setup>
import { API_BASE_URL } from '../../config.js'
import { ref, computed, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

import StudentOverview from "./StudentOverview.vue"
import StudentProfile from "./StudentProfile.vue"
import StudentDrives from "./StudentDrives.vue"
import StudentApplications from "./StudentApplications.vue"

const token = localStorage.getItem("token")

const studentProfile = ref({})
const approvedCompanies = ref(0)
const myApplications = ref([])
const drivesList = ref([])

const selectedCount = computed(() => {
  return myApplications.value.filter(app => app.status === "Selected").length
})

const upcomingDrivesCount = computed(() => {
  return drivesList.value.filter(d => d.status === "Active").length
})

async function loadData() {
  try {
    const profileRes = await fetch(
      `${API_BASE_URL}/api/student/profile`,
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (profileRes.ok) {
      const data = await profileRes.json()
      studentProfile.value = data.student
    }

    const appsRes = await fetch(
      `${API_BASE_URL}/api/student/applications`,
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (appsRes.ok) {
      const data = await appsRes.json()
      myApplications.value = data.applications || []
    }
    const res = await fetch(
      `${API_BASE_URL}/api/student/companies`,
      {
        headers: {
          Authorization: token
        }
      }
    )

    if (res.ok) {
      const data = await res.json()
      approvedCompanies.value = data.total_companies
      console.log(approvedCompanies.value)
    }
    const drivesRes = await fetch(`${API_BASE_URL}/api/student/drives`, {
      headers: { Authorization: token }
    })

    if (drivesRes.ok) {
      const data = await drivesRes.json()
      drivesList.value = data.drives || []
    }

  } catch (err) {
    console.error(err)
  }
}

onMounted(async () => {
  await loadData()
})
</script>

<template>
  <div class="container-fluid py-4">
    <StudentOverview v-if="activeTab === 'dashboard'" 
      :student-profile="studentProfile"
      :approved-companies="approvedCompanies"
      :my-applications="myApplications" 
      :selected-count="selectedCount"
      :upcoming-drives-count="upcomingDrivesCount" 
      @applied="loadData" />

    <StudentProfile v-else-if="activeTab === 'profile'"
      :student-profile="studentProfile" 
      @profile-saved="loadData" />

    <StudentDrives v-else-if="activeTab === 'drives'" 
      :drives-list="drivesList" 
      :student-profile="studentProfile"
      :my-applications="myApplications"
      @applied="loadData" />

    <StudentApplications v-else-if="activeTab === 'applications'" 
      :my-applications="myApplications" />
  </div>
</template>