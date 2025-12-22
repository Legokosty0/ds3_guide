from django.urls import path
from . import views

urlpatterns = [
    path('', views.ItemListView.as_view(), name='home'),
    path('items/<slug:slug>/', views.ItemDetailView.as_view(), name='item_detail'),
    path('category/<slug:slug>/', views.CategoryItemListView.as_view(), name='category_items'),
    path('location/<slug:slug>/', views.LocationItemListView.as_view(), name='location_items'),
    path('search/', views.SearchResultsView.as_view(), name='search_results'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('category-main/<slug:slug>/', views.MainCategoryView.as_view(), name='main_category'),
]