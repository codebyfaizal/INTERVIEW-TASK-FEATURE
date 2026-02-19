<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { useTaskStore } from '@/stores/tasks';
import CreateTaskModal from '@/components/CreateTaskModal.vue';

const router = useRouter();
const authStore = useAuthStore();
const taskStore = useTaskStore();

const isModalOpen = ref(false);

onMounted(async () => {
  await taskStore.fetchTasks();
  await taskStore.fetchUsers();
});

const handleLogout = () => {
  authStore.logout();
  router.push('/login');
};

const getStatusClass = (status: number) => {
  const classes: Record<number, string> = {
    0: 'status-pending',
    1: 'status-progress',
    2: 'status-completed',
    3: 'status-cancelled',
  };
  return classes[status] || '';
};
</script>

<template>
  <div class="dashboard">
    <header class="dashboard-header">
      <h1>Task Dashboard</h1>
      <div class="header-actions">
        <button class="btn-primary" @click="isModalOpen = true">
          + Create Task
        </button>
        <button class="btn-secondary" @click="handleLogout">
          Logout
        </button>
      </div>
    </header>

    <main class="dashboard-content">
      <!-- Loading State -->
      <div v-if="taskStore.loading" class="loading">
        Loading tasks...
      </div>

      <!-- Error State -->
      <div v-else-if="taskStore.error" class="error-message">
        {{ taskStore.error }}
      </div>

      <!-- Empty State -->
      <div v-else-if="taskStore.tasks.length === 0" class="empty-state">
        <p>No tasks yet. Create your first task!</p>
        <button class="btn-primary" @click="isModalOpen = true">
          Create Task
        </button>
      </div>

      <!-- Task List -->
      <div v-else class="task-list">
        <div
          v-for="task in taskStore.tasks"
          :key="task.id"
          class="task-card"
        >
          <div class="task-header">
            <h3>{{ task.task_name }}</h3>
            <span :class="['status-badge', getStatusClass(task.status)]">
              {{ task.status_display }}
            </span>
          </div>

          <p v-if="task.task_description" class="task-description">
            {{ task.task_description }}
          </p>

          <div class="task-meta">
            <div class="meta-item">
              <strong>Assignees:</strong>
              <span v-if="task.assignees.length">
                {{ task.assignees.map(a => a.assignee_details.first_name).join(', ') }}
              </span>
              <span v-else class="muted">None</span>
            </div>

            <div class="meta-item">
              <strong>Due:</strong>
              {{ new Date(task.expected_completion_date).toLocaleDateString() }}
            </div>

            <div class="meta-item">
              <strong>Linked Document:</strong>
              <span v-if="task.linked_document" class="document-link">
                {{ task.linked_document.document_number }}
                ({{ task.linked_document.document_type_display }})
              </span>
              <span v-else class="muted">None</span>
            </div>
          </div>

          <div class="task-footer">
            <span class="created-by">
              Created by {{ task.assignor_details.first_name }}
            </span>
            <span class="created-at">
              {{ new Date(task.created_at).toLocaleDateString() }}
            </span>
          </div>
        </div>
      </div>
    </main>

    <!-- Create Task Modal -->
    <CreateTaskModal
      :is-open="isModalOpen"
      :users="taskStore.users"
      @close="isModalOpen = false"
      @created="taskStore.fetchTasks()"
    />
  </div>
</template>

<style scoped>
.dashboard {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

h1 {
  margin: 0;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.btn-primary {
  padding: 10px 20px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-primary:hover {
  background: #0056b3;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
}

.btn-secondary:hover {
  background: #eee;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

.error-message {
  background: #fee;
  color: #c00;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.empty-state p {
  color: #666;
  margin-bottom: 20px;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.task-header h3 {
  margin: 0;
  font-size: 16px;
  color: #333;
}

.status-badge {
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-pending {
  background: #fff3cd;
  color: #856404;
}

.status-progress {
  background: #cce5ff;
  color: #004085;
}

.status-completed {
  background: #d4edda;
  color: #155724;
}

.status-cancelled {
  background: #f8d7da;
  color: #721c24;
}

.task-description {
  color: #666;
  margin-bottom: 16px;
  font-size: 14px;
}

.task-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.meta-item {
  font-size: 13px;
}

.meta-item strong {
  color: #666;
  margin-right: 4px;
}

.document-link {
  color: #007bff;
}

.muted {
  color: #999;
}

.task-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #888;
}
</style>
