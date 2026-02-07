from django.urls import path
from .views import scrape_board

urlpatterns = [
    path('scrape-board/', scrape_board, name='scrape-board'),  # ✅ Changed to match your app
]