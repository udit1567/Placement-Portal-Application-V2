<script setup>
import { ref, computed, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

// Import subcomponents
import StudentOverview from "./StudentOverview.vue"
import StudentProfile from "./StudentProfile.vue"
import StudentDrives from "./StudentDrives.vue"
import StudentApplications from "./StudentApplications.vue"

const token = localStorage.getItem("token")

const studentProfile = ref({})
const approvedCompanies = ref([])
const myApplications = ref([])
const drivesList = ref([])

const selectedCount = computed(() => {
  return myApplications.value.filter(app => app.status === "Selected").length
})

const upcomingDrivesCount = computed(() => {
  return drivesList.value.filter(d => d.status === "Upcoming" || d.status === "Active").length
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
    }

    const appsRes = await fetch(
      "http://127.0.0.1:5000/api/student/applications",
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
  } catch (err) {
    console.error(err)
  }
}

async function loadDrives() {
  try {
    const drivesRes = await fetch("http://127.0.0.1:5000/api/student/drives", {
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

async function refreshAll() {
  await loadData()
  await loadDrives()
}

onMounted(async () => {
  await refreshAll()
})
</script>

<template>
  <div class="container-fluid py-4">
    <StudentOverview
      v-if="activeTab === 'dashboard'"
      :student-profile="studentProfile"
      :approved-companies="approvedCompanies"
      :my-applications="myApplications"
      :selected-count="selectedCount"
      :upcoming-drives-count="upcomingDrivesCount"
      @applied="refreshAll"
    />

    <StudentProfile
      v-else-if="activeTab === 'profile'"
      :student-profile="studentProfile"
      @profile-saved="loadData"
    />

    <StudentDrives
      v-else-if="activeTab === 'drives'"
      :drives-list="drivesList"
      :student-profile="studentProfile"
      :my-applications="myApplications"
      @applied="refreshAll"
    />

    <StudentApplications
      v-else-if="activeTab === 'applications'"
      :my-applications="myApplications"
    />
  </div>
</template>