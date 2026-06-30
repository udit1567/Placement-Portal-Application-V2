<template>
  <aside class="sidebar" :class="{ collapsed: isSidebarCollapsed, 'mobile-show': !isSidebarCollapsed }">
    <div class="list-group list-group-flush w-100 border-0">
      <button 
        v-for="item in menuItems" 
        :key="item.id" 
        @click="activeTab = item.id" 
        class="sidebar-item" 
        :class="{ active: activeTab === item.id }"
        :title="isSidebarCollapsed ? item.name : ''"
      >
        <i :class="['bi', item.icon]"></i>
        <span class="sidebar-label" v-show="!isSidebarCollapsed">{{ item.name }}</span>
      </button>
    </div>
  </aside>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { isSidebarCollapsed, activeTab } from '@/services/uiState'

const router = useRouter()

const role = computed(() => {
  return router.currentRoute.value.meta.role || ''
})

const menuItems = computed(() => {
  const currentRole = role.value
  if (currentRole === 'student') {
    return [
      { id: "dashboard", name: "Overview", icon: "bi-grid-1x2" },
      { id: "profile", name: "My Profile", icon: "bi-person-circle" },
      { id: "drives", name: "Placement Drives", icon: "bi-briefcase" },
      { id: "applications", name: "My Applications", icon: "bi-file-earmark-check" },
      { id: "settings", name: "Settings", icon: "bi-gear" }
    ]
  } else if (currentRole === 'company') {
    return [
      { id: "dashboard", name: "Overview", icon: "bi-grid-1x2" },
      { id: "profile", name: "Company Profile", icon: "bi-building-gear" },
      { id: "drives", name: "Manage Drives", icon: "bi-calendar-range" },
      { id: "applicants", name: "Applicants", icon: "bi-person-badge" },
      { id: "settings", name: "Settings", icon: "bi-gear" }
    ]
  } else if (currentRole === 'admin') {
    return [
      { id: "dashboard", name: "Overview", icon: "bi-grid-1x2" },
      { id: "students", name: "Manage Students", icon: "bi-people" },
      { id: "companies", name: "Manage Companies", icon: "bi-building" },
      { id: "drives", name: "Placement Drives", icon: "bi-calendar-event" },
      { id: "applications", name: "Applications", icon: "bi-file-earmark-text" },
      { id: "reports", name: "Reports & Analytics", icon: "bi-bar-chart-line" },
      { id: "settings", name: "Settings", icon: "bi-gear" }
    ]
  }
  return []
})

watch(role, () => {
  activeTab.value = 'dashboard'
})
</script>
