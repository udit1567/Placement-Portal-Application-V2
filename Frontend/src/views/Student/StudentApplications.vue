<script setup>
import { ref, onBeforeUnmount } from "vue"

defineProps({
  myApplications: {
    type: Array,
    required: true
  }
})

const token = localStorage.getItem("token")
const isExporting = ref(false)
const exportMessage = ref(null)
const downloadReady = ref(false)

let pollInterval = null

async function exportApplications() {
  isExporting.value = true
  exportMessage.value = null
  downloadReady.value = false

  if (pollInterval) {
    clearInterval(pollInterval)
    pollInterval = null
  }

  try {
    const res = await fetch(
      "http://127.0.0.1:5000/api/student/export/applications",
      {
        method: "GET",
        headers: {
          Authorization: token
        }
      }
    )

    const data = await res.json()

    if (!res.ok) {
      alert(data.message || "Failed to start export.")
      isExporting.value = false
      return
    }

    startPolling(data.task_id)

  } catch (err) {
    console.error("Export error:", err)
    alert("An error occurred while exporting.")
    isExporting.value = false
  }
}

function startPolling(taskId) {

  const startTime = Date.now()

  pollInterval = setInterval(async () => {

    // Timeout after 30 seconds
    if (Date.now() - startTime > 30000) {
      clearInterval(pollInterval)
      pollInterval = null

      isExporting.value = false

      exportMessage.value =
        "Export timed out. Please try again."

      return
    }

    try {

      const res = await fetch(
        `http://127.0.0.1:5000/api/student/applications/reports/status/${taskId}`,
        {
          method: "GET",
          headers: {
            Authorization: token
          }
        }
      )

      const data = await res.json()

      if (data.state === "SUCCESS") {

        clearInterval(pollInterval)
        pollInterval = null

        isExporting.value = false

        downloadReady.value = true

        exportMessage.value =
          "CSV generated successfully. Click below to download."

      }

      else if (data.state === "FAILURE") {

        clearInterval(pollInterval)
        pollInterval = null

        isExporting.value = false

        exportMessage.value =
          "Failed to generate CSV."

      }

    } catch (err) {
      console.error("Polling error:", err)
    }

  }, 2000)
}

async function downloadCSV() {

  try {

    const response = await fetch(
      "http://127.0.0.1:5000/api/student/applications/reports/download",
      {
        method: "GET",
        headers: {
          Authorization: token
        }
      }
    )

    if (!response.ok) {
      throw new Error("Failed to download CSV")
    }

    const blob = await response.blob()

    const url = window.URL.createObjectURL(blob)

    const a = document.createElement("a")
    a.href = url
    a.download = "applications.csv"

    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)

    window.URL.revokeObjectURL(url)

  } catch (err) {
    console.error("Download error:", err)
    alert("Failed to download CSV.")
  }
}

onBeforeUnmount(() => {
  if (pollInterval) {
    clearInterval(pollInterval)
  }
})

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
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h3 class="fw-bold mb-0">My Applications</h3>

      <button
        class="btn btn-outline-primary d-flex align-items-center gap-2"
        @click="exportApplications"
        :disabled="isExporting"
      >
        <span
          v-if="isExporting"
          class="spinner-border spinner-border-sm"
          role="status"
          aria-hidden="true"
        ></span>

        <i
          v-else
          class="bi bi-file-earmark-arrow-down"
        ></i>

        {{ isExporting ? "Exporting..." : "Export Applications (CSV)" }}
      </button>
    </div>

    <!-- Export Progress -->
    <div
      v-if="isExporting"
      class="alert alert-info shadow-sm mb-4"
    >
      <div class="d-flex align-items-center gap-3">
        <span
          class="spinner-border spinner-border-sm text-primary"
        ></span>

        <div>
          <strong>Export in progress...</strong>
          <span class="ms-2">
            We are generating your application history CSV file.
          </span>
        </div>
      </div>
    </div>

    <!-- Export Complete -->
    <div
      v-if="exportMessage"
      class="alert alert-success alert-dismissible fade show shadow-sm mb-4"
    >
      <div class="d-flex align-items-center justify-content-between">

        <div>
          <i class="bi bi-check-circle-fill me-2"></i>
          {{ exportMessage }}
        </div>

        <button
          v-if="downloadReady"
          @click="downloadCSV"
          class="btn btn-success btn-sm ms-3 d-flex align-items-center gap-1"
        >
          <i class="bi bi-download"></i>
          Download CSV
        </button>

      </div>

      <button
        type="button"
        class="btn-close"
        @click="exportMessage = null"
      ></button>
    </div>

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

            <tr
              v-for="(app, index) in myApplications"
              :key="app.id"
            >
              <td>{{ index + 1 }}</td>
              <td><strong>{{ app.jobTitle }}</strong></td>
              <td>{{ app.company }}</td>
              <td>{{ app.appliedDate }}</td>
              <td>
                <span :class="badgeClass(app.status)">
                  {{ app.status }}
                </span>
              </td>
            </tr>

            <tr v-if="myApplications.length === 0">
              <td
                colspan="5"
                class="text-center py-4 text-muted"
              >
                You have not applied to any drives yet.
              </td>
            </tr>

          </tbody>

        </table>
      </div>
    </div>
  </div>
</template>