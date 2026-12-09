
from django.shortcuts import render, redirect
from .models import *
from django.contrib import messages
from shop.form import CustomUserForm
from django.contrib.auth import authenticate, login, logout


def home(request):
    products = Product.objects.filter(trendind=1)
    return render(request, 'shop/index.html', {"products": products})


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

        user = authenticate(request, username=name, password=pwd)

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

    return render(request, 'shop/register.html', {'form': form})


def collections(request):
    catagory = Catagory.objects.filter(status=0)

    return render(request, 'shop/collections.html', {
        'catagory': catagory
    })


def collectionview(request, name):
    if Catagory.objects.filter(name=name, status=0).exists():

        products = Product.objects.filter(category__name=name, status=0)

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
