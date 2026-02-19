"""
Models for the task management system.

This mirrors the architecture from the production system:
- Documents (initiator documents like PO, Invoice, etc.)
- Transactions (business transactions linked to documents)
- Conversations (discussion threads on transactions)
- Tasks (linked to conversations/transactions)
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class DocumentType(models.IntegerChoices):
    """Types of initiator documents."""
    PURCHASE_ORDER = 1, 'Purchase Order'
    INVOICE = 2, 'Invoice'
    QUOTATION = 3, 'Quotation'
    CREDIT_NOTE = 4, 'Credit Note'
    DEBIT_NOTE = 5, 'Debit Note'


class TaskStatus(models.IntegerChoices):
    """Task status choices."""
    PENDING = 0, 'Pending'
    IN_PROGRESS = 1, 'In Progress'
    COMPLETED = 2, 'Completed'
    CANCELLED = 3, 'Cancelled'


class TaskSourceType(models.IntegerChoices):
    """How the task was created."""
    DIRECT = 1, 'Direct'
    CONVERSATION = 2, 'From Conversation'


class Document(models.Model):
    """
    Initiator documents (PO, Invoice, Quotation, etc.)

    These are the documents that can be linked to tasks.
    In the real system, this maps to Invoice, PurchaseOrder, etc.
    """
    document_number = models.CharField(max_length=50)
    document_type = models.IntegerField(choices=DocumentType.choices)
    title = models.CharField(max_length=200)
    counterparty_name = models.CharField(max_length=200)  # Vendor/Customer name
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_documents')
    created_at = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.document_number}"


class Transaction(models.Model):
    """
    Business transaction that groups related documents.

    A transaction has an initiator document and can have multiple
    related documents (invoices against a PO, etc.)
    """
    name = models.CharField(max_length=200)
    initiator_document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        related_name='initiated_transactions',
        null=True, blank=True
    )
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Conversation(models.Model):
    """
    Discussion thread on a transaction.

    Conversations are the bridge between transactions and tasks.
    Tasks created from comments are linked via conversation_id.
    """
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.PROTECT,
        related_name='conversations'
    )
    conversation_type = models.CharField(max_length=50, default='general')
    details = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"Conversation on {self.transaction.name}"


class Task(models.Model):
    """
    Task that can be linked to a conversation (and thus to a transaction/document).

    CURRENT IMPLEMENTATION:
    - Tasks are linked to conversations via conversation_id
    - The conversation links to a transaction, which has an initiator document

    CANDIDATE'S TASK:
    - Add direct document linking capability
    - Allow selecting an initiator document when creating a task
    - This provides a direct link instead of going through conversation
    """
    task_name = models.CharField(max_length=500)
    task_description = models.TextField(blank=True)
    status = models.IntegerField(choices=TaskStatus.choices, default=TaskStatus.PENDING)
    source_type = models.IntegerField(choices=TaskSourceType.choices, default=TaskSourceType.DIRECT)

    # Current linking mechanism - through conversation
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='tasks'
    )

    # TODO: Candidate should add direct document linking here
    # initiator_document = models.ForeignKey(Document, ...)

    assignor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='assigned_tasks'
    )
    expected_completion_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.task_name

    def get_linked_document(self):
        """
        Get the linked document through conversation chain.

        Current path: Task -> Conversation -> Transaction -> InitiatorDocument
        This is what the candidate needs to simplify with direct linking.
        """
        if self.conversation and self.conversation.transaction:
            return self.conversation.transaction.initiator_document
        return None


class TaskAssignee(models.Model):
    """Many-to-many relationship between tasks and assignees."""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='assignees')
    assignee = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['task', 'assignee']
