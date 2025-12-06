from django.shortcuts import render, redirect, get_object_or_404
from django.views import generic
from django.db.models import Q
from django.contrib import messages
from .models import Product, ProductCategory, ProductTag, ProductSearchLog
from .forms import CommentForm
from django.shortcuts import get_object_or_404
from django.db import models
from django.urls import reverse
from django.db.models import Case, When


# ---------------- show all products ----------------------
class ProductCategoryView(generic.ListView):
    model = Product
    template_name = 'products/products.html'
    context_object_name = 'products'
    paginate_by = 12
    page_name = "فروشگاه"
    def get(self, request, *args, **kwargs):
        category = ProductCategory.objects.filter(slug=self.kwargs.get('slug')).first()
        if category and not category.parent_category:
            return super().get(request, *args, **kwargs)
        else:
            return redirect('main:home')

    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_name"] = self.page_name
        context["top_products"] = self.get_queryset().order_by('-views')[:4]
        context["products_count"] = self.get_queryset().count()
        product_filter = self.request.GET.get('product', None)
        context["top_tags"] = ProductTag.objects.all().order_by('-views')[:20]

        filtered_category_slug = self.request.GET.get('category', self.kwargs['slug'])
        if filtered_category_slug:
            category = ProductCategory.objects.filter(Q(slug=filtered_category_slug)).first()
            if category:
                category.increment_views()
                context["filtered_category"] = category
                context["filtered_category_description"] = category.description

        filtered_product = Product.objects.filter(Q(slug=product_filter)).first()
        if filtered_product:
            context["filtered_product"] = filtered_product
            context["filtered_product_tags"] = filtered_product.tags.all().order_by('-views')
            
        category_filter = self.request.GET.get('category', self.kwargs['slug'])
        
        if category_filter:
            category = get_object_or_404(ProductCategory, slug=category_filter)
            context['category'] = category
            
        return context
   
    def get_queryset(self):
        slug = self.kwargs['slug']
        queryset = self.model.published.filter(product_categories__parent_category__slug=slug)
        is_available = self.request.GET.get('is_available', None)
        product_type = self.request.GET.get('product_type', None)
        min_price = self.request.GET.get('min_price', None)
        max_price = self.request.GET.get('max_price', None)
        category_filter = self.request.GET.get('category', None)
        tag_filter = self.request.GET.get('tag', None)
        search_filter = self.request.GET.get('search', None)
        order_by = self.request.GET.get('order_by', None)

        if is_available == 'True':
            queryset = queryset.filter(Q(single_stock__gt=0) | Q(pack_stock__gt=0))
        elif is_available == 'False':
            queryset = queryset.filter(Q(single_stock=0) | Q(pack_stock=0))

        if is_available is None :
            # Use Django's Case and When to sort available products first
            queryset = queryset.annotate(
                available_stock=Case(
                    When(single_stock__gt=0, then=1),
                    When(pack_stock__gt=0, then=1),
                    default=0,
                    output_field=models.IntegerField(),
                )
            ).order_by('-available_stock')

        if min_price == '' or min_price is None:
            min_price = 0
        if max_price == '' or max_price is None:
            max_price = 900000000000

        if not product_type:
            queryset = queryset.filter(
                Q(single_price__gte=min_price, single_price__lte=max_price) |
                Q(pack_price__gte=min_price, pack_price__lte=max_price)
            )

        elif product_type == 'single':
            queryset = queryset.filter(single_stock__gt=0)

            if min_price:
                queryset = queryset.filter(single_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(single_price__lte=max_price)

        elif product_type == 'pack':
            queryset = queryset.filter(pack_stock__gt=0)

            if min_price:
                queryset = queryset.filter(pack_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(pack_price__lte=max_price)

        
        if category_filter:
            category = ProductCategory.objects.filter(Q(slug=category_filter)).first()
            if category:
                category.increment_views()
                queryset = queryset.filter(Q(product_categories=category) | Q(product_categories__parent_category=category))

        if tag_filter:
            tag = ProductTag.objects.filter(Q(slug=tag_filter)).first()
            if tag:
                tag.increment_views()
                queryset = queryset.filter(tags=tag)

        if search_filter:
            ProductSearchLog.objects.create(body=search_filter)
            queryset = queryset.filter(Q(title__icontains=search_filter))

        
        # Order by options
        if order_by == 'by_top_new':
            queryset = queryset.order_by('-created_at')
        elif order_by == 'by_top_sell':
            queryset = queryset.annotate(total_sold=models.Sum('order_items__quantity'))
            queryset = queryset.order_by('-total_sold')
        elif order_by == 'by_top_view':
            queryset = queryset.order_by('-views')
        elif order_by == 'by_order_name':
            queryset = queryset.order_by('title')
        elif order_by == 'by_less_price':
            queryset = queryset.order_by('single_price', 'pack_price')
        elif order_by == 'by_high_price':
            queryset = queryset.order_by('-single_price', '-pack_price')
        elif order_by == 'by_high_stock':
            queryset = queryset.order_by('-single_stock', '-pack_stock')

        return queryset


class ProductCategoryView2(generic.ListView):
    model = Product
    template_name = 'products/products.html'
    context_object_name = 'products'
    paginate_by = 12
    page_name = "فروشگاه"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_name"] = self.page_name
        context["top_products"] = self.get_queryset().order_by('-views')[:4]
        context["products_count"] = self.get_queryset().count()
        product_filter = self.request.GET.get('product', None)
        context["top_tags"] = ProductTag.objects.all().order_by('-views')[:20]

        filtered_category_slug = self.request.GET.get('category', self.kwargs['base_cat_slug'])
        if filtered_category_slug:
            category = ProductCategory.objects.filter(Q(slug=filtered_category_slug)).first()
            if category:
                category.increment_views()
                context["filtered_category"] = category
                context["filtered_category_description"] = category.description

        filtered_product = Product.objects.filter(Q(slug=product_filter)).first()
        if filtered_product:
            context["filtered_product"] = filtered_product
            context["filtered_product_tags"] = filtered_product.tags.all().order_by('-views')
            
        category_filter = self.request.GET.get('category', self.kwargs['base_cat_slug'])
        sub_category_filter = self.request.GET.get('sub_category', self.kwargs['cat_slug'])
        print(sub_category_filter)
        
        if category_filter:
            category = get_object_or_404(ProductCategory, slug=category_filter)
            context['category'] = category
            
            
        if sub_category_filter:
            sub_category = get_object_or_404(ProductCategory, slug=sub_category_filter)
            context['sub_category'] = sub_category
            context['filtered_subcategory_description'] = sub_category.description

        return context
   
    def get_queryset(self):
        queryset = self.model.published.all()
        is_available = self.request.GET.get('is_available', None)
        product_type = self.request.GET.get('product_type', None)
        min_price = self.request.GET.get('min_price', None)
        max_price = self.request.GET.get('max_price', None)
        category_filter = self.request.GET.get('category', None)
        sub_category_filter = self.request.GET.get('sub_category', self.kwargs['cat_slug'])
        tag_filter = self.request.GET.get('tag', None)
        search_filter = self.request.GET.get('search', None)
        order_by = self.request.GET.get('order_by', None)

        if is_available == 'True':
            queryset = queryset.filter(Q(single_stock__gt=0) | Q(pack_stock__gt=0))
        elif is_available == 'False':
            queryset = queryset.filter(Q(single_stock=0) | Q(pack_stock=0))
        if is_available is None :
            # Use Django's Case and When to sort available products first
            queryset = queryset.annotate(
                available_stock=Case(
                    When(single_stock__gt=0, then=1),
                    When(pack_stock__gt=0, then=1),
                    default=0,
                    output_field=models.IntegerField(),
                )
            ).order_by('-available_stock')

        if min_price == '' or min_price is None:
            min_price = 0
        if max_price == '' or max_price is None:
            max_price = 900000000000

        if not product_type:
            queryset = queryset.filter(
                Q( single_price__gte=min_price, single_price__lte=max_price) |
                Q( pack_price__gte=min_price, pack_price__lte=max_price)
            )

        elif product_type == 'single':
            queryset = queryset.filter(single_stock__gt=0)

            if min_price:
                queryset = queryset.filter(single_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(single_price__lte=max_price)

        elif product_type == 'pack':
            queryset = queryset.filter(pack_stock__gt=0)

            if min_price:
                queryset = queryset.filter(pack_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(pack_price__lte=max_price)

        
        if category_filter:
            category = ProductCategory.objects.filter(Q(slug=category_filter)).first()
            if category:
                category.increment_views()
                queryset = queryset.filter(Q(product_categories=category) | Q(product_categories__parent_category=category))

        if sub_category_filter:
            sub_category = ProductCategory.objects.filter(Q(slug=sub_category_filter)).first()
            if sub_category:
                sub_category.increment_views()
                queryset = queryset.filter(Q(product_categories=sub_category))

        if tag_filter:
            tag = ProductTag.objects.filter(Q(slug=tag_filter)).first()
            if tag:
                tag.increment_views()
                queryset = queryset.filter(tags=tag)

        if search_filter:
            ProductSearchLog.objects.create(body=search_filter)
            queryset = queryset.filter(Q(title__icontains=search_filter))

        
        # Order by options
        if order_by == 'by_top_new':
            queryset = queryset.order_by('-created_at')
        elif order_by == 'by_top_sell':
            queryset = queryset.annotate(total_sold=models.Sum('order_items__quantity'))
            queryset = queryset.order_by('-total_sold')
        elif order_by == 'by_top_view':
            queryset = queryset.order_by('-views')
        elif order_by == 'by_order_name':
            queryset = queryset.order_by('title')
        elif order_by == 'by_less_price':
            queryset = queryset.order_by('single_price', 'pack_price')
        elif order_by == 'by_high_price':
            queryset = queryset.order_by('-single_price', '-pack_price')
        elif order_by == 'by_high_stock':
            queryset = queryset.order_by('-single_stock', '-pack_stock')

        return queryset

   
class ProductCategoryView3(generic.ListView):
    model = Product
    template_name = 'products/products.html'
    context_object_name = 'products'
    paginate_by = 12
    page_name = "فروشگاه"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_name"] = self.page_name
        context["top_products"] = self.get_queryset().order_by('-views')[:4]
        context["products_count"] = self.get_queryset().count()
        product_filter = self.request.GET.get('product', None)
        context["top_tags"] = ProductTag.objects.all().order_by('-views')[:20]

        filtered_category_slug = self.request.GET.get('category', self.kwargs['base_cat_slug'])
        if filtered_category_slug:
            category = ProductCategory.objects.filter(Q(slug=filtered_category_slug)).first()
            if category:
                category.increment_views()
                context["filtered_category"] = category
                context["filtered_category_description"] = category.description

        filtered_product = Product.objects.filter(Q(slug=product_filter)).first()
        if filtered_product:
            context["filtered_product"] = filtered_product
            context["filtered_product_tags"] = filtered_product.tags.all().order_by('-views')
            
        category_filter = self.request.GET.get('category', self.kwargs['base_cat_slug'])
        sub_category_filter = self.request.GET.get('sub_category', self.kwargs['cat_slug'])
        sub_sub_category_filter = self.request.GET.get('sub_sub_category', self.kwargs['sub_cat_slug']) 
        
        if category_filter:
            category = get_object_or_404(ProductCategory, slug=category_filter)
            context['category'] = category
            
        if sub_category_filter:
            sub_category = get_object_or_404(ProductCategory, slug=sub_category_filter)
            context['sub_category'] = sub_category
            context['filtered_subcategory_description'] = sub_category.description

        if sub_sub_category_filter: 
            sub_sub_category = get_object_or_404(ProductCategory, slug=sub_sub_category_filter)
            context['sub_sub_category'] = sub_sub_category
            context['filtered_sub_subcategory_description'] = sub_sub_category.description

        return context
   
    def get_queryset(self):
        queryset = self.model.published.all()
        is_available = self.request.GET.get('is_available', None)
        product_type = self.request.GET.get('product_type', None)
        min_price = self.request.GET.get('min_price', None)
        max_price = self.request.GET.get('max_price', None)
        category_filter = self.request.GET.get('category', None)
        sub_category_filter = self.request.GET.get('sub_category', None)
        sub_sub_category_filter = self.request.GET.get('sub_sub_category', self.kwargs['sub_cat_slug'])  # Add this line
        tag_filter = self.request.GET.get('tag', None)
        search_filter = self.request.GET.get('search', None)
        order_by = self.request.GET.get('order_by', None)

        if is_available == 'True':
            queryset = queryset.filter(Q(single_stock__gt=0) | Q(pack_stock__gt=0))
        elif is_available == 'False':
            queryset = queryset.filter(Q(single_stock=0) | Q(pack_stock=0))
        if is_available is None :
            # Use Django's Case and When to sort available products first
            queryset = queryset.annotate(
                available_stock=Case(
                    When(single_stock__gt=0, then=1),
                    When(pack_stock__gt=0, then=1),
                    default=0,
                    output_field=models.IntegerField(),
                )
            ).order_by('-available_stock')

        if min_price == '' or min_price is None:
            min_price = 0
        if max_price == '' or max_price is None:
            max_price = 900000000000

        if not product_type:
            queryset = queryset.filter(
                Q(single_price__gte=min_price, single_price__lte=max_price) |
                Q(pack_price__gte=min_price, pack_price__lte=max_price)
            )

        elif product_type == 'single':
            queryset = queryset.filter(single_stock__gt=0)

            if min_price:
                queryset = queryset.filter(single_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(single_price__lte=max_price)

        elif product_type == 'pack':
            queryset = queryset.filter(pack_stock__gt=0)

            if min_price:
                queryset = queryset.filter(pack_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(pack_price__lte=max_price)
        
        if category_filter:
            category = ProductCategory.objects.filter(Q(slug=category_filter)).first()
            if category:
                category.increment_views()
                queryset = queryset.filter(Q(product_categories=category) | Q(product_categories__parent_category=category))

        if sub_category_filter:
            sub_category = ProductCategory.objects.filter(Q(slug=sub_category_filter)).first()
            if sub_category:
                sub_category.increment_views()
                queryset = queryset.filter(Q(product_categories=sub_category))

        if sub_sub_category_filter: 
            sub_sub_category = ProductCategory.objects.filter(Q(slug=sub_sub_category_filter)).first()
            if sub_sub_category:
                sub_sub_category.increment_views()
                queryset = queryset.filter(Q(product_categories=sub_sub_category))

        if tag_filter:
            tag = ProductTag.objects.filter(Q(slug=tag_filter)).first()
            if tag:
                tag.increment_views()
                queryset = queryset.filter(tags=tag)

        if search_filter:
            ProductSearchLog.objects.create(body=search_filter)
            queryset = queryset.filter(Q(title__icontains=search_filter))

        
        # Order by options
        if order_by == 'by_top_new':
            queryset = queryset.order_by('-created_at')
        elif order_by == 'by_top_sell':
            queryset = queryset.annotate(total_sold=models.Sum('order_items__quantity'))
            queryset = queryset.order_by('-total_sold')
        elif order_by == 'by_top_view':
            queryset = queryset.order_by('-views')
        elif order_by == 'by_order_name':
            queryset = queryset.order_by('title')
        elif order_by == 'by_less_price':
            queryset = queryset.order_by('single_price', 'pack_price')
        elif order_by == 'by_high_price':
            queryset = queryset.order_by('-single_price', '-pack_price')
        elif order_by == 'by_high_stock':
            queryset = queryset.order_by('-single_stock', '-pack_stock')

        return queryset

     
class ProductView(generic.ListView):
    model = Product
    template_name = 'products/products.html'
    context_object_name = 'products'
    paginate_by = 12
    page_name = "فروشگاه"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)


        context["page_name"] = self.page_name
        context["top_products"] = self.get_queryset().order_by('-views')[:4]
        context["products_count"] = self.get_queryset().count()
        product_filter = self.request.GET.get('product', None)
        context["top_tags"] = ProductTag.objects.all().order_by('-views')[:20]

        filtered_category_slug = self.request.GET.get('category', None)
        if filtered_category_slug:
            category = ProductCategory.objects.filter(Q(slug=filtered_category_slug)).first()
            if category:
                category.increment_views()
                context["filtered_category"] = category
                context["filtered_category_description"] = category.description

        filtered_product = Product.objects.filter(Q(slug=product_filter)).first()
        if filtered_product:
            context["filtered_product"] = filtered_product
            context["filtered_product_tags"] = filtered_product.tags.all().order_by('-views')
            
        category_filter = self.request.GET.get('category', None)
        sub_category_filter = self.request.GET.get('sub_category', None)
        
        if category_filter:
            category = get_object_or_404(ProductCategory, slug=category_filter)
            context['category'] = category
            
            
        if sub_category_filter:
            sub_category = get_object_or_404(ProductCategory, slug=sub_category_filter)
            context['sub_category'] = category
        return context
   
    def get_queryset(self):
        queryset = self.model.published.all()
        is_available = self.request.GET.get('is_available', None)
        product_type = self.request.GET.get('product_type', None)
        min_price = self.request.GET.get('min_price', None)
        max_price = self.request.GET.get('max_price', None)
        category_filter = self.request.GET.get('category', None)
        tag_filter = self.request.GET.get('tag', None)
        search_filter = self.request.GET.get('search', None)
        order_by = self.request.GET.get('order_by', None)

        if is_available == 'True':
            queryset = queryset.filter(Q(single_stock__gt=0) | Q(pack_stock__gt=0))
        elif is_available == 'False':
            queryset = queryset.filter(Q(single_stock=0) | Q(pack_stock=0))

        if is_available is None :
            # Use Django's Case and When to sort available products first
            queryset = queryset.annotate(
                available_stock=Case(
                    When(single_stock__gt=0, then=1),
                    When(pack_stock__gt=0, then=1),
                    default=0,
                    output_field=models.IntegerField(),
                )
            ).order_by('-available_stock')


        if min_price == '' or min_price is None:
            min_price = 0
        if max_price == '' or max_price is None:
            max_price = 900000000000

        if not product_type:
            queryset = queryset.filter(
                Q( single_price__gte=min_price, single_price__lte=max_price) |
                Q(pack_price__gte=min_price, pack_price__lte=max_price)
            )

        elif product_type == 'single':
            queryset = queryset.filter(single_stock__gt=0)

            if min_price:
                queryset = queryset.filter(single_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(single_price__lte=max_price)

        elif product_type == 'pack':
            queryset = queryset.filter(pack_stock__gt=0)

            if min_price:
                queryset = queryset.filter(pack_price__gte=min_price)
            if max_price:
                queryset = queryset.filter(pack_price__lte=max_price)

        
        if category_filter:
            category = ProductCategory.objects.filter(Q(slug=category_filter)).first()
            if category:
                category.increment_views()
                queryset = queryset.filter(Q(product_categories=category) | Q(product_categories__parent_category=category))

        if tag_filter:
            tag = ProductTag.objects.filter(Q(slug=tag_filter)).first()
            if tag:
                tag.increment_views()
                queryset = queryset.filter(tags=tag)

        if search_filter:
            ProductSearchLog.objects.create(body=search_filter)
            queryset = queryset.filter(Q(title__icontains=search_filter))

        
        # Order by options
        if order_by == 'by_top_new':
            queryset = queryset.order_by('-created_at')
        elif order_by == 'by_top_sell':
            queryset = queryset.annotate(total_sold=models.Sum('order_items__quantity'))
            queryset = queryset.order_by('-total_sold')
        elif order_by == 'by_top_view':
            queryset = queryset.order_by('-views')
        elif order_by == 'by_order_name':
            queryset = queryset.order_by('title')
        elif order_by == 'by_less_price':
            queryset = queryset.order_by('single_price', 'pack_price')
        elif order_by == 'by_high_price':
            queryset = queryset.order_by('-single_price', '-pack_price')
        elif order_by == 'by_high_stock':
            queryset = queryset.order_by('-single_stock', '-pack_stock')

        return queryset


# ---------------- show details of product ----------------------
class ProductDetailView(generic.DetailView):
    form_class = CommentForm
    template_name = 'products/product_details.html'

    
    def get(self, request, slug):
        if slug == 'blog':
            return redirect("article:articles")
        product = get_object_or_404(Product, slug=slug)
        comments = product.comments.filter(active=True)
        comment_form = self.form_class()
        product.increment_views()

        if product.product_categories.exists():
            category = product.product_categories.first()
            category.increment_views()


        return self.render_with_context(
                    request,
                    product,
                    comments,
                    comment_form,
                
                )
    def post(self, request, slug):
        product = get_object_or_404(Product, slug=slug)
        comments = product.comments.filter(active=True)
        print("Comments:", comments)

        comment_form = self.form_class(request.POST)
        new_comment = None
        


        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.product = product
            new_comment.rating = request.POST.get('rating')
            if request.user.is_authenticated:
                new_comment.created_by = request.user
                
            new_comment.save()
            comment_form = self.form_class()
            messages.success(request, 'پیام شما با موفقیت ارسال شد و پس از بازبینی منتشر می شود')
            comments = product.comments.filter(active=True)


        else:
                messages.error(request, 'متاسفانه ارسال پیام شما با مشکل مواجه شد لطفا دوباره تلاش کنید')


        return self.render_with_context(request, product, comments, comment_form, new_comment)

    def render_with_context(self, request, product, comments, comment_form, new_comment=None):
        context = self.get_context_data(product, comments, comment_form, new_comment)
        return render(request, self.template_name, context)

    def get_context_data(self, product, comments, comment_form, new_comment=None):
        context = {
            'product': product,
            'comments': comments,
            'comment_form': comment_form,
            'products': Product.objects.all().order_by('-views')[:20],
            'product_categories': product.product_categories.all(),
            'related_products': product.related_products.all(),
        }
        if new_comment is not None:
            context['new_comment'] = new_comment
        return context


class TagView(generic.ListView):
    model = Product
    template_name = 'products/products.html'
    context_object_name = 'products'
    paginate_by = 12
    page_name = "فروشگاه"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_name"] = self.page_name
        context["products_count"] = self.get_queryset().count()
        context["top_tags"] = ProductTag.objects.all().order_by('-views')[:20]

        if context["products_count"] == 0:
            context["products"] = Product.objects.all().order_by('-views')
        else:
            context["top_products"] = self.get_queryset().order_by('-views')[:4]

        tag_name = self.kwargs.get('tagname')
        filtered_tag = ProductTag.objects.filter(slug=tag_name).first()
        if filtered_tag:
            filtered_tag.increment_views()
            context["filtered_tag"] = filtered_tag

        return context

    def get_queryset(self):
        queryset = self.model.published.all()

        tag_name = self.kwargs.get('tagname')
        filtered_tag = ProductTag.objects.filter(slug=tag_name).first()
        if filtered_tag:
            filtered_tag.increment_views()
            queryset = queryset.filter(tags=filtered_tag)

        return queryset

    def dispatch(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        if queryset.count() == 0:
            return redirect(reverse('products:products'))
        return super().dispatch(request, *args, **kwargs)
    