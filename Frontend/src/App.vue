<script setup>
import { computed, onMounted } from 'vue'
import { useRouter, RouterView } from 'vue-router'
import Navbar from './components/Navbar.vue'
import Sidebar from './components/Sidebar.vue'
import { isSidebarCollapsed } from './services/uiState'

const router = useRouter()

const isDashboardRoute = computed(() => {
  return !!router.currentRoute.value.meta.isDashboard
})

onMounted(() => {
  if (typeof window !== 'undefined') {
    isSidebarCollapsed.value = window.innerWidth <= 768
  }
})
</script>

<template>
  <div class="app-layout">
    <Navbar />
    <div class="app-body">
      <Sidebar v-if="isDashboardRoute" />
      <main class="main-content" :class="{ 'has-sidebar': isDashboardRoute, 'sidebar-collapsed': isSidebarCollapsed }">
        <RouterView />
      </main>
    </div>

    <footer class="footer" v-if="!isDashboardRoute">
      <div class="links">
        <a>Browse Jobs</a> |
        <a>Companies</a> |
        <a>Salary Insights</a> |
        <a>Career Advice</a>
      </div>

      <p>© 2026 Placement Portal</p>
    </footer>
  </div>
</template>

<style scoped>
.app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-body {
  display: flex;
  flex: 1;
  position: relative;
}

.main-content {
  flex: 1;
  padding: 5px;
}

.footer {
  text-align: center;
  padding: 20px;
  background: var(--surface);
  border-top: 1px solid var(--border);
}
</style>