<script setup>
import { ref, watch } from "vue"

const props = defineProps({
  studentProfile: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['profileSaved'])

const token = localStorage.getItem("token")

const profileForm = ref({
  name: "",
  email: "",
  phone: "",
  branch: "",
  cgpa: 0,
  graduationYear: 2026,
  resumeName: "",
  resumeFile: null
})

function syncProfile() {
  if (props.studentProfile) {
    profileForm.value = {
      name: props.studentProfile.name || "",
      email: props.studentProfile.email || "",
      phone: props.studentProfile.phone || "",
      branch: props.studentProfile.branch || "",
      cgpa: props.studentProfile.cgpa || 0,
      graduationYear: props.studentProfile.graduationYear || 2026,
      resumeName: props.studentProfile.resumeName || "",
      resumeFile: null
    }
  }
}

watch(() => props.studentProfile, syncProfile, { immediate: true, deep: true })

function uploadResume(event) {
  const file = event.target.files[0]
  if (file) {
    profileForm.value.resumeFile = file
    profileForm.value.resumeName = file.name
  }
}

async function saveProfile() {
  try {
    const formData = new FormData()
    formData.append("name", profileForm.value.name)
    formData.append("phone", profileForm.value.phone)
    formData.append("branch", profileForm.value.branch)
    formData.append("cgpa", profileForm.value.cgpa)
    formData.append("graduationYear", profileForm.value.graduationYear)
    if (profileForm.value.resumeFile) {
      formData.append("resume", profileForm.value.resumeFile)
    }

    const res = await fetch("http://127.0.0.1:5000/api/student/profile", {
      method: "PUT",
      headers: { "Authorization": token },
      body: formData
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Profile update failed")
      return
    }
    alert("Profile Updated Successfully!")
    emit('profileSaved')
  } catch (err) {
    console.error(err)
  }
}
</script>

<template>
  <div>
    <h3 class="fw-bold mb-4">My Profile</h3>
    <div class="card shadow-sm border-0 bg-white p-4">
      <form @submit.prevent="saveProfile">
        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label">Full Name</label>
            <input type="text" class="form-control" v-model="profileForm.name" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Email</label>
            <input type="email" class="form-control" v-model="profileForm.email" disabled />
          </div>
          <div class="col-md-6">
            <label class="form-label">Phone Number</label>
            <input type="text" class="form-control" v-model="profileForm.phone" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Branch</label>
            <input type="text" class="form-control" v-model="profileForm.branch" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">CGPA</label>
            <input type="number" step="0.01" min="0" max="10" class="form-control" v-model="profileForm.cgpa"
              required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Graduation Year</label>
            <input type="number" class="form-control" v-model="profileForm.graduationYear" required />
          </div>
          <div class="col-12">
            <label class="form-label">Upload Resume (PDF)</label>
            <div class="input-group">
              <input type="file" class="form-control" accept=".pdf" @change="uploadResume" />
            </div>
            <div v-if="profileForm.resumeName" class="form-text text-success">
              Current Resume: {{ profileForm.resumeName }}
            </div>
          </div>
          <div class="col-12">
            <button type="submit" class="btn btn-primary">Save Changes</button>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>
