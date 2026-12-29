from django.shortcuts import render,redirect
from .models import Product
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required

@login_required
def product_list(request):
    products = Product.objects.all()
    low_stock_products = products.filter(quantity__lt=5)
    total_products = products.count()
    total_stock = sum(product.quantity for product in products)
    total_value = sum(product.price * product.quantity for product in products)
    search_query = request.GET.get('search', '')

    if search_query:
        products = products.filter(name__icontains=search_query)
    stock_status = request.GET.get('stock_status', '')

    if stock_status == 'in_stock':
        products = products.filter(quantity__gte=5)

    elif stock_status == 'low_stock':
        products = products.filter(quantity__gt=0, quantity__lt=5)

    elif stock_status == 'out_stock':
        products = products.filter(quantity=0)
    return render(request, 'products/product_list.html', {
        'products': products,
        'total_products': total_products,
        'total_stock': total_stock,
        'total_value': total_value,
        'low_stock_products': low_stock_products,
        'search_query': search_query,
        'stock_status': stock_status,
    })

def edit_product(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        description = request.POST.get('description')

        product.name = name
        product.price = price
        product.quantity = quantity
        product.description = description

        product.save()

        messages.success(request, 'Product updated successfully!')
        return redirect('product_list')

    return render(request, 'products/edit_product.html', {
        'product': product
    })
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id)

    product.delete()

    messages.success(request, 'Product deleted successfully!')
    return redirect('product_list')

@login_required
def add_product(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        description = request.POST.get('description')

        if not name.strip():
            messages.error(request, 'Product name cannot be empty!')
            return render(request, 'products/add_product.html', {
            'name': name,
            'price': price,
            'quantity': quantity,
            'description': description
        })


        try:
            if float(price)<=0:
                raise ValueError
        except ValueError:
            messages.error(request, 'Price must be a valid number and cannot be negative!')
            return render(request, 'products/add_product.html', {
                'name': name,
                'price': price,
                'quantity': quantity,
                'description': description
            })
        try:
            if int(quantity) <=0:
                raise ValueError
        except ValueError:
            messages.error(request, 'Quantity must be a valid number and cannot be negative!')
            return render(request, 'products/add_product.html', {
                'name': name,
                'price': price,
                'quantity': quantity,
                'description': description
            })

        Product.objects.create(
            name=name,
            price=price,
            quantity=quantity,
            description=description
        )

        messages.success(request, 'Product added successfully!')
        return redirect('product_list')

    return render(request, 'products/add_product.html')

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'This username is already taken!')
            return render(request, 'products/register.html',{
                'username':username
            })

        User.objects.create_user(username=username, password=password)
        messages.success(request, 'Account created successfully!')
        return redirect('register')

    return render(request, 'products/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('product_list')
        else:
            messages.error(request, 'Invalid username or password!')
    return render(request, 'products/login.html')

def user_logout(request):
    logout(request)
    return redirect('login')


