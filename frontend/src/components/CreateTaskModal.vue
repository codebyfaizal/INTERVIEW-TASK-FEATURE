<script setup lang="ts">
/**
 * Create Task Modal
 *
 * CANDIDATE TASK:
 * 1. Add the DocumentTypeahead component to this modal
 * 2. Wire up the selected document to the form state
 * 3. Include initiator_document_id in the submit payload
 * 4. Update the CreateTaskPayload type to include the new field
 */
import { ref, computed } from 'vue';
import type { User, Document } from '@/types';
import { useTaskStore } from '@/stores/tasks';
// TODO: Import DocumentTypeahead component
// import DocumentTypeahead from './DocumentTypeahead.vue';

const props = defineProps<{
  isOpen: boolean;
  users: User[];
}>();

const emit = defineEmits<{
  close: [];
  created: [];
}>();

const taskStore = useTaskStore();

// Form state
const taskName = ref('');
const taskDescription = ref('');
const selectedAssignees = ref<number[]>([]);
const expectedCompletionDate = ref('');
// TODO: Candidate should add this state
// const selectedDocument = ref<Document | null>(null);

const isSubmitting = ref(false);
const error = ref<string | null>(null);

// Validation
const isValid = computed(() => {
  return (
    taskName.value.trim().length > 0 &&
    selectedAssignees.value.length > 0 &&
    expectedCompletionDate.value.length > 0
  );
});

// Form submission
const handleSubmit = async () => {
  if (!isValid.value) return;

  isSubmitting.value = true;
  error.value = null;

  try {
    await taskStore.createTask({
      task_name: taskName.value,
      task_description: taskDescription.value,
      task_assignees: selectedAssignees.value,
      expected_completion_date: new Date(expectedCompletionDate.value).toISOString(),
      source_type: 1, // DIRECT
      // TODO: Candidate should add initiator_document_id here
      // initiator_document_id: selectedDocument.value?.id ?? null,
    });

    resetForm();
    emit('created');
    emit('close');
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Failed to create task';
  } finally {
    isSubmitting.value = false;
  }
};

const resetForm = () => {
  taskName.value = '';
  taskDescription.value = '';
  selectedAssignees.value = [];
  expectedCompletionDate.value = '';
  // TODO: Reset selected document
  // selectedDocument.value = null;
  error.value = null;
};

const handleClose = () => {
  resetForm();
  emit('close');
};

const toggleAssignee = (userId: number) => {
  const index = selectedAssignees.value.indexOf(userId);
  if (index === -1) {
    selectedAssignees.value.push(userId);
  } else {
    selectedAssignees.value.splice(index, 1);
  }
};
</script>

<template>
  <div v-if="isOpen" class="modal-overlay" @click.self="handleClose">
    <div class="modal">
      <div class="modal-header">
        <h2>Create Task</h2>
        <button class="close-btn" @click="handleClose">&times;</button>
      </div>

      <form @submit.prevent="handleSubmit" class="modal-body">
        <!-- Task Name -->
        <div class="form-group">
          <label for="taskName">Task Name *</label>
          <textarea
            id="taskName"
            v-model="taskName"
            placeholder="Enter task name"
            rows="2"
            required
          ></textarea>
        </div>

        <!-- Task Description -->
        <div class="form-group">
          <label for="taskDescription">Description</label>
          <textarea
            id="taskDescription"
            v-model="taskDescription"
            placeholder="Enter task description (optional)"
            rows="3"
          ></textarea>
        </div>

        <!-- TODO: Candidate should add DocumentTypeahead here -->
        <!--
        <div class="form-group">
          <DocumentTypeahead
            v-model="selectedDocument"
            label="Link to Document (Optional)"
            placeholder="Search by document number, title, or counterparty..."
          />
          <p class="helper-text">
            Link this task to an initiator document (PO, Invoice, etc.)
          </p>
        </div>
        -->

        <!-- Assignees -->
        <div class="form-group">
          <label>Assignees *</label>
          <div class="assignee-list">
            <div
              v-for="user in users"
              :key="user.id"
              class="assignee-item"
              :class="{ selected: selectedAssignees.includes(user.id) }"
              @click="toggleAssignee(user.id)"
            >
              <span class="checkbox">
                {{ selectedAssignees.includes(user.id) ? '✓' : '' }}
              </span>
              <span class="name">{{ user.first_name }} {{ user.last_name }}</span>
              <span class="username">@{{ user.username }}</span>
            </div>
          </div>
        </div>

        <!-- Due Date -->
        <div class="form-group">
          <label for="dueDate">Expected Completion Date *</label>
          <input
            id="dueDate"
            type="datetime-local"
            v-model="expectedCompletionDate"
            required
          />
        </div>

        <!-- Error Message -->
        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <!-- Actions -->
        <div class="modal-actions">
          <button type="button" class="btn-secondary" @click="handleClose">
            Cancel
          </button>
          <button
            type="submit"
            class="btn-primary"
            :disabled="!isValid || isSubmitting"
          >
            {{ isSubmitting ? 'Creating...' : 'Create Task' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  border-radius: 8px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
  font-size: 18px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
}

.modal-body {
  padding: 20px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  color: #333;
}

.form-group textarea,
.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  font-family: inherit;
}

.form-group textarea:focus,
.form-group input:focus {
  outline: none;
  border-color: #007bff;
}

.helper-text {
  margin-top: 4px;
  font-size: 12px;
  color: #888;
}

.assignee-list {
  border: 1px solid #ddd;
  border-radius: 4px;
  max-height: 150px;
  overflow-y: auto;
}

.assignee-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  cursor: pointer;
  border-bottom: 1px solid #eee;
}

.assignee-item:last-child {
  border-bottom: none;
}

.assignee-item:hover {
  background: #f5f7fa;
}

.assignee-item.selected {
  background: #e7f3ff;
}

.checkbox {
  width: 18px;
  height: 18px;
  border: 2px solid #ddd;
  border-radius: 3px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #007bff;
}

.assignee-item.selected .checkbox {
  background: #007bff;
  border-color: #007bff;
  color: white;
}

.name {
  font-weight: 500;
}

.username {
  color: #888;
  font-size: 13px;
}

.error-message {
  background: #fee;
  color: #c00;
  padding: 10px;
  border-radius: 4px;
  margin-bottom: 16px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary {
  padding: 10px 20px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.btn-primary:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.btn-secondary:hover {
  background: #eee;
}

.btn-primary:hover:not(:disabled) {
  background: #0056b3;
}
</style>
