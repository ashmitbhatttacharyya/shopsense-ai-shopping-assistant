import json
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Sum, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .models import Category, ChatLog, Order, OrderItem, Product, Review
from .nlp import detect_intent, extract_filters
from .recommender import recommend, similar


def staff_only(view):
    @wraps(view)
    def wrapper(request, *a, **k):
        if not request.user.is_staff:           # report s.18: internal pages redirect to home
            return redirect("home")
        return view(request, *a, **k)
    return wrapper


# ---------- Storefront ----------
def home(request):
    q, cat, sort = request.GET.get("q", "").strip(), request.GET.get("cat", ""), request.GET.get("sort", "")
    qs = Product.objects.select_related("category")
    if cat.isdigit():
        qs = qs.filter(category_id=cat)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(brand__icontains=q) | Q(description__icontains=q))
    products = list(qs)
    key = {"price": lambda p: p.price, "-price": lambda p: -p.price, "rating": lambda p: -p.rating}.get(sort)
    if key:
        products.sort(key=key)
    picks = [] if (q or cat) else sorted(Product.objects.select_related("category"), key=lambda p: -p.rating)[:4]
    return render(request, "store/home.html", {
        "products": products, "picks": picks, "q": q, "sort": sort,
        "categories": Category.objects.annotate(n=Count("product")), "active_cat": int(cat) if cat.isdigit() else None,
    })


def product(request, pk):
    p = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    return render(request, "store/product.html", {
        "p": p, "similar": similar(p, Product.objects.all()),
        "reviews": p.review_set.select_related("user").order_by("-id"),
    })


@login_required
@require_POST
def review(request, pk):
    p = get_object_or_404(Product, pk=pk)
    rating = max(1, min(5, int(request.POST.get("rating", 5))))
    Review.objects.create(user=request.user, product=p, rating=rating, comment=request.POST.get("comment", "")[:300])
    messages.success(request, "Thanks for your review!")
    return redirect("product", pk=pk)


# ---------- AI assistant ----------
def _card(p, reason=""):
    return {"id": p.id, "title": p.title, "brand": p.brand, "price": float(p.price), "art": p.art,
            "hue": p.hue, "rating": p.rating, "url": reverse("product", args=[p.id]), "reason": reason}


def _why(p, f):
    bits = []
    if f.get("max_price"):
        bits.append(f"₹{int(f['max_price'] - float(p.price)):,} under your budget")
    if p.rating:
        bits.append(f"rated {p.rating}★")
    if getattr(p, "pop", 0):
        bits.append(f"{p.pop} bought")
    return " · ".join(bits) or f"Matches “{p.brand}” in your request"


@require_POST
def chat(request):
    try:
        text = json.loads(request.body).get("message", "").strip()[:300]
    except ValueError:
        text = ""
    if not text:
        return JsonResponse({"reply": "Please type a question.", "products": []})

    cats = list(Category.objects.values_list("category_name", flat=True))
    brands = list(Product.objects.values_list("brand", flat=True).distinct())
    intent, f = detect_intent(text), extract_filters(text, cats, brands)
    products, matched = [], 1

    if intent == "greet":
        reply = "Hi! 👋 I'm your shopping assistant. Tell me what you need — e.g. “laptop under 50000 for coding”."
    elif intent == "help":
        reply = ("I can search products, recommend the best picks for your budget, compare two items and track your "
                 "latest order. Just type naturally, then tap Add to cart on any card.")
    elif intent == "track":
        last = Order.objects.filter(user=request.user).order_by("-id").first() if request.user.is_authenticated else None
        reply = ("Please log in so I can check your orders." if not request.user.is_authenticated else
                 f"Your latest order #{last.id} is {last.status} (₹{last.total:,.0f})." if last else
                 "You haven't placed any orders yet.")
    else:
        items = Product.objects.filter(stock__gt=0).select_related("category")
        if f.get("category"):
            items = items.filter(category__category_name=f["category"])
        if f.get("brand"):
            items = items.filter(brand__iexact=f["brand"])
        if f.get("max_price"):
            items = items.filter(price__lte=f["max_price"])
        if f.get("min_price"):
            items = items.filter(price__gte=f["min_price"])
        ranked = recommend(text, items)
        if not f and not any(s > 0 for _, s in ranked):
            reply, matched = "I'd love to help! Could you tell me a bit more — a category, budget or what you'll use it for?", 0
        elif not ranked:
            reply, matched = "Sorry, nothing matched. Try a higher budget?", 0
        else:
            top = ranked[: 3 if intent == "compare" else 5]
            products = [_card(p, _why(p, f)) for p, _ in top]
            budget = f" under ₹{int(f['max_price']):,}" if f.get("max_price") else ""
            if intent == "compare" and len(top) > 1:
                a, b = top[0][0], top[1][0]
                reply = f"Side by side: {a.title} (₹{a.price:,.0f}) vs {b.title} (₹{b.price:,.0f}). " \
                        f"{'The first' if a.rating >= b.rating else 'The second'} is rated higher."
            else:
                reply = f"Here are my top {len(products)} picks{budget}. Tap a card for details 👇"

    ChatLog.objects.create(user=request.user if request.user.is_authenticated else None, query_text=text,
                           intent=intent, category=f.get("category", ""), reply_text=reply,
                           matched=1 if intent in ("greet", "help", "track") else len(products))
    return JsonResponse({"reply": reply, "products": products, "intent": intent})


