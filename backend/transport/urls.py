from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CraneRequestViewSet,
    CustomAuthToken,
    JointRequestViewSet,
    TransportRequestViewSet,
    UserViewSet,
)

router = DefaultRouter()
router.register(r'requests', TransportRequestViewSet)
router.register(r'crane-requests', CraneRequestViewSet, basename='cranerequest')
router.register(r'users', UserViewSet)
router.register(r'joint_requests', JointRequestViewSet)

urlpatterns = [
    path('auth/login/', CustomAuthToken.as_view(), name='api_token_auth'),
    path('', include(router.urls)),
]
