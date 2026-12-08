<template>
  <nav class="navbar px-4">
    <div class="d-flex align-items-center">
      <button v-if="isDashboardRoute" @click="toggleSidebar" class="btn btn-link text-dark p-0 me-3 hamburger-btn">
        <i class="bi bi-list fs-3"></i>
      </button>
      <RouterLink to="/" class="logo">
        Placement Portal
      </RouterLink>
    </div>

    <div class="nav-links">
      <RouterLink v-if="!hasToken" to="/login" class="nav-link">
        Login
      </RouterLink>

      <button v-if="hasToken" class="nav-link logout-btn" @click="logout">
        Logout
      </button>
    </div>
  </nav>
</template>

<script setup>
import { API_BASE_URL } from '../config.js'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { computed } from 'vue'
import { isSidebarCollapsed } from '@/services/uiState'

const router = useRouter()
const route = useRoute()

const hasToken = computed(() => {
  const path = route.path
  return !!localStorage.getItem("token")
})

const isDashboardRoute = computed(() => {
  return !!router.currentRoute.value.meta.isDashboard
})

function toggleSidebar() {
  isSidebarCollapsed.value = !isSidebarCollapsed.value
}

async function logout() {
  const token = localStorage.getItem("token")
  const response = await fetch(`${API_BASE_URL}/api/logout`, {
    method: 'POST',
    headers: {
      Authorization: `${token}`
    }
  });

  localStorage.removeItem('token');
  localStorage.removeItem('role');
  localStorage.removeItem('email');
  alert('Logged out successfully!');
  router.push('/login')
}
</script>

<style scoped>
.navbar {
  height: 70px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 0 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  font-size: 1.4rem;
  font-weight: 700;
  color: var(--text-primary);
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 24px;
}

.nav-link {
  color: var(--text-secondary);
  font-weight: 500;
  transition: 0.2s;
}

.nav-link:hover {
  color: var(--primary);
}

.logout-btn {
  background: none;
  border: none;
  padding: 0;
  font-size: inherit;
}

.hamburger-btn {
  border: none;
  background: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hamburger-btn:hover {
  opacity: 0.7;
}
</style>