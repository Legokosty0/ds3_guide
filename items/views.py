# guide/views.py  (или items/views.py, если настаиваете на этом имени)

from django.views.generic import ListView, DetailView, TemplateView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from .models import Item, Category, Location, Comment
from .forms import CommentForm


class ItemListView(ListView):
    model = Category
    template_name = 'items/home.html'
    context_object_name = 'main_categories'
    
    def get_queryset(self):
        # Получаем только основные категории (без родителя)
        return Category.objects.filter(parent=None).order_by('name')


class ItemDetailView(DetailView):
    model = Item
    template_name = 'items/item_detail.html'
    context_object_name = 'item'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = self.object.comments.all().order_by('-created_at')
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.item = self.object
            comment.save()
            return redirect(self.object.get_absolute_url())
        return self.get(request, *args, **kwargs)


class CategoryItemListView(ListView):
    template_name = 'items/category_items.html'
    context_object_name = 'items'
    paginate_by = 10

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        # Получаем все подкатегории + саму категорию
        subcategories = self.category.children.all()
        category_ids = [self.category.id] + list(subcategories.values_list('id', flat=True))
        return Item.objects.filter(category_id__in=category_ids).order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


class LocationItemListView(ListView):
    template_name = 'items/location_items.html'
    context_object_name = 'items'
    paginate_by = 10

    def get_queryset(self):
        self.location = get_object_or_404(Location, slug=self.kwargs['slug'])
        return Item.objects.filter(location=self.location).order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['location'] = self.location
        return context


class SearchResultsView(ListView):
    model = Item
    template_name = 'items/search_results.html'
    context_object_name = 'items'

    def get_queryset(self):
        query = self.request.GET.get('q')
        if query:
            return Item.objects.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(how_to_get__icontains=query) |
                Q(location__name__icontains=query) |
                Q(category__name__icontains=query) |
                Q(category__parent__name__icontains=query)
            ).distinct()
        return Item.objects.none()


class AboutView(TemplateView):
    template_name = 'items/about.html'

class MainCategoryView(ListView):
    template_name = 'items/main_category.html'
    context_object_name = 'subcategories'

    def get_queryset(self):
        self.main_cat = get_object_or_404(Category, slug=self.kwargs['slug'], parent=None)
        return self.main_cat.children.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['main_category'] = self.main_cat
        # Показываем предметы, относящиеся ко всей категории (включая подкатегории)
        category_ids = [self.main_cat.id] + list(self.main_cat.children.values_list('id', flat=True))
        context['items'] = Item.objects.filter(
            category_id__in=category_ids
        ).distinct()[:10]
        return context   