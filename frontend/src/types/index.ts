/**
 * Type definitions for the task management system.
 */

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
}

export interface Document {
  id: number;
  document_number: string;
  document_type: number;
  document_type_display: string;
  title: string;
  counterparty_name: string;
  amount: number;
  created_at: string;
  created_at_formatted: string;
}

export interface PaginatedResponse<T> {
  results: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface TaskAssignee {
  id: number;
  assignee: number;
  assignee_details: User;
}

export interface Task {
  id: number;
  task_name: string;
  task_description: string;
  status: number;
  status_display: string;
  source_type: number;
  source_type_display: string;
  conversation: number | null;
  assignor: number;
  assignor_details: User;
  assignees: TaskAssignee[];
  expected_completion_date: string;
  created_at: string;
  linked_document: Document | null;
}

export interface CreateTaskPayload {
  task_name: string;
  task_description?: string;
  task_assignees: number[];
  expected_completion_date: string;
  source_type: number;
  // TODO: Candidate should add this field
  // initiator_document_id?: number | null;
}

export interface AuthResponse {
  user: User;
  access: string;
  refresh: string;
}
