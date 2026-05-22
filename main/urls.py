from django.urls import path, include
from rest_framework.routers import SimpleRouter

from . import views


router = SimpleRouter()
router.register(r'articles', views.ArticlesAPIViewSet, basename='articles')
router.register(r'authors', views.AuthorsAPIViewSet, basename='authors')

urlpatterns = [
    path('api/v1/', include(router.urls)),
    path('api/register/', views.RegisterAPIView.as_view(), name='register'),
    # path('articles/api/v1', views.ArticlesListCreateAPIView.as_view(), name='list_create'),
    # path('articles/api/v1/<int:pk>', views.ArticlesUpdateAPIView.as_view(), name='update'),
    # path('articles_delete/api/v1/<int:pk>', views.ArticlesDeleteAPIView.as_view(), name='delete'),
]
