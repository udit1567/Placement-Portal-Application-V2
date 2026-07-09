<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  companies: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['updateCompanyStatus', 'viewCompany'])

const companySearch = ref("")
const filteredCompanies = computed(() => {
  return props.companies.filter(c => {
    const query = companySearch.value.toLowerCase()
    return c.name.toLowerCase().includes(query) || c.industry.toLowerCase().includes(query)
  })
})
</script>

<template>
  <div>
    <h3 class="fw-bold mb-4">Manage Companies</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="mb-4">
        <input type="text" class="form-control" placeholder="Search by company name or industry..."
          v-model="companySearch" />
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Company Name</th>
              <th>Industry</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in filteredCompanies" :key="c.id">
              <td><strong>{{ c.name }}</strong></td>
              <td>{{ c.industry }}</td>

              <td>
                <span :class="{
                  'badge bg-success': c.status === 'Approved',
                  'badge bg-warning text-dark': c.status === 'Pending',
                  'badge bg-danger': c.status === 'Blocked' || c.status === 'Rejected'
                }">
                  {{ c.status }}
                </span>
              </td>

              <td>
                <div class="d-flex gap-2">
                  <button class="btn btn-primary btn-sm" @click="emit('viewCompany', c)">
                    Review
                  </button>
                  <button class="btn btn-sm" :class="c.status === 'Approved'
                    ? 'btn-danger'
                    : 'btn-success'" @click="emit('updateCompanyStatus', c.id, c.status === 'Approved' ? 'Blocked' : 'Approved')">
                    {{ c.status === 'Approved' ? 'Block' : 'Approve' }}
                  </button>
                </div>
              </td>
            </tr>

            <tr v-if="filteredCompanies.length === 0">
              <td colspan="4" class="text-center py-4 text-muted">
                No companies found matching your query.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
