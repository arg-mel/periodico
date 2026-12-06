# articulos/views.py
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import FormularioComentario
from .models import Articulo, Comentario


class VistaListaArticulos(ListView):
    model = Articulo
    template_name = "articulos/lista.html"
    extra_context = {"titulo_pagina": "Artículos"}

    def get_queryset(self):
        # Reto 2.19: número de comentarios de cada artículo.
        return Articulo.objects.select_related("autor").annotate(
            num_comentarios=Count("comentarios")
        )


class VistaMisArticulos(LoginRequiredMixin, VistaListaArticulos):
    # Reto 2.18: solo los artículos del usuario con sesión.
    extra_context = {"titulo_pagina": "Mis artículos"}

    def get_queryset(self):
        return super().get_queryset().filter(autor=self.request.user)


class VistaDetalleArticulo(DetailView):
    model = Articulo
    template_name = "articulos/detalle.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = FormularioComentario()
        return context


class VistaComentar(LoginRequiredMixin, CreateView):
    model = Comentario
    form_class = FormularioComentario
    template_name = "articulos/detalle.html"
    http_method_names = ["post"]

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.articulo = get_object_or_404(Articulo, pk=kwargs["pk"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["articulo"] = self.articulo
        return context

    def form_valid(self, form):
        form.instance.articulo = self.articulo
        form.instance.autor = self.request.user
        return super().form_valid(form)


class VistaCrearArticulo(LoginRequiredMixin, CreateView):
    model = Articulo
    fields = ["titulo", "cuerpo"]
    template_name = "articulos/nuevo.html"

    def form_valid(self, form):
        form.instance.autor = self.request.user
        return super().form_valid(form)


class VistaEditarArticulo(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Articulo
    fields = ["titulo", "cuerpo"]
    template_name = "articulos/editar.html"

    def test_func(self):
        return self.get_object().autor == self.request.user


class VistaEliminarArticulo(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Articulo
    template_name = "articulos/eliminar.html"
    success_url = reverse_lazy("articulo_lista")

    def test_func(self):
        return self.get_object().autor == self.request.user


class VistaEliminarComentario(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    # Reto 2.19: solo el autor del comentario puede eliminarlo.
    model = Comentario
    template_name = "articulos/comentario_eliminar.html"

    def test_func(self):
        return self.get_object().autor == self.request.user

    def get_success_url(self):
        return self.object.articulo.get_absolute_url()
