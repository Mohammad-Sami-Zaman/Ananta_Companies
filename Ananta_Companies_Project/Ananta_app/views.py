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



def jeans_page(request):
    jeans_list = jeans.objects.all()

    context = {
        'jeans': jeans_list
    }

    return render(request, 'Products/jeans.html', context)



def shorts_page(request):
    shorts_list = shorts.objects.all()

    context = {
        'shorts': shorts_list
    }

    return render(request, 'Products/shorts.html', context)



def kids_page(request):
    kids_list = kids.objects.all()

    context = {
        'kids': kids_list
    }

    return render(request, 'Products/kids.html', context)



def directors_page(request):
    

    return render(request, 'Home/directors.html')




def activities_page(request):
    activities_list = activities.objects.all()

    context = {
        'activities': activities_list
    }

    return render(request, 'Home/activities.html', context)



def csr_page(request):
    
    return render(request, 'Home/csr.html')



def sub_bus_page(request):

    return render(request, 'Home/sub_bus.html')





def ananta_garments(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "garments"
        }
    )


def ananta_sportswear(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "sportswear"
        }
    )


def ananta_jeanswear(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "jeanswear"
        }
    )


def abm_fashions(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "abm"
        }
    )


def paradise_washing(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "pwpl"
        }
    )


def ananta_overseas(request):
    return render(
        request,
        "Home/sub_bus.html",
        {
            "show_business": "overseas"
        }
    )