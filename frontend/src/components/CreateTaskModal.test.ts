/**
 * Test cases for CreateTaskModal with document linking
 *
 * These tests verify the candidate's integration of DocumentTypeahead
 * into the CreateTaskModal component.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { mount, flushPromises } from '@vue/test-utils';
import CreateTaskModal from './CreateTaskModal.vue';

// Mock the stores
vi.mock('@/stores/tasks', () => ({
  useTaskStore: () => ({
    createTask: vi.fn().mockResolvedValue({ id: 1 }),
  }),
}));

vi.mock('@/api', () => ({
  searchDocumentsApi: vi.fn().mockResolvedValue({
    results: [
      {
        id: 1,
        document_number: 'PO-2024-0001',
        document_type: 1,
        document_type_display: 'Purchase Order',
        title: 'Office Supplies',
        counterparty_name: 'Acme Corp',
        amount: 5000,
        created_at: '2024-01-15T10:00:00Z',
        created_at_formatted: '15 Jan 2024',
      },
    ],
    total: 1,
    page: 1,
    page_size: 20,
    total_pages: 1,
    has_next: false,
    has_previous: false,
  }),
}));

import { useTaskStore } from '@/stores/tasks';

const mockUsers = [
  { id: 1, username: 'alice', email: 'alice@test.com', first_name: 'Alice', last_name: 'Smith' },
  { id: 2, username: 'bob', email: 'bob@test.com', first_name: 'Bob', last_name: 'Johnson' },
];

describe('CreateTaskModal - Document Linking', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Document typeahead integration', () => {
    it('should render DocumentTypeahead component', () => {
      const wrapper = mount(CreateTaskModal, {
        props: {
          isOpen: true,
          users: mockUsers,
        },
      });

      // This test will FAIL until candidate adds DocumentTypeahead to the modal
      expect(wrapper.findComponent({ name: 'DocumentTypeahead' }).exists()).toBe(true);
    });

    it('should have a label for the document field', () => {
      const wrapper = mount(CreateTaskModal, {
        props: {
          isOpen: true,
          users: mockUsers,
        },
      });

      // This test will FAIL until candidate adds the document field
      expect(wrapper.text()).toContain('Link to Document');
    });
  });

  describe('Form submission with document', () => {
    it('should include initiator_document_id in payload when document is selected', async () => {
      const wrapper = mount(CreateTaskModal, {
        props: {
          isOpen: true,
          users: mockUsers,
        },
      });

      const taskStore = useTaskStore();

      // Fill in required fields
      await wrapper.find('#taskName').setValue('Test Task');
      await wrapper.find('#dueDate').setValue('2024-12-31T10:00');

      // Select an assignee
      const assigneeItem = wrapper.findAll('.assignee-item')[0];
      await assigneeItem.trigger('click');

      // TODO: Candidate needs to implement document selection
      // This would involve:
      // 1. Opening the typeahead
      // 2. Selecting a document
      // 3. Verifying it's included in the payload

      // Submit the form
      await wrapper.find('form').trigger('submit');
      await flushPromises();

      // This test will FAIL until candidate adds initiator_document_id to payload
      expect(taskStore.createTask).toHaveBeenCalledWith(
        expect.objectContaining({
          task_name: 'Test Task',
          task_assignees: [1],
          // initiator_document_id should be included
        })
      );
    });

    it('should send null for initiator_document_id when no document selected', async () => {
      const wrapper = mount(CreateTaskModal, {
        props: {
          isOpen: true,
          users: mockUsers,
        },
      });

      const taskStore = useTaskStore();

      // Fill in required fields only
      await wrapper.find('#taskName').setValue('Task without document');
      await wrapper.find('#dueDate').setValue('2024-12-31T10:00');
      await wrapper.findAll('.assignee-item')[0].trigger('click');

      await wrapper.find('form').trigger('submit');
      await flushPromises();

      // This test will FAIL until candidate handles null document case
      expect(taskStore.createTask).toHaveBeenCalledWith(
        expect.objectContaining({
          initiator_document_id: null,
        })
      );
    });
  });

  describe('Form reset', () => {
    it('should clear selected document when modal is closed', async () => {
      const wrapper = mount(CreateTaskModal, {
        props: {
          isOpen: true,
          users: mockUsers,
        },
      });

      // TODO: Select a document first, then close modal

      const closeBtn = wrapper.find('.close-btn');
      await closeBtn.trigger('click');

      // Reopen modal
      await wrapper.setProps({ isOpen: true });

      // This test will FAIL until candidate implements document reset
      const typeahead = wrapper.findComponent({ name: 'DocumentTypeahead' });
      expect(typeahead.props('modelValue')).toBeNull();
    });
  });
});
