from django.urls import path

from protocols import views

urlpatterns = [
    path('', views.ProtocolListView.as_view(), name='protocol-list'),
    path('car/<int:car_pk>/add/', views.ProtocolCreateView.as_view(), name='protocol-add'),
    path('<int:pk>/', views.ProtocolDetailView.as_view(), name='protocol-detail'),
    path('<int:pk>/pdf/', views.ProtocolPdfView.as_view(), name='protocol-pdf'),
    path('<int:pk>/edit/', views.ProtocolEditView.as_view(), name='protocol-edit'),
    path('<int:pk>/delete/', views.ProtocolDeleteView.as_view(), name='protocol-delete'),
    path('<int:protocol_pk>/parts/add/', views.PartCreateView.as_view(), name='part-add'),
    path('parts/<int:pk>/delete/', views.PartDeleteView.as_view(), name='part-delete'),
    path('recommendations/car/<int:car_pk>/add/', views.RecommendationCreateView.as_view(), name='recommendation-add'),
    path('recommendations/<int:pk>/edit/', views.RecommendationEditView.as_view(), name='recommendation-edit'),
    path('recommendations/<int:pk>/delete/', views.RecommendationDeleteView.as_view(), name='recommendation-delete'),
]
