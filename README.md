# Feature Implementation Challenge: Document Linking in Task Modal

A technical interview challenge for SDE-2 candidates (2 years experience).

**Time Limit:** 45 minutes
**AI Tools:** Allowed (encouraged)

---

## For Interviewers

### Setup (Before Interview)

```bash
# Backend setup
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data  # Creates test user and sample documents

# Frontend setup
cd frontend
npm install
```

### Start Servers

```bash
# Terminal 1 - Backend (port 8000)
cd backend
source venv/bin/activate
python manage.py runserver

# Terminal 2 - Frontend (port 3000)
cd frontend
npm run dev
```

### Files for Candidate

**Must complete:**
- `frontend/src/components/DocumentTypeahead.vue` - Implement the typeahead
- `frontend/src/components/CreateTaskModal.vue` - Integrate typeahead
- `frontend/src/types/index.ts` - Update CreateTaskPayload type
- `backend/task_app/models.py` - Add initiator_document field to Task
- `backend/task_app/serializers.py` - Add field to serializers
- `backend/task_app/services.py` - Update create_task method
- `backend/task_app/views.py` - Update create endpoint

### Files to HIDE

- `SOLUTION.md` - Complete solution
- All `*.fixed.ts` files

### Running Tests

```bash
cd frontend
npm run test:run
```

---

## Candidate Instructions

### The Problem

Your team's task management system allows creating tasks, but currently tasks can only be linked to documents through a complex conversation chain:

```
Task → Conversation → Transaction → Initiator Document
```

**Your task:** Add a direct document linking feature to the Create Task Modal.

### Requirements

1. **Typeahead Dropdown** (`DocumentTypeahead.vue`)
   - Debounced search (300ms delay)
   - Paginated API calls (20 items per page)
   - Show document info: number, type, counterparty, date
   - "Load More" pagination
   - Clear selection functionality

2. **Modal Integration** (`CreateTaskModal.vue`)
   - Add DocumentTypeahead component
   - Wire up selected document to form state
   - Include `initiator_document_id` in submit payload

3. **Backend Changes**
   - Add `initiator_document` field to Task model
   - Update serializers to accept/return the field
   - Update service/view to handle the new field

### API Reference

**Search Documents:**
```typescript
GET /api/documents/?q=search&page=1&page_size=20

Response:
{
  results: Document[],
  total: number,
  page: number,
  total_pages: number,
  has_next: boolean,
  has_previous: boolean
}
```

**Create Task (Current):**
```typescript
POST /api/tasks/
{
  task_name: string,
  task_assignees: number[],
  expected_completion_date: string,
  source_type: number
}
```

**Create Task (After your changes):**
```typescript
POST /api/tasks/
{
  task_name: string,
  task_assignees: number[],
  expected_completion_date: string,
  source_type: number,
  initiator_document_id: number | null  // NEW
}
```

### Running the App

```bash
# Backend
cd backend && source venv/bin/activate && python manage.py runserver

# Frontend
cd frontend && npm run dev

# Open http://localhost:3000
# Login: testuser / testpass123
```

### Running Tests

```bash
cd frontend
npm run test:run
```

### Files to Modify

| File | What to do |
|------|------------|
| `frontend/src/components/DocumentTypeahead.vue` | Implement search, pagination, selection |
| `frontend/src/components/CreateTaskModal.vue` | Add typeahead, wire to form, update payload |
| `frontend/src/types/index.ts` | Add `initiator_document_id` to `CreateTaskPayload` |
| `backend/task_app/models.py` | Add `initiator_document` FK to Task |
| `backend/task_app/serializers.py` | Add field to serializers |
| `backend/task_app/services.py` | Accept and pass document ID |
| `backend/task_app/views.py` | Extract and pass document ID |

### Evaluation Criteria

| Criteria | Weight | Description |
|----------|--------|-------------|
| **Functionality** | 40% | Does the feature work end-to-end? |
| **Code Quality** | 25% | Clean, readable, follows patterns |
| **API Usage** | 20% | Correct API calls, error handling |
| **Testing** | 15% | Tests pass, edge cases considered |

---

## Architecture Overview

### Current Flow

```
User creates task → Task saved with null conversation_id
                  ↓
Task has no direct document link
                  ↓
Document only accessible via: Task → Conversation → Transaction → Document
```

### Target Flow

```
User creates task → Selects document from typeahead (optional)
                  ↓
Task saved with initiator_document_id
                  ↓
Document directly accessible via: Task → Document
```

### Key Patterns

**Frontend:**
- Vue 3 Composition API with `<script setup>`
- Lodash `debounce` for search
- Props/Emits for component communication
- Async/await for API calls

**Backend:**
- Django REST Framework
- Service-Repository pattern
- Paginated responses
- Foreign key relationships

---

## Project Structure

```
interview-task-feature/
├── README.md
├── SOLUTION.md                    # Answer key (HIDE)
├── backend/
│   ├── task_app/
│   │   ├── models.py              # Task, Document models
│   │   ├── serializers.py         # API serializers
│   │   ├── services.py            # Business logic
│   │   ├── repositories.py        # Database operations
│   │   └── views.py               # API endpoints
│   └── manage.py
└── frontend/
    └── src/
        ├── components/
        │   ├── DocumentTypeahead.vue    # TO IMPLEMENT
        │   ├── CreateTaskModal.vue      # TO MODIFY
        │   ├── *.test.ts                # Test files
        ├── api/
        │   └── index.ts             # API functions
        ├── stores/                  # State management
        ├── types/
        │   └── index.ts             # TypeScript types
        └── views/                   # Page components
```
