from django.views.generic import CreateView
from django.urls import reverse_lazy
from .forms import FormularioCreacionUsuario


class VistaRegistro(CreateView):
    form_class = FormularioCreacionUsuario
    template_name = "registration/registro.html"
    # self.assertRedirects(respuesta, reverse("login"))
    # success_url = reverse_lazy("inicio")
    success_url = reverse_lazy("login")


# Create your views here.
