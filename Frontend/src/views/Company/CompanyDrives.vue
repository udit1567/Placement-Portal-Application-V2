<script setup>
import { ref } from "vue"

const props = defineProps({
  companyDrives: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['driveCreated', 'driveStatusChanged'])

const token = localStorage.getItem("token")

const driveForm = ref({
  job_title: "",
  job_description: "",
  eligible_branches: "",
  min_cgpa: "",
  package: "",
  location: "",
  deadline: ""
})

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

    emit('driveCreated')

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
    emit('driveStatusChanged')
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
  <div>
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
</template>
