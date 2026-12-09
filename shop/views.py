
import json

from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Case, When, IntegerField

from .models import *
from shop.form import CustomUserForm



def home(request):
    products = Product.objects.filter(trendind=1)
    recently_viewed = request.session.get('recently_viewed', [])
    if recently_viewed:
        products = products.order_by(
            Case(
                *[
                    When(id=product_id, then=position)
                    for position, product_id in enumerate(recently_viewed)
                ],
                default=len(recently_viewed),
                output_field=IntegerField()
            )
        )
    return render(request, 'shop/index.html', {
        "products": products
    })


def cart_page(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user)
        return render(request, 'shop/cart.html', {
            "cart": cart
        })
    else:
        return redirect("/")


def add_to_cart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.user.is_authenticated:
            try:
                data = json.loads(request.body)
                product_qty = int(data['product_qty'])
                product_id = data['pid']
                if product_qty < 1 or product_qty > 10:
                    return JsonResponse({
                        'status': 'Enter quantity between 1 and 10'
                    })
                product_status = Product.objects.get(id=product_id)
                if Cart.objects.filter(
                    user=request.user,
                    product_id=product_id
                ).exists():
                    return JsonResponse({
                        'status': 'Product Already in Cart'
                    })
                else:
                    if product_status.quantity >= product_qty:
                        Cart.objects.create(
                            user=request.user,
                            product_id=product_id,
                            product_qty=product_qty
                        )
                        return JsonResponse({
                            'status': 'Product Added to Cart'
                        })
                    else:
                        return JsonResponse({
                            'status': 'Product Stock Not Available'
                        })
            except Product.DoesNotExist:
                return JsonResponse({
                    'status': 'Product Not Found'
                })
            except (ValueError, KeyError, TypeError, json.JSONDecodeError):
                return JsonResponse({
                    'status': 'Invalid Product Details'
                })
        else:
            return JsonResponse({
                'status': 'Login to Add Cart'
            })
    return JsonResponse({
        'status': 'Invalid Access'
    })


def remove_card(request, id):
    if request.user.is_authenticated:
        cartitem = Cart.objects.filter(
            id=id,
            user=request.user
        ).first()
        if cartitem:
            cartitem.delete()
            messages.success(request, "Product Removed Successfully")
        else:
            messages.error(request, "Cart Item Not Found")
    return redirect('/cart/')


def fav_cart(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({
                'status': 'Please Login First'
            }, status=401)
        try:
            data = json.loads(request.body)
            product_id = data.get('pid')
            print("Received Product ID:", product_id)
            if not product_id:
                return JsonResponse({
                    'status': 'Product ID is missing'
                }, status=400)
            product = Product.objects.filter(
                id=product_id
            ).first()
            if product is None:
                return JsonResponse({
                    'status': 'Product not found'
                }, status=404)
            check = Favourite.objects.filter(
                user=request.user,
                product=product
            ).first()
            if check:
                return JsonResponse({
                    'status': 'Already in Favourite'
                })
            Favourite.objects.create(
                user=request.user,
                product=product
            )
            return JsonResponse({
                'status': 'Added to Favourite'
            })
        except Exception as e:
            print("Favourite Error:", e)
            return JsonResponse({
                'status': 'Something went wrong'
            }, status=500)
    return JsonResponse({
        'status': 'Invalid Access'
    }, status=400)


def fav_page(request):
    favourite = Favourite.objects.filter(user=request.user)
    return render(request, 'shop/favourite.html', {
        'favourite': favourite
    })


def logout_page(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, "Logout Successfully")
    return redirect("/")


def login_page(request):
    if request.user.is_authenticated:
        return redirect("/")
    if request.method == "POST":
        name = request.POST.get('username')
        pwd = request.POST.get('password')
        user = authenticate(
            request,
            username=name,
            password=pwd
        )
        if user is not None:
            login(request, user)
            messages.success(request, "Login Successfully")
            return redirect("/")
        else:
            messages.error(request, "Invalid User Name or Password")
            return redirect('/login/')
    return render(request, 'shop/login.html')


def register(request):
    form = CustomUserForm()
    if request.method == 'POST':
        form = CustomUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Registration Success! You can Login now..!"
            )
            return redirect('/login/')
    return render(request, 'shop/register.html', {
        'form': form
    })


def collections(request):
    catagory = Catagory.objects.filter(status=0)
    return render(request, 'shop/collections.html', {
        'catagory': catagory
    })


def collectionview(request, name):
    if Catagory.objects.filter(name=name, status=0).exists():
        products = Product.objects.filter(
            category__name=name,
            status=0
        )
        return render(request, 'shop/products/index.html', {
            'products': products,
            'category': name
        })
    else:
        messages.warning(request, "No Such Category Found")
        return redirect('collections')


def productdetails(request, cname, pname):
    if Catagory.objects.filter(name=cname, status=0).exists():
        if Product.objects.filter(
            name=pname,
            category__name=cname,
            status=0
        ).exists():
            products = Product.objects.filter(
                name=pname,
                category__name=cname,
                status=0
            ).first()
            recently_viewed = request.session.get('recently_viewed', [])
            if products.id in recently_viewed:
                recently_viewed.remove(products.id)
            recently_viewed.insert(0, products.id)           
            request.session['recently_viewed'] = recently_viewed[:10]
            return render(request, 'shop/products/productdetails.html', {
                'products': products,
                'category': cname
            })
        else:
            messages.warning(request, "No Such Product Found")
            return redirect('collections')
    else:
        messages.warning(request, "No Such Category Found")
        return redirect('collections')