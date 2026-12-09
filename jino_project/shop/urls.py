
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
     path('login/', views.login_page, name='login'),
     path('logout/', views.logout_page, name='logout'),
      path('cart/', views.cart_page, name='cart'),
      path('fav_cart/', views.fav_cart, name='fav_cart'),
     path('favourite/', views.fav_page, name='fav_page'),
       path('remove_cart/<str:id>', views.remove_card, name='remove_cart'),
    path('collections/', views.collections, name='collections'),
    path('collections/<str:name>/',
         views.collectionview,
         name='collectionview'),

    path('collections/<str:cname>/<str:pname>/',
         views.productdetails,
         name='productdetails'),
    path('addtocart/', views.add_to_cart, name='addtocart'),
]
