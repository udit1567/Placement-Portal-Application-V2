<script setup>
import { API_BASE_URL } from '../../config.js'
import { ref, computed } from "vue"

const props = defineProps({
  companyApplicants: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['reviewApplicant', 'interviewScheduled'])

const token = localStorage.getItem("token")

const shortlistedApplicants = computed(() => {
  return props.companyApplicants.filter(app => app.status === "Shortlisted" || app.status === "Interview Scheduled")
})

const showScheduleModal = ref(false)
const selectedApplicant = ref(null)
const scheduleForm = ref({
  date: "",
  time: "",
  type: "Technical"
})

function openScheduleModal(app) {
  selectedApplicant.value = app
  scheduleForm.value = {
    date: "",
    time: "",
    type: "Technical"
  }
  showScheduleModal.value = true
}

async function saveInterview() {
  if (!selectedApplicant.value) return
  
  const formattedDateTime = `${scheduleForm.value.date} ${scheduleForm.value.time}:00`

  try {
    const res = await fetch(`${API_BASE_URL}/api/company/interviews/${selectedApplicant.value.id}`, {
      method: "POST",
      headers: {
        Authorization: token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        interview_date: formattedDateTime,
        interview_type: scheduleForm.value.type
      })
    })

    if (!res.ok) {
      const data = await res.json()
      alert(data.message || data.error || "Failed to schedule interview.")
      return
    }

    alert(`Interview scheduled successfully for ${selectedApplicant.value.studentName}!`)
    showScheduleModal.value = false
    selectedApplicant.value = null
    emit('interviewScheduled')

  } catch (err) {
    console.error("Failed to save interview to backend:", err)
    alert("Error communicating with backend.")
    showScheduleModal.value = false
    selectedApplicant.value = null
  }
}

function getInterviewDetails(app) {

  if (app.interview_date || app.interviewDate) {
    const dateStr = app.interview_date || app.interviewDate
    const typeStr = app.interview_type || app.interviewType || "Technical"
    return `${typeStr} Interview on ${dateStr}`
  }
  return null
}

function badgeClass(status) {
  switch (status) {
    case "Selected":
      return "badge bg-success-subtle text-success border border-success-subtle rounded-pill px-3 py-1.5"
    case "Shortlisted":
      return "badge bg-info-subtle text-info border border-info-subtle rounded-pill px-3 py-1.5"
    case "Interview Scheduled":
      return "badge bg-info-subtle text-info border border-info-subtle rounded-pill px-3 py-1.5"
    case "Applied":
      return "badge bg-primary-subtle text-primary border border-primary-subtle rounded-pill px-3 py-1.5"
    case "Rejected":
      return "badge bg-danger-subtle text-danger border border-danger-subtle rounded-pill px-3 py-1.5"
    default:
      return "badge bg-light text-dark"
  }
}
</script>

<template>
  <div>
    <!-- table to schedule and see the applcant who are shortlisted and interview need to be assigned -->
    <h3 class="fw-bold mb-4">Interview Scheduling</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Student Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Drive Applied</th>
              <th>Interview Status / Schedule</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in shortlistedApplicants" :key="app.id">
              <td><strong>{{ app.studentName }}</strong></td>
              <td>{{ app.branch }}</td>
              <td>{{ app.cgpa }}</td>
              <td>{{ app.driveTitle }}</td>
              <td>
                <span :class="badgeClass(app.status)">{{ app.status }}</span>
                <div v-if="getInterviewDetails(app)" class="text-secondary small mt-1">
                  {{ getInterviewDetails(app) }}
                </div>
              </td>
              <td>
                <div class="btn-group gap-2">
                  <button class="btn btn-primary btn-sm" @click="openScheduleModal(app)">
                    <i class="bi me-1"></i> Schedule
                  </button>
                   <button class="btn btn-success btn-sm" @click="emit('reviewApplicant', app)">
                    <i class="bi me-1"></i> Process / Decision
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="shortlistedApplicants.length === 0">
              <td colspan="6" class="text-center py-4 text-muted">No shortlisted candidates to interview.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <!-- Popup model to schedule interview -->
    <div v-if="showScheduleModal" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5)">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0">
          <div class="modal-header bg-light border-0">
            <h5 class="modal-title fw-bold">Schedule Interview for {{ selectedApplicant?.studentName }}</h5>
            <button type="button" class="btn-close" @click="showScheduleModal = false"></button>
          </div>
          <form @submit.prevent="saveInterview">
            <div class="modal-body p-4">
              <div class="mb-3">
                <label class="form-label">Interview Date</label>
                <input type="date" class="form-control" v-model="scheduleForm.date" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Interview Time</label>
                <input type="time" class="form-control" v-model="scheduleForm.time" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Interview Type</label>
                <select class="form-select" v-model="scheduleForm.type">
                  <option value="Technical">Technical Round</option>
                  <option value="HR">HR Round</option>
                  <option value="Managerial">Managerial Round</option>
                  <option value="System Design">System Design Round</option>
                </select>
              </div>
            </div>
            <div class="modal-footer border-0 bg-light">
              <button type="button" class="btn btn-secondary" @click="showScheduleModal = false">Cancel</button>
              <button type="submit" class="btn btn-success">Save Interview</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>
