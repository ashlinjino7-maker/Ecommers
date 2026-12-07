
import json

from django.http import JsonResponse
from django.shortcuts import render, redirect
from .models import *
from django.contrib import messages
from shop.form import CustomUserForm
from django.contrib.auth import authenticate, login, logout


def home(request):
    products = Product.objects.filter(trendind=1)
    return render(request, 'shop/index.html', {"products": products})

def cart_page(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user)
        return render(request, 'shop/cart.html', {
            "cart": cart
        })
    else:
        return redirect("/")

def  add_to_cart(request):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        if request.user.is_authenticated:
            try:
                data = json.loads(request.body)
                product_qty = int(data['product_qty'])
                product_id = data['pid']
                # Quantity validation
                if product_qty < 1 or product_qty > 10:
                    return JsonResponse({
                        'status': 'Enter quantity between 1 and 10'
                    })
                # Get product
                product_status = Product.objects.get(id=product_id)
                # Check existing cart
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
    cartitem = Cart.objects.get(id=id)
    cartitem.delete()
    return redirect("/cart")


def fav_cart(request):

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        if request.user.is_authenticated:

            try:
                data = json.loads(request.body)

                product_id = data['pid']

                check_fav = Favourite.objects.filter(
                    user=request.user,
                    product_id=product_id
                ).exists()

                if check_fav:
                    return JsonResponse({
                        'status': 'Product Already in Favourite'
                    })

                Favourite.objects.create(
                    user=request.user,
                    product_id=product_id
                )

                return JsonResponse({
                    'status': 'Product Added to Favourite'
                })

            except Exception as e:
                return JsonResponse({'status': str(e)}, status=400)

        return JsonResponse({
            'status': 'Login to Add Favourite'
        })

    return JsonResponse({
        'status': 'Invalid Access'
    }, status=400)



# LOGOUT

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
