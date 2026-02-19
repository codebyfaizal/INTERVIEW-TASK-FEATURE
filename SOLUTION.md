# Solution Guide (Answer Key)

**DO NOT SHARE WITH CANDIDATES**

---

## Overview

This document contains the complete solution for adding document linking to the task creation modal.

---

## 1. Frontend: DocumentTypeahead.vue - Complete Implementation

```vue
<script setup lang="ts">
import { ref, watch, onMounted } from 'vue';
import { debounce } from 'lodash-es';
import type { Document, PaginatedResponse } from '@/types';
import { searchDocumentsApi } from '@/api';

defineProps<{
  modelValue: Document | null;
  label?: string;
  placeholder?: string;
  disabled?: boolean;
}>();

const emit = defineEmits<{
  'update:modelValue': [value: Document | null];
}>();

const searchQuery = ref('');
const isOpen = ref(false);
const isLoading = ref(false);
const documents = ref<Document[]>([]);
const pagination = ref({
  page: 1,
  totalPages: 1,
  hasNext: false,
});

// SOLUTION: Fetch documents from API
const fetchDocuments = async (query: string, page: number = 1, append: boolean = false) => {
  isLoading.value = true;
  try {
    const response = await searchDocumentsApi(query, page, 20);
    if (append) {
      documents.value = [...documents.value, ...response.results];
    } else {
      documents.value = response.results;
    }
    pagination.value = {
      page: response.page,
      totalPages: response.total_pages,
      hasNext: response.has_next,
    };
  } catch (error) {
    console.error('Failed to fetch documents:', error);
  } finally {
    isLoading.value = false;
  }
};

// SOLUTION: Debounced search
const debouncedSearch = debounce((query: string) => {
  pagination.value.page = 1;
  fetchDocuments(query, 1, false);
}, 300);

const onSearchChange = (event: Event) => {
  const target = event.target as HTMLInputElement;
  searchQuery.value = target.value;
  debouncedSearch(target.value);
};

const selectDocument = (doc: Document) => {
  emit('update:modelValue', doc);
  isOpen.value = false;
  searchQuery.value = '';
};

const clearSelection = () => {
  emit('update:modelValue', null);
};

// SOLUTION: Load more pagination
const loadMore = () => {
  if (pagination.value.hasNext && !isLoading.value) {
    fetchDocuments(searchQuery.value, pagination.value.page + 1, true);
  }
};

const openDropdown = () => {
  isOpen.value = true;
  if (documents.value.length === 0) {
    fetchDocuments('', 1, false);
  }
};
</script>
```

---

## 2. Frontend: CreateTaskModal.vue Changes

Add these changes to integrate the typeahead:

```vue
<script setup lang="ts">
// Add import
import DocumentTypeahead from './DocumentTypeahead.vue';
import type { Document } from '@/types';

// Add state
const selectedDocument = ref<Document | null>(null);

// Update handleSubmit
const handleSubmit = async () => {
  // ... existing validation ...

  try {
    await taskStore.createTask({
      task_name: taskName.value,
      task_description: taskDescription.value,
      task_assignees: selectedAssignees.value,
      expected_completion_date: new Date(expectedCompletionDate.value).toISOString(),
      source_type: 1,
      initiator_document_id: selectedDocument.value?.id ?? null,  // ADD THIS
    });
    // ...
  }
};

// Update resetForm
const resetForm = () => {
  // ... existing resets ...
  selectedDocument.value = null;  // ADD THIS
};
</script>

<template>
  <!-- Add after Task Description, before Assignees -->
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
</template>
```

---

## 3. Frontend: types/index.ts Changes

```typescript
export interface CreateTaskPayload {
  task_name: string;
  task_description?: string;
  task_assignees: number[];
  expected_completion_date: string;
  source_type: number;
  initiator_document_id?: number | null;  // ADD THIS
}
```

---

## 4. Backend: models.py Changes

```python
class Task(models.Model):
    # ... existing fields ...

    # ADD THIS FIELD
    initiator_document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='linked_tasks',
        help_text='Direct link to initiator document'
    )

    def get_linked_document(self):
        """Get the linked document - now checks direct link first."""
        # Check direct link first
        if self.initiator_document:
            return self.initiator_document
        # Fall back to conversation chain
        if self.conversation and self.conversation.transaction:
            return self.conversation.transaction.initiator_document
        return None
```

