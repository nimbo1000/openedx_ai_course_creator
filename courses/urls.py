from django.urls import path
from . import views

urlpatterns = [
    path('', views.CourseListView.as_view(), name='course_list'),
    path('create/', views.CourseCreateView.as_view(), name='course_create'),
    path('<int:pk>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('<int:course_id>/modify-ai/', views.modify_curriculum_ai, name='modify_curriculum_ai'),
    path('<int:course_id>/save-manual/', views.save_curriculum_manual, name='save_curriculum_manual'),
    path('<int:course_id>/export-openedx/', views.export_to_openedx, name='export_to_openedx'),
    path('<int:pk>/settings/', views.CourseSettingsView.as_view(), name='course_settings'),
] 