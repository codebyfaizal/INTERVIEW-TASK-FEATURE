"""
API Views for task management.

CANDIDATE TASK:
- Modify TaskViewSet.create to handle initiator_document_id
- Ensure the document linking works end-to-end
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from .models import Task, Document
from .serializers import (
    DocumentListSerializer,
    TaskReadSerializer,
    CreateTaskSerializer,
    UpdateTaskSerializer,
    UserSerializer,
)
from .services import TaskService, DocumentService


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login endpoint."""
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_users(request):
    """Get list of users for assignee dropdown."""
    users = User.objects.all()
    return Response(UserSerializer(users, many=True).data)


class TaskViewSet(viewsets.ViewSet):
    """
    ViewSet for task CRUD operations.

    Endpoints:
    - POST /api/tasks/ - Create task
    - GET /api/tasks/ - List tasks
    - GET /api/tasks/{id}/ - Get task detail
    - PUT /api/tasks/{id}/ - Update task
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List all tasks."""
        service = TaskService(request.user)
        tasks = service.list_tasks()
        serializer = TaskReadSerializer(tasks, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        """Get a single task."""
        service = TaskService(request.user)
        try:
            task = service.get_task(pk)
            serializer = TaskReadSerializer(task)
            return Response(serializer.data)
        except Task.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)

    def create(self, request):
        """
        Create a new task.

        CANDIDATE TASK:
        - Accept initiator_document_id in the payload
        - Pass it to the service layer
        - Return the linked document in the response
        """
        serializer = CreateTaskSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        service = TaskService(request.user)

        # TODO: Candidate should extract and pass initiator_document_id
        # initiator_document_id = serializer.validated_data.get('initiator_document_id')

        task = service.create_task(
            task_name=serializer.validated_data['task_name'],
            task_description=serializer.validated_data.get('task_description', ''),
            task_assignees=serializer.validated_data['task_assignees'],
            expected_completion_date=serializer.validated_data['expected_completion_date'],
            source_type=serializer.validated_data.get('source_type', 1),
            # TODO: Candidate should pass initiator_document_id here
        )

        return Response(
            TaskReadSerializer(task).data,
            status=status.HTTP_201_CREATED
        )

    def update(self, request, pk=None):
        """Update a task."""
        serializer = UpdateTaskSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        service = TaskService(request.user)
        try:
            task = service.update_task(pk, **serializer.validated_data)
            return Response(TaskReadSerializer(task).data)
        except Task.DoesNotExist:
            return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)


class DocumentViewSet(viewsets.ViewSet):
    """
    ViewSet for document operations.

    Provides the paginated search endpoint for the typeahead dropdown.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """
        List/search documents for typeahead.

        Query params:
        - q: Search query (searches document_number, title, counterparty)
        - page: Page number (default 1)
        - page_size: Items per page (default 20)

        Returns paginated results sorted by latest creation date.
        """
        query = request.query_params.get('q', '')
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))

        service = DocumentService(request.user)
        result = service.search_documents(query, page, page_size)

        return Response({
            'results': DocumentListSerializer(result['results'], many=True).data,
            'total': result['total'],
            'page': result['page'],
            'page_size': result['page_size'],
            'total_pages': result['total_pages'],
            'has_next': result['has_next'],
            'has_previous': result['has_previous'],
        })

    def retrieve(self, request, pk=None):
        """Get a single document."""
        service = DocumentService(request.user)
        try:
            document = service.get_document(pk)
            return Response(DocumentListSerializer(document).data)
        except Document.DoesNotExist:
            return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)