# ---------- Cart & orders ----------
def _cart_items(request):
    cart = request.session.get("cart", {})
    items = []
    for p in Product.objects.filter(pk__in=cart.keys()).select_related("category"):
        qty = cart[str(p.pk)]
        items.append({"p": p, "qty": qty, "line": p.price * qty})
    return items, sum(i["line"] for i in items)


@require_POST
def add_to_cart(request, pid):
    if not request.user.is_authenticated:      # login is asked only when adding to cart (report s.15)
        return JsonResponse({"login": f"{reverse('login')}?next=/"}, status=401)
    p = get_object_or_404(Product, pk=pid)
    cart = request.session.get("cart", {})
    if cart.get(str(pid), 0) + 1 > p.stock:
        return JsonResponse({"error": "Out of stock"}, status=400)
    cart[str(pid)] = cart.get(str(pid), 0) + 1
    request.session["cart"] = cart
    return JsonResponse({"count": sum(cart.values()), "title": p.title})


@login_required
def cart_view(request):
    items, total = _cart_items(request)
    return render(request, "store/cart.html", {"items": items, "total": total})


@login_required
@require_POST
def cart_update(request, pid):
    cart, act = request.session.get("cart", {}), request.POST.get("action")
    k = str(pid)
    if k in cart:
        cart[k] += 1 if act == "inc" else -1 if act == "dec" else 0
        if act == "rm" or cart[k] <= 0:
            del cart[k]
    request.session["cart"] = cart
    return redirect("cart")


@login_required
@require_POST
def place_order(request):
    items, total = _cart_items(request)
    if not items:
        messages.error(request, "Your cart is empty — add some items first.")
        return redirect("home")
    with transaction.atomic():
        for i in items:
            if i["qty"] > i["p"].stock:
                messages.error(request, f"Sorry, {i['p'].title} is out of stock for that quantity.")
                return redirect("cart")
        order = Order.objects.create(user=request.user, total=total, address=request.POST.get("address", ""))
        for i in items:
            OrderItem.objects.create(order=order, product=i["p"], qty=i["qty"], unit_price=i["p"].price)
            i["p"].stock -= i["qty"]
            i["p"].save(update_fields=["stock"])
    request.session["cart"] = {}
    messages.success(request, f"Order #{order.id} placed successfully 🎉")
    return redirect("orders")


@login_required
def orders(request):
    return render(request, "store/orders.html", {
        "orders": Order.objects.filter(user=request.user).prefetch_related("items__product").order_by("-id")})


# ---------- Auth & admin panel ----------
def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("home")
    return render(request, "store/register.html", {"form": form})


@staff_only
def panel(request):
    logs = ChatLog.objects
    intents = list(logs.values("intent").annotate(n=Count("id")).order_by("-n"))
    cats = list(logs.exclude(category="").values("category").annotate(n=Count("id")).order_by("-n")[:6])
    return render(request, "store/panel.html", {
        "kpi": [("Products", Product.objects.count()), ("Orders", Order.objects.count()),
                ("Revenue", f"₹{(Order.objects.aggregate(s=Sum('total'))['s'] or 0):,.0f}"),
                ("Chats", logs.count())],
        "intents": intents, "imax": max([i["n"] for i in intents] or [1]),
        "cats": cats, "cmax": max([c["n"] for c in cats] or [1]),
        "unanswered": logs.filter(matched=0).order_by("-id")[:8],
        "products": Product.objects.select_related("category").order_by("stock")[:50],
        "low": Product.objects.filter(stock__lte=5).count(),
    })
