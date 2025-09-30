from django.urls import path

from . import views

urlpatterns = [
    path('', views.patterns_list, name='patterns_list'),
    path('logout/', views.logout_view, name='logout'),
    path('<int:pk>/', views.pattern_view, name='pattern_view'),
]