from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from cats.views import HealthView, SpyCatViewSet, MissionViewSet, TargetViewSet

router = DefaultRouter()
router.register(r'cats', SpyCatViewSet, basename='cats')
router.register(r'missions', MissionViewSet, basename='missions')

nested = NestedDefaultRouter(router, r'missions', lookup='mission')
nested.register(r'targets', TargetViewSet, basename='mission-targets')

target_detail = TargetViewSet.as_view({
    'get': 'retrieve',
    'patch': 'partial_update',
})

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
    path('api/health/', HealthView.as_view(), name='health'),

    path('api/', include(router.urls)),
    path('api/', include(nested.urls)),
    path('api/missions/<int:mission_pk>/targets/<int:pk>/', target_detail, name='mission-target-detail'),
]
