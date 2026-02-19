"""
Serializers for task management API.

CANDIDATE TASK:
- Modify CreateTaskSerializer to accept initiator_document_id
- Add validation for the document field
- Update read serializers to include linked document info
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Document, Transaction, Conversation, Task, TaskAssignee, DocumentType


class UserSerializer(serializers.ModelSerializer):
    """Basic user serializer."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class DocumentListSerializer(serializers.ModelSerializer):
    """
    Serializer for document list/dropdown.

    Used in the typeahead dropdown for selecting initiator documents.
    """
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)
    created_at_formatted = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id',
            'document_number',
            'document_type',
            'document_type_display',
            'title',
            'counterparty_name',
            'amount',
            'created_at',
            'created_at_formatted',
        ]

    def get_created_at_formatted(self, obj):
        return obj.created_at.strftime('%d %b %Y')


class TaskAssigneeSerializer(serializers.ModelSerializer):
    """Serializer for task assignees."""
    assignee_details = UserSerializer(source='assignee', read_only=True)

    class Meta:
        model = TaskAssignee
        fields = ['id', 'assignee', 'assignee_details']


class TaskReadSerializer(serializers.ModelSerializer):
    """
    Read serializer for tasks.

    CANDIDATE TASK: Add initiator_document field to response
    """
    assignees = TaskAssigneeSerializer(many=True, read_only=True)
    assignor_details = UserSerializer(source='assignor', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    source_type_display = serializers.CharField(source='get_source_type_display', read_only=True)

    # Current implementation: Gets document through conversation chain
    linked_document = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id',
            'task_name',
            'task_description',
            'status',
            'status_display',
            'source_type',
            'source_type_display',
            'conversation',
            'assignor',
            'assignor_details',
            'assignees',
            'expected_completion_date',
            'created_at',
            'linked_document',
        ]

    def get_linked_document(self, obj):
        """
        Get linked document through conversation chain.

        CURRENT: Task -> Conversation -> Transaction -> Document
        CANDIDATE SHOULD: Add direct document link field
        """
        doc = obj.get_linked_document()
        if doc:
            return DocumentListSerializer(doc).data
        return None


class CreateTaskSerializer(serializers.Serializer):
    """
    Serializer for creating tasks.

    CANDIDATE TASK:
    - Add initiator_document_id field (optional)
    - Validate that the document exists and is active
    - Handle the new field in the view/service layer
    """
    task_name = serializers.CharField(max_length=500)
    task_description = serializers.CharField(required=False, allow_blank=True, default='')
    task_assignees = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    expected_completion_date = serializers.DateTimeField()
    source_type = serializers.IntegerField(default=1)

    # TODO: Candidate should add this field
    # initiator_document_id = serializers.IntegerField(required=False, allow_null=True)

    def validate_task_assignees(self, value):
        """Validate that all assignee IDs are valid users."""
        existing_ids = set(User.objects.filter(id__in=value).values_list('id', flat=True))
        invalid_ids = set(value) - existing_ids
        if invalid_ids:
            raise serializers.ValidationError(f"Invalid user IDs: {invalid_ids}")
        return value

    # TODO: Candidate should add this validation
    # def validate_initiator_document_id(self, value):
    #     if value is not None:
    #         if not Document.objects.filter(id=value, active=True).exists():
    #             raise serializers.ValidationError("Document not found or inactive")
    #     return value


class UpdateTaskSerializer(serializers.Serializer):
    """Serializer for updating tasks."""
    task_name = serializers.CharField(max_length=500, required=False)
    task_description = serializers.CharField(required=False, allow_blank=True)
    status = serializers.IntegerField(required=False)
    task_assignees = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    expected_completion_date = serializers.DateTimeField(required=False)
