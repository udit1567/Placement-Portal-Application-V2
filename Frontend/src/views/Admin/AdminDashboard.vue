<script setup>
import { ref, onMounted } from "vue"
import { activeTab } from "@/services/uiState"

// Import subcomponents
import AdminOverview from "./AdminOverview.vue"
import AdminStudents from "./AdminStudents.vue"
import AdminCompanies from "./AdminCompanies.vue"
import AdminDrives from "./AdminDrives.vue"
import AdminApplications from "./AdminApplications.vue"
import AdminReports from "./AdminReports.vue"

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
  overall: { placement_rate: 0 },
  departments: []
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
    <AdminOverview
      v-if="activeTab === 'dashboard'"
      :stats="stats"
      :pending-companies="pendingCompanies"
      :pending-drives="pendingDrives"
      @update-company-status="updateCompanyStatus"
      @update-drive-status="updateDriveStatus"
    />

    <AdminStudents
      v-else-if="activeTab === 'students'"
      :students="students"
      @update-student-status="updateStudentStatus"
    />

    <AdminCompanies
      v-else-if="activeTab === 'companies'"
      :companies="companies"
      @update-company-status="updateCompanyStatus"
    />

    <AdminDrives
      v-else-if="activeTab === 'drives'"
      :drives="drives"
      @update-drive-status="updateDriveStatus"
    />

    <AdminApplications
      v-else-if="activeTab === 'applications'"
      :applications="applications"
    />

    <AdminReports
      v-else-if="activeTab === 'reports'"
      :stats="stats"
      :reports-data="reportsData"
    />

    <AdminSettings
      v-else-if="activeTab === 'settings'"
    />
  </div>
</template>