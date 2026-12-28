from django.shortcuts import render


def home(request):
    context = {"title": "CLAHub"}
    return render(request, "CLAHub_home.html", context)