Run migration:
```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 5. Backend: serializers.py Changes

```python
class CreateTaskSerializer(serializers.Serializer):
    task_name = serializers.CharField(max_length=500)
    task_description = serializers.CharField(required=False, allow_blank=True, default='')
    task_assignees = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    expected_completion_date = serializers.DateTimeField()
    source_type = serializers.IntegerField(default=1)
    initiator_document_id = serializers.IntegerField(required=False, allow_null=True)  # ADD

    def validate_task_assignees(self, value):
        existing_ids = set(User.objects.filter(id__in=value).values_list('id', flat=True))
        invalid_ids = set(value) - existing_ids
        if invalid_ids:
            raise serializers.ValidationError(f"Invalid user IDs: {invalid_ids}")
        return value

    # ADD THIS METHOD
    def validate_initiator_document_id(self, value):
        if value is not None:
            if not Document.objects.filter(id=value, active=True).exists():
                raise serializers.ValidationError("Document not found or inactive")
        return value


class TaskReadSerializer(serializers.ModelSerializer):
    # ... existing fields ...

    # ADD direct document field
    initiator_document = DocumentListSerializer(read_only=True)

    class Meta:
        model = Task
        fields = [
            # ... existing fields ...,
            'initiator_document',  # ADD
        ]

    def get_linked_document(self, obj):
        doc = obj.get_linked_document()
        if doc:
            return DocumentListSerializer(doc).data
        return None
```

---

## 6. Backend: services.py Changes

```python
class TaskService:
    def create_task(
        self,
        task_name: str,
        task_assignees: list[int],
        expected_completion_date,
        source_type: int = TaskSourceType.DIRECT,
        task_description: str = '',
        initiator_document_id: int = None,  # ADD PARAMETER
    ) -> Task:
        with transaction.atomic():
            # Validate document if provided
            initiator_document = None
            if initiator_document_id:
                initiator_document = self.document_repo.get_document(initiator_document_id)

            task = self.task_repo.create_task(
                task_name=task_name,
                task_description=task_description,
                assignor=self.user,
                expected_completion_date=expected_completion_date,
                source_type=source_type,
                initiator_document=initiator_document,  # PASS TO REPO
            )

            self.task_repo.create_assignees(task, task_assignees, self.user)
            return task
```

---

## 7. Backend: repositories.py Changes

```python
class TaskRepository:
    def create_task(
        self,
        task_name: str,
        assignor: User,
        expected_completion_date,
        source_type: int,
        task_description: str = '',
        conversation_id: int = None,
        initiator_document: Document = None,  # ADD PARAMETER
    ) -> Task:
        return Task.objects.create(
            task_name=task_name,
            task_description=task_description,
            assignor=assignor,
            expected_completion_date=expected_completion_date,
            source_type=source_type,
            conversation_id=conversation_id,
            initiator_document=initiator_document,  # SET FIELD
        )
```

---

## 8. Backend: views.py Changes

```python
class TaskViewSet(viewsets.ViewSet):
    def create(self, request):
        serializer = CreateTaskSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        service = TaskService(request.user)

        # EXTRACT DOCUMENT ID
        initiator_document_id = serializer.validated_data.get('initiator_document_id')

        task = service.create_task(
            task_name=serializer.validated_data['task_name'],
            task_description=serializer.validated_data.get('task_description', ''),
            task_assignees=serializer.validated_data['task_assignees'],
            expected_completion_date=serializer.validated_data['expected_completion_date'],
            source_type=serializer.validated_data.get('source_type', 1),
            initiator_document_id=initiator_document_id,  # PASS TO SERVICE
        )

        return Response(
            TaskReadSerializer(task).data,
            status=status.HTTP_201_CREATED
        )
```

---

## Evaluation Checklist

### Strong Hire (Completes all)
- [ ] Typeahead fetches and displays documents
- [ ] Search is debounced (300ms)
- [ ] Pagination works (Load More)
- [ ] Document selection works
- [ ] Clear selection works
- [ ] Modal includes typeahead
- [ ] Payload includes document ID
- [ ] Backend accepts and saves document
- [ ] Tests pass
- [ ] Code is clean and follows patterns

### Hire (Completes core)
- [ ] Typeahead displays documents
- [ ] Selection works
- [ ] Backend saves document link
- [ ] Most tests pass

### Maybe (Partial)
- [ ] Basic typeahead works
- [ ] Some integration done
- [ ] Needs guidance

### No Hire
- [ ] Cannot implement typeahead
- [ ] Cannot integrate components
- [ ] Cannot modify backend
