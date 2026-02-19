/**
 * API functions for the task management system.
 */

import type { Task, Document, User, PaginatedResponse, CreateTaskPayload, AuthResponse } from '@/types';

const getAuthHeader = () => {
  const token = localStorage.getItem('access_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
};

const apiRequest = async <T>(url: string, options: RequestInit = {}): Promise<T> => {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...getAuthHeader(),
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: 'Request failed' }));
    throw new Error(error.error || error.detail || 'Request failed');
  }

  return response.json();
};

// Auth API
export const loginApi = (username: string, password: string): Promise<AuthResponse> => {
  return apiRequest('/api/auth/login/', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  });
};

// Users API
export const fetchUsersApi = (): Promise<User[]> => {
  return apiRequest('/api/users/');
};

// Tasks API
export const fetchTasksApi = (): Promise<Task[]> => {
  return apiRequest('/api/tasks/');
};

export const fetchTaskApi = (id: number): Promise<Task> => {
  return apiRequest(`/api/tasks/${id}/`);
};

export const createTaskApi = (payload: CreateTaskPayload): Promise<Task> => {
  return apiRequest('/api/tasks/', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
};

// Documents API
/**
 * Search documents for typeahead dropdown.
 *
 * CANDIDATE TASK:
 * - Use this API in the typeahead component
 * - Handle pagination (load more on scroll or "Load More" button)
 * - Implement debounced search
 */
export const searchDocumentsApi = (
  query: string = '',
  page: number = 1,
  pageSize: number = 20
): Promise<PaginatedResponse<Document>> => {
  const params = new URLSearchParams({
    q: query,
    page: page.toString(),
    page_size: pageSize.toString(),
  });
  return apiRequest(`/api/documents/?${params}`);
};

export const fetchDocumentApi = (id: number): Promise<Document> => {
  return apiRequest(`/api/documents/${id}/`);
};
