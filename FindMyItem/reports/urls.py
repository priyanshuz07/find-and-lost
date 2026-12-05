from django.urls import path

from . import views


urlpatterns = [
    path("", views.report_list, name="report_list"),
    path("create/<str:kind>/", views.report_create, name="report_create"),
    path("<int:pk>/", views.report_detail, name="report_detail"),
    path("<int:pk>/edit/", views.report_edit, name="report_edit"),
    path("<int:pk>/delete/", views.report_delete, name="report_delete"),
    path("<int:pk>/resolve/", views.report_resolve, name="report_resolve"),
]
