# Document Linking Feature Challenge

**Time:** 45 minutes | **AI Tools:** Allowed

---

## The Problem

Your team's task management system needs a way to directly link tasks to documents (PO, Invoice, etc.). Currently, this requires going through a complex conversation chain.

**Your task:** Add a document typeahead dropdown to the Create Task Modal.

---

## What You Need to Build

### 1. Typeahead Component (`DocumentTypeahead.vue`)
- Search documents by number, title, or counterparty
- Debounced search (300ms delay)
- Paginated results (20 at a time)
- "Load More" button for pagination

### 2. Modal Integration (`CreateTaskModal.vue`)
- Add the typeahead to the form
- Send `initiator_document_id` in the payload

### 3. Backend Changes
- Accept `initiator_document_id` in create task API
- Save the document link to the Task model

---

## Quick Start

```bash
# Backend (Terminal 1)
cd backend
source venv/bin/activate
python manage.py runserver

# Frontend (Terminal 2)
cd frontend
npm run dev

# Open http://localhost:3000
# Login: testuser / testpass123
```

---

## Files to Modify

| File | What to do |
|------|------------|
| `frontend/src/components/DocumentTypeahead.vue` | Implement the typeahead logic |
| `frontend/src/components/CreateTaskModal.vue` | Add typeahead, update payload |
| `frontend/src/types/index.ts` | Add `initiator_document_id` to type |
| `backend/task_app/models.py` | Add `initiator_document` field |
| `backend/task_app/serializers.py` | Add field validation |
| `backend/task_app/services.py` | Handle document in create |
| `backend/task_app/views.py` | Pass document ID to service |

---

## API Reference

**Search Documents:**
```
GET /api/documents/?q=search&page=1&page_size=20
```

**Create Task (with your changes):**
```json
POST /api/tasks/
{
  "task_name": "Review PO",
  "task_assignees": [1, 2],
  "expected_completion_date": "2024-12-31T10:00:00Z",
  "source_type": 1,
  "initiator_document_id": 5
}
```

---

## Running Tests

```bash
cd frontend
npm run test:run
```

---

## Tips

1. Look at `TODO` comments in the code
2. The typeahead skeleton is already styled
3. Use `searchDocumentsApi` from `@/api`
4. Check existing patterns in the codebase

Good luck!
