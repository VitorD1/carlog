from django.urls import path

from appointments import views

urlpatterns = [
    path('', views.AppointmentListView.as_view(), name='appointment-list'),
    path('add/', views.AppointmentCreateView.as_view(), name='appointment-add'),
    path('<int:pk>/edit/', views.AppointmentEditView.as_view(), name='appointment-edit'),
    path('<int:pk>/delete/', views.AppointmentDeleteView.as_view(), name='appointment-delete'),
    path('<int:pk>/<str:status>/', views.AppointmentStatusView.as_view(), name='appointment-status'),
]
