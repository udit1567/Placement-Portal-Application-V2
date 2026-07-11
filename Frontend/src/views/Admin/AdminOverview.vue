<script setup>
defineProps({
  stats: {
    type: Object,
    required: true
  },
  pendingCompanies: {
    type: Array,
    required: true
  },
  pendingDrives: {
    type: Array,
    required: true
  }
})

defineEmits(['updateCompanyStatus','updateDriveStatus','viewCompany','viewDrive'])
</script>

<template>
  <div>
    <div class="mb-4">
      <h1 class="fw-bold text-dark">Admin Dashboard</h1>
      <p class="text-muted">Welcome back, Administrator.</p>
    </div>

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

    <div class="row g-4">
      <div class="col-12">
        <div class="card shadow-sm border-0 bg-white">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">Company Registrations Pending Approval</strong>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table mb-0 align-middle">
                <thead>
                  <tr>
                    <th class="px-3">Sr.</th>
                    <th class="px-3">Company</th>
                    <th>Industry</th>
                    <th>Website</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="company,index in pendingCompanies" :key="company.id">
                    <td class="px-3"><strong>{{ index + 1 }}</strong></td>
                    <td class="px-3"><strong>{{ company.name }}</strong></td>
                    <td>{{ company.industry }}</td>
                    <td><a :href="company.website" target="_blank" class="text-decoration-none">{{ company.website }}</a></td>
                    <td>
                      <div class="d-flex gap-2">
                        <button class="btn btn-primary btn-sm" @click="$emit('viewCompany', company)">Review</button>
                        <button class="btn btn-success btn-sm" @click="$emit('updateCompanyStatus', company.id, 'Approved')">Approve</button>
                        <button class="btn btn-danger btn-sm" @click="$emit('updateCompanyStatus', company.id, 'Rejected')">Reject</button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="pendingCompanies.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">No pending company registrations.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="col-12">
        <div class="card shadow-sm border-0 bg-white">
          <div class="card-header bg-transparent border-bottom py-3">
            <strong class="text-dark">Placement Drive Approvals Pending</strong>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table mb-0 align-middle">
                <thead>
                  <tr>
                    <th class="px-3">Job Title</th>
                    <th>Company</th>
                    <th>Salary</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="drive in pendingDrives" :key="drive.id">
                    <td class="px-3"><strong>{{ drive.job_title }}</strong></td>
                    <td>{{ drive.company }}</td>
                    <td>{{ drive.package }}</td>
                    <td>
                      <div class="d-flex gap-2">
                        <button class="btn btn-primary btn-sm" @click="$emit('viewDrive', drive)">Review</button>
                        <button class="btn btn-success btn-sm" @click="$emit('updateDriveStatus', drive.id, 'Active')">Approve</button>
                        <button class="btn btn-danger btn-sm" @click="$emit('updateDriveStatus', drive.id, 'Rejected')">Reject</button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="pendingDrives.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">No pending placement drive requests.</td>
                  </tr>
                </tbody>
              </table>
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
