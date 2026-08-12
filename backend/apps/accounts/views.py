import logging
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import User
from .serializers import UserSerializer, UserBriefSerializer, LoginSerializer, ChangePasswordSerializer
from .permissions import IsAdminUser, IsAdminOrSelf

logger = logging.getLogger('apps.accounts')


class LoginView(APIView):
    """
    POST /api/auth/login/
    Authenticate with email + password, returns JWT access + refresh tokens.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)

        logger.info(f"User logged in: {user.email}")

        return Response({
            'success': True,
            'message': 'Login successful.',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user, context={'request': request}).data,
            }
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """
    POST /api/auth/logout/
    Blacklist the provided refresh token.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response({
                'success': False,
                'message': 'Refresh token is required.',
                'errors': [{'field': 'refresh', 'message': 'This field is required.'}]
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            logger.info(f"User logged out: {request.user.email}")
            return Response({'success': True, 'message': 'Logged out successfully.'})
        except TokenError as e:
            return Response({
                'success': False,
                'message': 'Invalid or expired token.',
                'errors': [{'field': 'refresh', 'message': str(e)}]
            }, status=status.HTTP_400_BAD_REQUEST)


class MeView(APIView):
    """
    GET /api/auth/me/         — Return current user profile
    PATCH /api/auth/me/       — Update current user profile
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user, context={'request': request})
        return Response({'success': True, 'data': serializer.data})

    def patch(self, request):
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'success': True, 'data': serializer.data, 'message': 'Profile updated.'})


class ChangePasswordView(APIView):
    """POST /api/auth/change-password/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        logger.info(f"Password changed for user: {request.user.email}")
        return Response({'success': True, 'message': 'Password changed successfully.'})


class UserViewSet(ModelViewSet):
    """
    /api/users/   — User management (Admin only for create/delete)
    """
    queryset = User.objects.filter(is_active=True).order_by('first_name', 'last_name')
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['role', 'department', 'is_active']
    search_fields = ['email', 'first_name', 'last_name', 'username', 'department']
    ordering_fields = ['first_name', 'last_name', 'email', 'date_joined', 'role']
    ordering = ['first_name']

    def get_permissions(self):
        if self.action in ['create', 'destroy']:
            return [IsAdminUser()]
        if self.action in ['update', 'partial_update']:
            return [IsAdminOrSelf()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'list':
            return UserBriefSerializer
        return UserSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        logger.info(f"New user created: {user.email} by {self.request.user.email}")

    def perform_destroy(self, instance):
        # Soft delete
        instance.is_active = False
        instance.save()
        logger.info(f"User deactivated: {instance.email} by {self.request.user.email}")

    @action(detail=False, methods=['get'])
    def brief(self, request):
        """GET /api/users/brief/ — List all users in brief format for dropdowns."""
        users = User.objects.filter(is_active=True).order_by('first_name')
        serializer = UserBriefSerializer(users, many=True, context={'request': request})
        return Response({'success': True, 'data': serializer.data})
