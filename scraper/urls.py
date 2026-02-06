from django.urls import path
from .views import scrape_board

urlpatterns = [
    path('scrape/', scrape_board, name='scrape'),
]
