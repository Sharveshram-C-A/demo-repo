from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import logout
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BlogPostForm, SignUpForm
from .models import BlogPost

def post_list(request):
    posts = BlogPost.objects.select_related("author").all()
    return render(request, "posts/post_list.html", {"posts": posts})

def post_detail(request, slug):
    post = get_object_or_404(BlogPost.objects.select_related("author"), slug=slug)
    return render(request, "posts/post_detail.html", {"post": post})

def signup_view(request):
    if request.user.is_authenticated:
        return redirect("post_list")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready. Welcome!")
        return redirect("post_list")
    return render(request, "registration/signup.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("post_list")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, "You are now logged in.")
        return redirect(request.GET.get("next") or "post_list")
    return render(request, "registration/login.html", {"form": form})

@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("post_list")

@login_required
def post_create(request):
    form = BlogPostForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Your blog post has been published.")
        return redirect(post.get_absolute_url())
    return render(request, "posts/post_form.html", {"form": form})

@login_required
@require_POST
def post_delete(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    if post.author_id != request.user.id and not request.user.is_staff:
        messages.error(request, "You can only delete your own posts.")
        return redirect(post.get_absolute_url())
    post.delete()
    messages.success(request, "The post was deleted.")
    return redirect("post_list")
