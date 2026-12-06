from django.urls import path

from catalog import views

urlpatterns = [
    path('', views.CatalogView.as_view(), name='catalog'),
    path('mechanics/', views.MechanicListView.as_view(), name='mechanics'),
]
