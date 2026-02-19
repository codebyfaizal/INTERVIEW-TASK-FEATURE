"""
Repository layer for database operations.

Follows the Repository pattern from the production codebase.
Repositories handle all direct database operations.
"""
from django.db.models import Q
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from .models import Task, TaskAssignee, Document


class TaskRepository:
    """Repository for Task model operations."""

    def create_task(
        self,
        task_name: str,
        assignor: User,
        expected_completion_date,
        source_type: int,
        task_description: str = '',
        conversation_id: int = None,
        # TODO: Candidate should add initiator_document parameter
    ) -> Task:
        """Create a new task."""
        return Task.objects.create(
            task_name=task_name,
            task_description=task_description,
            assignor=assignor,
            expected_completion_date=expected_completion_date,
            source_type=source_type,
            conversation_id=conversation_id,
            # TODO: Candidate should set initiator_document here
        )

    def update_task(self, task: Task, **kwargs) -> Task:
        """Update task fields."""
        for key, value in kwargs.items():
            if hasattr(task, key) and value is not None:
                setattr(task, key, value)
        task.save()
        return task

    def get_task(self, task_id: int) -> Task:
        """Get task by ID."""
        return Task.objects.select_related(
            'assignor',
            'conversation',
            'conversation__transaction',
            'conversation__transaction__initiator_document',
        ).prefetch_related('assignees__assignee').get(id=task_id, active=True)

    def list_tasks(self, **filters) -> list[Task]:
        """List tasks with filters."""
        queryset = Task.objects.filter(active=True).select_related(
            'assignor',
            'conversation',
        ).prefetch_related('assignees__assignee')

        if 'status' in filters:
            queryset = queryset.filter(status=filters['status'])

        if 'assignor_id' in filters:
            queryset = queryset.filter(assignor_id=filters['assignor_id'])

        return queryset.order_by('-created_at')

    def create_assignees(self, task: Task, assignee_ids: list[int], created_by: User):
        """Create task assignees."""
        assignees = []
        for user_id in assignee_ids:
            assignees.append(TaskAssignee(
                task=task,
                assignee_id=user_id,
            ))
        TaskAssignee.objects.bulk_create(assignees)

    def update_assignees(self, task: Task, assignee_ids: list[int], updated_by: User):
        """Update task assignees - remove old, add new."""
        # Deactivate existing assignees not in new list
        TaskAssignee.objects.filter(task=task, active=True).exclude(
            assignee_id__in=assignee_ids
        ).update(active=False)

        # Add new assignees
        existing_ids = set(
            TaskAssignee.objects.filter(task=task, active=True)
            .values_list('assignee_id', flat=True)
        )
        new_ids = set(assignee_ids) - existing_ids

        if new_ids:
            self.create_assignees(task, list(new_ids), updated_by)


class DocumentRepository:
    """Repository for Document model operations."""

    def search_documents(self, query: str = '', page: int = 1, page_size: int = 20):
        """
        Search documents for typeahead.

        - Filters by document_number or title containing query
        - Returns paginated results sorted by latest creation date
        - Returns only active documents
        """
        queryset = Document.objects.filter(active=True)

        if query:
            queryset = queryset.filter(
                Q(document_number__icontains=query) |
                Q(title__icontains=query) |
                Q(counterparty_name__icontains=query)
            )

        queryset = queryset.order_by('-created_at')

        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)

        return {
            'results': list(page_obj.object_list),
            'total': paginator.count,
            'page': page,
            'page_size': page_size,
            'total_pages': paginator.num_pages,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
        }

    def get_document(self, document_id: int) -> Document:
        """Get document by ID."""
        return Document.objects.get(id=document_id, active=True)
