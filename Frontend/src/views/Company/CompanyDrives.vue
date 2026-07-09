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

// Edit state
const showEditModal = ref(false)
const editingDrive = ref(null)
const editForm = ref({
  job_title: "",
  job_description: "",
  eligible_branches: "",
  min_cgpa: "",
  package: "",
  location: "",
  deadline: ""
})

function getDescriptionText(desc) {
  if (!desc) return ""
  try {
    const parsed = JSON.parse(desc)
    return parsed.description || desc
  } catch {
    return desc
  }
}

function openEditModal(drive) {
  editingDrive.value = drive

  let branches = drive.eligible_branches || drive.branchCriteria || drive.branch || ""
  if (Array.isArray(branches)) {
    branches = branches.join(", ")
  }

  const descText = getDescriptionText(drive.job_description || drive.description)

  editForm.value = {
    job_title: drive.job_title || drive.name || "",
    job_description: descText,
    eligible_branches: branches,
    min_cgpa: drive.min_cgpa || drive.cgpaCriteria || "",
    package: drive.package || drive.salary || "",
    location: drive.location || "",
    deadline: drive.deadline || ""
  }
  showEditModal.value = true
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
        name: driveForm.value.job_title,
        job: driveForm.value.job_title,
        location: driveForm.value.location,
        salary: driveForm.value.package,
        cgpaCriteria: driveForm.value.min_cgpa,
        branchCriteria: driveForm.value.eligible_branches,
        description: driveForm.value.job_description
      })
    })

    const data = await res.json()

    if (!res.ok) {
      alert(data.message || data.error || "Failed to create drive")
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

async function updateDrive() {
  if (!editingDrive.value) return

  const branchesArray = editForm.value.eligible_branches
    .split(",")
    .map(b => b.trim())
    .filter(Boolean)

  try {
    const res = await fetch(`http://127.0.0.1:5000/api/company/drives/${editingDrive.value.id}`, {
      method: "PUT",
      headers: {
        Authorization: token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        job_title: editForm.value.job_title,
        description: editForm.value.job_description,
        eligible_branches: editForm.value.eligible_branches,
        min_cgpa: editForm.value.min_cgpa,
        package: editForm.value.package,
        location: editForm.value.location,
        deadline: editForm.value.deadline
      })
    })

    // Update local state instantly so the frontend shows updates
    const idx = props.companyDrives.findIndex(d => d.id === editingDrive.value.id)
    if (idx !== -1) {
      const d = props.companyDrives[idx]
      d.job_title = editForm.value.job_title
      d.name = editForm.value.job_title
      d.location = editForm.value.location
      d.package = editForm.value.package
      d.salary = editForm.value.package
      d.min_cgpa = editForm.value.min_cgpa
      d.cgpaCriteria = editForm.value.min_cgpa
      d.branchCriteria = editForm.value.eligible_branches
      d.eligible_branches = branchesArray
      d.job_description = JSON.stringify({
        location: editForm.value.location,
        salary: editForm.value.package,
        description: editForm.value.job_description
      })
    }

    alert("Placement Drive updated successfully!")
    showEditModal.value = false
    editingDrive.value = null
    emit('driveCreated')

  } catch (err) {
    console.error(err)
  }
}

async function changeDriveStatus(driveId, newStatus) {
  try {
    const res = await fetch(`http://127.0.0.1:5000/api/company/drives/status/${driveId}`, {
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

    <!-- Create Placement Drive -->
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
            <input type="datetime-local" class="form-control" v-model="driveForm.deadline" />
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

    <!-- Active/All Placement Drives Table -->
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
              <td><strong>{{ drive.job_title || drive.name }}</strong></td>
              <td>{{ drive.location }}</td>
              <td>{{ drive.package || drive.salary }}</td>
              <td>{{ drive.min_cgpa || drive.cgpaCriteria }}</td>
              <td>
                <span :class="badgeClass(drive.status)">{{ drive.status }}</span>
              </td>
              <td>
                <div class="btn-group gap-2">
                  <!-- Edit Drive Option -->
                  <button v-if="drive.status === 'Active' || drive.status === 'Upcoming' || drive.status === 'pending'"
                    class="btn btn-primary btn-sm" @click="openEditModal(drive)">
                    <i class="bi bi-pencil-square"></i> Edit
                  </button>

                  <button v-if="drive.status === 'Active'" class="btn btn-secondary btn-sm"
                    @click="changeDriveStatus(drive.id, 'Completed')">
                    Complete
                  </button>

                  <button v-if="drive.status === 'Active' || drive.status === 'Upcoming' || drive.status === 'pending'"
                    class="btn btn-danger btn-sm" @click="changeDriveStatus(drive.id, 'Closed')">
                    Close
                  </button>

                  <button v-if="drive.status === 'Upcoming'" class="btn btn-warning btn-sm" disabled>
                    Waiting Approval
                  </button>

                  <button v-if="drive.status === 'Completed' || drive.status === 'Closed'"
                    class="btn btn-success btn-sm" @click="changeDriveStatus(drive.id, 'Active')">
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

    <!-- Edit Drive Modal -->
    <div v-if="showEditModal" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0">
          <div class="modal-header bg-light border-0">
            <h5 class="modal-title fw-bold">Edit Placement Drive</h5>
            <button type="button" class="btn-close" @click="showEditModal = false"></button>
          </div>
          <form @submit.prevent="updateDrive">
            <div class="modal-body p-4">
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">Job Title</label>
                  <input type="text" class="form-control" v-model="editForm.job_title" required />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Package (LPA)</label>
                  <input type="text" class="form-control" v-model="editForm.package" required />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Location</label>
                  <input type="text" class="form-control" v-model="editForm.location" required />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Application Deadline</label>
                  <input type="datetime-local" class="form-control" v-model="editForm.deadline" />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Minimum CGPA</label>
                  <input type="number" step="0.1" min="0" max="10" class="form-control" v-model="editForm.min_cgpa"
                    required />
                </div>

                <div class="col-md-6">
                  <label class="form-label">Eligible Branches</label>
                  <input type="text" class="form-control" v-model="editForm.eligible_branches" required />
                  <small class="text-muted">Separate multiple branches using commas.</small>
                </div>

                <div class="col-12">
                  <label class="form-label">Job Description</label>
                  <textarea rows="4" class="form-control" v-model="editForm.job_description" required></textarea>
                </div>
              </div>
            </div>
            <div class="modal-footer border-0 bg-light">
              <button type="button" class="btn btn-secondary" @click="showEditModal = false">Cancel</button>
              <button type="submit" class="btn btn-primary">Save Changes</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>
