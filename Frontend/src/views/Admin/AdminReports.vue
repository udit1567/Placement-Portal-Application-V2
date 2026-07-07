<script setup>
defineProps({
  stats: {
    type: Object,
    required: true
  },
  reportsData: {
    type: Object,
    required: true
  }
})
</script>

<template>
  <div>
    <div class="row g-4 mb-4">
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ stats.studentsCount }}</h2>
          <span class="text-muted">Total Students</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ stats.companiesCount }}</h2>
          <span class="text-muted">Total Companies</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ stats.activeDrivesCount }}</h2>
          <span class="text-muted">Active Drives</span>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card stat-card shadow-sm border-0 bg-white">
          <h2 class="fw-bold text-dark">{{ stats.placedStudentsCount }}</h2>
          <span class="text-muted">Placed Students</span>
        </div>
      </div>
    </div>
    <h3 class="fw-bold mb-4">Placement Analytics Reports</h3>

    <div class="row g-4 mb-4">
      <div class="col-md-6">
        <div class="card shadow-sm border-0 bg-white p-4 text-center">
          <h5 class="fw-bold text-dark mb-2">
            Overall Student Placement Rate
          </h5>

          <div class="display-3 fw-bold text-success">
            {{ reportsData.overall?.placement_rate ?? 0 }}%
          </div>

          <p class="text-muted mt-2">
            Percentage of students selected through portal drives.
          </p>
        </div>
      </div>

      <div class="col-md-6">
        <div class="card shadow-sm border-0 bg-white p-4">
          <h5 class="fw-bold text-dark mb-4 text-center">
            Placement Progress by Department
          </h5>

          <div v-for="stat in reportsData.departments" :key="stat.branch" class="mb-3">
            <div class="d-flex justify-content-between mb-1">
              <small class="fw-bold text-secondary">
                {{ stat.branch }}
              </small>

              <small class="text-muted">
                {{ stat.placed }} / {{ stat.students }}
                Placed ({{ stat.placement_rate }}%)
              </small>
            </div>

            <div class="progress" style="height:10px;">
              <div class="progress-bar bg-primary" role="progressbar" :style="{ width: stat.placement_rate + '%' }">
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.stat-card {
  padding: 24px;
  border-radius: 12px;
  text-align: center;
}

.stat-card h2 {
  margin-bottom: 6px;
  font-size: 2.2rem;
}
</style>
