<script setup>
import { API_BASE_URL } from '../../config.js'
import { ref, watch } from "vue"

const props = defineProps({
  companyProfile: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['profileSaved'])

const token = localStorage.getItem("token")
const localProfile = ref({})

watch(() => props.companyProfile, (newVal) => {
  if (newVal) {
    localProfile.value = { ...newVal }
  }
}, { immediate: true, deep: true })

async function saveProfile() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/company/profile`, {
      method: "PUT",
      headers: {
        "Authorization": token,
        "Content-Type": "application/json"
      },
      body: JSON.stringify(localProfile.value)
    })
    const data = await res.json()
    if (!res.ok) {
      alert(data.message || "Failed to update profile")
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
    <!-- form the company profile -->
    <h3 class="fw-bold mb-4">Company Profile</h3>
    <div class="card shadow-sm border-0 bg-white p-4">
      <form @submit.prevent="saveProfile">
        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label">Company Name</label>
            <input type="text" class="form-control" v-model="localProfile.name" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Email</label>
            <input type="email" class="form-control" v-model="localProfile.email" disabled />
          </div>
          <div class="col-md-6">
            <label class="form-label">Phone Number</label>
            <input type="text" class="form-control" v-model="localProfile.phone" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Website</label>
            <input type="url" class="form-control" v-model="localProfile.website" required />
          </div>
          <div class="col-md-6">
            <label class="form-label">Industry</label>
            <input type="text" class="form-control" v-model="localProfile.industry" required />
          </div>
          <div class="col-12">
            <label class="form-label">Company Description</label>
            <textarea class="form-control" rows="4" v-model="localProfile.description" required></textarea>
          </div>
          <div class="col-12">
            <button type="submit" class="btn btn-primary">Save Changes</button>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>
