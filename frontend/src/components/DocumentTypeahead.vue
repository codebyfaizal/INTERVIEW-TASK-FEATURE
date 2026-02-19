<script setup lang="ts">
/**
 * Document Typeahead Component
 *
 * CANDIDATE TASK: Complete this component implementation
 *
 * Requirements:
 * 1. Debounced search (300-500ms delay)
 * 2. Paginated results (load 20 at a time)
 * 3. Show document info: number, type, counterparty
 * 4. Handle loading states
 * 5. Support clearing selection
 * 6. Emit selected document to parent
 *
 * API to use: searchDocumentsApi(query, page, pageSize)
 */
import { ref, watch } from 'vue';
import { debounce } from 'lodash-es';
import type { Document, PaginatedResponse } from '@/types';
import { searchDocumentsApi } from '@/api';

// Props
defineProps<{
  modelValue: Document | null;
  label?: string;
  placeholder?: string;
  disabled?: boolean;
}>();

// Emits
const emit = defineEmits<{
  'update:modelValue': [value: Document | null];
}>();

// State
const searchQuery = ref('');
const isOpen = ref(false);
const isLoading = ref(false);
const documents = ref<Document[]>([]);
const pagination = ref({
  page: 1,
  totalPages: 1,
  hasNext: false,
});

// TODO: Candidate should implement these functions

/**
 * Fetch documents from API with search and pagination
 */
const fetchDocuments = async (query: string, page: number = 1) => {
  // TODO: Implement API call
  // - Set loading state
  // - Call searchDocumentsApi
  // - Update documents and pagination state
  // - Handle errors
  console.log('TODO: Implement fetchDocuments', { query, page });
};

/**
 * Debounced search handler
 */
const debouncedSearch = debounce((query: string) => {
  // TODO: Reset pagination and fetch
  console.log('TODO: Implement debounced search', query);
}, 300);

/**
 * Handle search input change
 */
const onSearchChange = (event: Event) => {
  const target = event.target as HTMLInputElement;
  searchQuery.value = target.value;
  // TODO: Trigger debounced search
};

/**
 * Handle document selection
 */
const selectDocument = (doc: Document) => {
  emit('update:modelValue', doc);
  isOpen.value = false;
  searchQuery.value = '';
};

/**
 * Clear selection
 */
const clearSelection = () => {
  emit('update:modelValue', null);
};

/**
 * Load more documents (pagination)
 */
const loadMore = () => {
  // TODO: Implement load more
  // - Increment page
  // - Append new results to existing
  console.log('TODO: Implement load more');
};

/**
 * Handle dropdown open
 */
const openDropdown = () => {
  isOpen.value = true;
  // TODO: Load initial documents if empty
};
</script>

<template>
  <div class="typeahead-container">
    <label v-if="label" class="typeahead-label">{{ label }}</label>

    <!-- Selected Document Display -->
    <div v-if="modelValue" class="selected-document">
      <div class="selected-info">
        <span class="doc-number">{{ modelValue.document_number }}</span>
        <span class="doc-type">{{ modelValue.document_type_display }}</span>
        <span class="doc-counterparty">{{ modelValue.counterparty_name }}</span>
      </div>
      <button
        type="button"
        class="clear-btn"
        @click="clearSelection"
        :disabled="disabled"
      >
        &times;
      </button>
    </div>

    <!-- Search Input -->
    <div v-else class="search-container">
      <input
        type="text"
        :placeholder="placeholder || 'Search documents...'"
        :value="searchQuery"
        @input="onSearchChange"
        @focus="openDropdown"
        :disabled="disabled"
        class="search-input"
      />

      <!-- Dropdown -->
      <div v-if="isOpen" class="dropdown">
        <!-- Loading State -->
        <div v-if="isLoading" class="dropdown-loading">
          Loading...
        </div>

        <!-- Empty State -->
        <div v-else-if="documents.length === 0" class="dropdown-empty">
          <!-- TODO: Show appropriate message -->
          No documents found. Type to search.
        </div>

        <!-- Results -->
        <div v-else class="dropdown-results">
          <div
            v-for="doc in documents"
            :key="doc.id"
            class="dropdown-item"
            @click="selectDocument(doc)"
          >
            <div class="item-main">
              <span class="item-number">{{ doc.document_number }}</span>
              <span class="item-type">{{ doc.document_type_display }}</span>
            </div>
            <div class="item-secondary">
              <span class="item-counterparty">{{ doc.counterparty_name }}</span>
              <span class="item-date">{{ doc.created_at_formatted }}</span>
            </div>
          </div>

          <!-- Load More Button -->
          <button
            v-if="pagination.hasNext"
            type="button"
            class="load-more-btn"
            @click="loadMore"
            :disabled="isLoading"
          >
            {{ isLoading ? 'Loading...' : 'Load More' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Click outside to close -->
    <div
      v-if="isOpen"
      class="dropdown-backdrop"
      @click="isOpen = false"
    ></div>
  </div>
</template>

<style scoped>
.typeahead-container {
  position: relative;
}

.typeahead-label {
  display: block;
  margin-bottom: 6px;
  font-weight: 500;
  color: #333;
}

.search-container {
  position: relative;
}

.search-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
}

.search-input:focus {
  outline: none;
  border-color: #007bff;
}

.selected-document {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  background: #f0f7ff;
  border: 1px solid #007bff;
  border-radius: 4px;
}

.selected-info {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.doc-number {
  font-weight: 600;
  color: #007bff;
}

.doc-type {
  background: #e9ecef;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.doc-counterparty {
  color: #666;
  font-size: 13px;
}

.clear-btn {
  background: none;
  border: none;
  font-size: 20px;
  color: #666;
  cursor: pointer;
  padding: 0 4px;
}

.clear-btn:hover {
  color: #c00;
}

.dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border: 1px solid #ddd;
  border-radius: 4px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  max-height: 300px;
  overflow-y: auto;
  z-index: 100;
}

.dropdown-backdrop {
  position: fixed;
  inset: 0;
  z-index: 99;
}

.dropdown-loading,
.dropdown-empty {
  padding: 20px;
  text-align: center;
  color: #666;
}

.dropdown-item {
  padding: 10px 12px;
  cursor: pointer;
  border-bottom: 1px solid #eee;
}

.dropdown-item:hover {
  background: #f5f7fa;
}

.dropdown-item:last-child {
  border-bottom: none;
}

.item-main {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 4px;
}

.item-number {
  font-weight: 600;
  color: #333;
}

.item-type {
  background: #e9ecef;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 11px;
  color: #666;
}

.item-secondary {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #888;
}

.load-more-btn {
  width: 100%;
  padding: 10px;
  background: #f5f7fa;
  border: none;
  border-top: 1px solid #eee;
  cursor: pointer;
  color: #007bff;
  font-weight: 500;
}

.load-more-btn:hover {
  background: #e9ecef;
}

.load-more-btn:disabled {
  color: #999;
  cursor: not-allowed;
}
</style>
