from django.shortcuts import render

# Create your views here.
from Ananta_app.models import *

def home(request):
    products = product.objects.all()
    clients = client.objects.all()
    
    context = {
        'products': products,
        'clients': clients
    }
    return render(request, 'Home/home.html', context)


def about(request):
    
    
    return render(request, 'Home/about.html')


def contact(request):
    return render(request, 'Home/contact.html')



def recognitions_page(request):
    recognition_list = recognition.objects.all()

    context = {
        'recognitions': recognition_list
    }

    return render(request, 'Home/recognition.html', context)


def clients(request):
    clients = client.objects.all()
    
    context = {
        'clients': clients
    }
    return render(request, 'Home/clients.html', context)