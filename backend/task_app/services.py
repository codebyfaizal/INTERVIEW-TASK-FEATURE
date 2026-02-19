"""
Service layer for task management.

Follows the Service-Repository pattern from the production codebase.

CANDIDATE TASK:
- Modify create_task to handle initiator_document_id
- Link the document directly to the task
"""
from django.db import transaction
from django.contrib.auth.models import User
from .models import Task, TaskAssignee, Document, TaskSourceType, TaskStatus
from .repositories import TaskRepository, DocumentRepository


class TaskService:
    """Service for task operations."""

    def __init__(self, user: User):
        self.user = user
        self.task_repo = TaskRepository()
        self.document_repo = DocumentRepository()

    def create_task(
        self,
        task_name: str,
        task_assignees: list[int],
        expected_completion_date,
        source_type: int = TaskSourceType.DIRECT,
        task_description: str = '',
        # TODO: Candidate should add this parameter
        # initiator_document_id: int = None,
    ) -> Task:
        """
        Create a new task with assignees.

        CANDIDATE TASK:
        - Accept initiator_document_id parameter
        - Validate and link the document to the task
        - Update the Task model if needed
        """
        with transaction.atomic():
            task = self.task_repo.create_task(
                task_name=task_name,
                task_description=task_description,
                assignor=self.user,
                expected_completion_date=expected_completion_date,
                source_type=source_type,
                # TODO: Candidate should pass initiator_document here
            )

            self.task_repo.create_assignees(task, task_assignees, self.user)

            return task

    def update_task(self, task_id: int, **kwargs) -> Task:
        """Update an existing task."""
        task = self.task_repo.get_task(task_id)

        assignees = kwargs.pop('task_assignees', None)

        task = self.task_repo.update_task(task, **kwargs)

        if assignees is not None:
            self.task_repo.update_assignees(task, assignees, self.user)

        return task

    def get_task(self, task_id: int) -> Task:
        """Get a task by ID."""
        return self.task_repo.get_task(task_id)

    def list_tasks(self, **filters):
        """List tasks with optional filters."""
        return self.task_repo.list_tasks(**filters)


class DocumentService:
    """Service for document operations."""

    def __init__(self, user: User):
        self.user = user
        self.repo = DocumentRepository()

    def search_documents(self, query: str = '', page: int = 1, page_size: int = 20):
        """
        Search documents for typeahead dropdown.

        Returns documents sorted by latest creation date.
        Supports search by document_number and title.
        """
        return self.repo.search_documents(query, page, page_size)

    def get_document(self, document_id: int) -> Document:
        """Get a single document by ID."""
        return self.repo.get_document(document_id)
