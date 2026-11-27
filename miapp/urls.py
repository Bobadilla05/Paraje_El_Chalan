from django.urls import path
from . import views

urlpatterns = [
    path('', views.misitio, name='misitio-home'),
    path('miPagina/', views.miPagina, name='miPagina'),
    path('actividades/', views.actividades, name='actividades'),
    path('instalaciones/', views.instalaciones, name='instalaciones'),
    path('ubicacion/', views.ubicacion, name='ubicacion'),
    path('comentarios/', views.comentarios, name='comentarios'),
    path('comprar-entradas/', views.comprar_entradas, name='comprar_entradas'),
    path('comprobante/<uuid:folio>/', views.comprobante, name='comprobante'),
]
