<script setup>
import { computed } from "vue"
import { Bar, Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale,
  ArcElement
} from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement)

const props = defineProps({
  stats: {
    type: Object,
    required: true
  },
  reportsData: {
    type: Object,
    required: true
  }
})

const doughnutData = computed(() => {
  const placed = props.stats.placedStudentsCount || 0
  const total = props.stats.studentsCount || 0
  const unplaced = Math.max(0, total - placed)
  
  return {
    labels: ['Placed Students', 'Unplaced Students'],
    datasets: [
      {
        backgroundColor: ['#198754', '#e9ecef'],
        hoverBackgroundColor: ['#157347', '#dee2e6'],
        borderWidth: 0,
        data: [placed, unplaced]
      }
    ]
  }
})

const doughnutOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        usePointStyle: true,
        padding: 20
      }
    }
  },
  cutout: '70%'
}

const barData = computed(() => {
  const departments = props.reportsData.departments || []
  const labels = departments.map(d => d.branch)
  const placedData = departments.map(d => d.placed)
  const totalData = departments.map(d => d.students)
  
  return {
    labels,
    datasets: [
      {
        label: 'Placed Students',
        backgroundColor: '#0d6efd',
        borderRadius: 4,
        data: placedData
      },
      {
        label: 'Total Students',
        backgroundColor: '#6c757d',
        borderRadius: 4,
        data: totalData
      }
    ]
  }
})

const barOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        usePointStyle: true,
        padding: 20
      }
    }
  },
  scales: {
    y: {
      beginAtZero: true,
      ticks: {
        precision: 0
      }
    }
  }
}
</script>

<template>
  <div>
    <h3 class="fw-bold mb-4">Placement Analytics Reports</h3>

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

    <div class="row g-4 mb-4">
      <div class="col-md-5">
        <div class="card shadow-sm border-0 bg-white p-4 h-100">
          <h5 class="fw-bold text-dark mb-2 text-center">
            Overall Student Placement Rate
          </h5>
          
          <div class="display-3 fw-bold text-success text-center mb-3">
            {{ reportsData.overall?.placement_rate ?? 0 }}%
          </div>

          <div style="height: 250px; position: relative;">
            <Doughnut :data="doughnutData" :options="doughnutOptions" />
          </div>

          <p class="text-muted text-center mt-3 small">
            Percentage of students selected through portal placement drives.
          </p>
        </div>
      </div>

      <div class="col-md-7">
        <div class="card shadow-sm border-0 bg-white p-4 h-100">
          <h5 class="fw-bold text-dark mb-4 text-center">
            Placement Comparison by Department
          </h5>

          <div style="height: 250px; position: relative;">
            <Bar :data="barData" :options="barOptions" />
          </div>

          <div class="table-responsive mt-3">
            <table class="table table-sm table-borderless align-middle mb-0 text-center small">
              <thead>
                <tr class="text-secondary">
                  <th>Branch</th>
                  <th>Total</th>
                  <th>Placed</th>
                  <th>Rate</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="stat in reportsData.departments" :key="stat.branch">
                  <td><strong>{{ stat.branch }}</strong></td>
                  <td>{{ stat.students }}</td>
                  <td>{{ stat.placed }}</td>
                  <td><span class="badge bg-success-subtle text-success">{{ stat.placement_rate }}%</span></td>
                </tr>
              </tbody>
            </table>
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
