from django.contrib import admin
from django.urls import path
from . import views  # or from StockMarket import views if needed

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home & static pages
    path('', views.start, name='start'),
    path('home/', views.start, name='home'),
    path('aboutus/', views.about_us, name='aboutus'),

    # Stock analysis views
    path('pretool/', views.tool, name='tool'),
    path('input/', views.input, name='input'),
    path('result/', views.result, name='result'),

    # Market data
    path('mostactive.html', views.active, name='active'),
    path('globalmarket.html', views.reccommendation, name='reccommendation'),
    path('topgainer.html', views.Gainer, name='Gainer'),
    path('toploser.html', views.Loser, name='Loser'),
]
