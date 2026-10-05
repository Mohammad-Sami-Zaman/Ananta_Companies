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
    
    
    
    

def machines_page(request):
    machines_list = machines.objects.all()

    context = {
        'machines': machines_list
    }

    return render(request, 'Home/machines.html', context)





def environment_page(request):
    
    abm_fashion_env = ABM_Fashion_Ltd_env_Model.objects.all()
    ananta_garments_env = Ananta_Garments_Ltd_env_Model.objects.all()
    ananta_jeanswear_env = Ananta_Jeanwear_Ltd_env_Model.objects.all()
    paradise_washing_env = Paradise_Washing_Plant_Ltd_env_Model.objects.all()

    context = {
        'abm_fashion_env': abm_fashion_env,
        'ananta_garments_env': ananta_garments_env,
        'ananta_jeanswear_env': ananta_jeanswear_env,
        'paradise_washing_env': paradise_washing_env
    }

    return render(request, 'Compliance/environment.html', context)



def social_page(request):
    
    abm_fashion_soc = ABM_Fashion_Ltd_Social_Model.objects.all()
    ananta_garments_soc = Ananta_Garments_Ltd_Social_Model.objects.all()
    ananta_jeanswear_soc = Ananta_Jeanwear_Ltd_Social_Model.objects.all()
    paradise_washing_soc = Paradise_Washing_Plant_Ltd_Social_Model.objects.all()

    context = {
        'abm_fashion_soc': abm_fashion_soc,
        'ananta_garments_soc': ananta_garments_soc,
        'ananta_jeanswear_soc': ananta_jeanswear_soc,
        'paradise_washing_soc': paradise_washing_soc
    }

    return render(request, 'Compliance/social.html', context)



def safety_page(request):
    

    return render(request, 'Compliance/safety.html')