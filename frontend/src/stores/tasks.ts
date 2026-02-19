/**
 * Task store for managing task state.
 */
import { ref } from 'vue';
import type { Task, User } from '@/types';
import { fetchTasksApi, fetchUsersApi, createTaskApi } from '@/api';
import type { CreateTaskPayload } from '@/types';

const tasks = ref<Task[]>([]);
const users = ref<User[]>([]);
const loading = ref(false);
const error = ref<string | null>(null);

export function useTaskStore() {
  const fetchTasks = async () => {
    loading.value = true;
    error.value = null;
    try {
      tasks.value = await fetchTasksApi();
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Failed to fetch tasks';
    } finally {
      loading.value = false;
    }
  };

  const fetchUsers = async () => {
    try {
      users.value = await fetchUsersApi();
    } catch (e) {
      console.error('Failed to fetch users:', e);
    }
  };

  const createTask = async (payload: CreateTaskPayload): Promise<Task> => {
    const task = await createTaskApi(payload);
    tasks.value.unshift(task);
    return task;
  };

  return {
    tasks,
    users,
    loading,
    error,
    fetchTasks,
    fetchUsers,
    createTask,
  };
}
