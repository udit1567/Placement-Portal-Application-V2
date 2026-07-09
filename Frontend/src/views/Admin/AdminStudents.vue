<script setup>
import { ref, computed } from "vue"

const props = defineProps({
  students: {
    type: Array,
    required: true
  }
})

const emit = defineEmits(['updateStudentStatus', 'viewStudent'])

const studentSearch = ref("")
const filteredStudents = computed(() => {
  return props.students.filter(s => {
    const query = studentSearch.value.toLowerCase()
    return s.name.toLowerCase().includes(query) || s.branch.toLowerCase().includes(query)
  })
})
</script>

<template>
  <div>
    <h3 class="fw-bold mb-4">Manage Students</h3>

    <div class="card shadow-sm border-0 bg-white p-4">
      <div class="mb-4">
        <input type="text" class="form-control" placeholder="Search by student name or branch..."
          v-model="studentSearch" />
      </div>
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Student Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in filteredStudents" :key="s.id">
              <td><strong>{{ s.name }}</strong></td>
              <td>{{ s.branch }}</td>
              <td>{{ s.cgpa }}</td>

              <td>
                <span :class="s.status === 'Active' ? 'badge bg-success' : 'badge bg-danger'">
                  {{ s.status }}
                </span>
              </td>

              <td>
                <div class="d-flex gap-2">
                  <button class="btn btn-primary btn-sm" @click="emit('viewStudent', s)">
                    Review
                  </button>
                  <button class="btn btn-sm" :class="s.status === 'Active'
                    ? 'btn-danger'
                    : 'btn-success'" @click="emit('updateStudentStatus', s.id, s.status === 'Active' ? 'Blocked' : 'Active')">
                    {{ s.status === 'Active' ? 'Block' : 'Unblock' }}
                  </button>
                </div>
              </td>
            </tr>

            <tr v-if="filteredStudents.length === 0">
              <td colspan="5" class="text-center py-4 text-muted">
                No students found matching your query.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
