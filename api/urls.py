from django.urls import path

from api import views

urlpatterns = [
    path('operations/', views.OperationListApiView.as_view(), name='api-operations'),
    path('cars/', views.CarListApiView.as_view(), name='api-cars'),
    path('cars/<int:pk>/', views.CarDetailApiView.as_view(), name='api-car-detail'),
    path('protocols/', views.ProtocolListApiView.as_view(), name='api-protocols'),
    path('protocols/<int:pk>/', views.ProtocolDetailApiView.as_view(), name='api-protocol-detail'),
]
