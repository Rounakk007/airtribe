from django.urls import path

from apps.emails.views import EmailDetailView, EmailFetchView, EmailListView

app_name = "emails"

urlpatterns = [
    path("", EmailListView.as_view(), name="email_list"),
    path("fetch/", EmailFetchView.as_view(), name="email_fetch"),
    path("<uuid:pk>/", EmailDetailView.as_view(), name="email_detail"),
]
