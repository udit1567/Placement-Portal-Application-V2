<script setup>
import { ref } from "vue"

const settingsForm = ref({
  currentPassword: "",
  newPassword: "",
  confirmPassword: ""
})

function changePassword() {
  if (settingsForm.value.newPassword !== settingsForm.value.confirmPassword) {
    alert("New passwords do not match!")
    return
  }
  alert("Password updated successfully!")
  settingsForm.value = {
    currentPassword: "",
    newPassword: "",
    confirmPassword: ""
  }
}
</script>

<template>
  <div>
    <h3 class="fw-bold mb-4">Security Settings</h3>

    <div class="card shadow-sm border-0 bg-white p-4" style="max-width: 500px;">
      <form @submit.prevent="changePassword">
        <div class="mb-3">
          <label class="form-label">Current Password</label>
          <input type="password" class="form-control" v-model="settingsForm.currentPassword" required />
        </div>
        <div class="mb-3">
          <label class="form-label">New Password</label>
          <input type="password" class="form-control" v-model="settingsForm.newPassword" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Confirm New Password</label>
          <input type="password" class="form-control" v-model="settingsForm.confirmPassword" required />
        </div>
        <button type="submit" class="btn btn-primary">Update Password</button>
      </form>
    </div>
  </div>
</template>
