import random
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from store.models import Category, Product, Review

DATA = {
 ("Laptops", "💻"): [
  ("Aero 14 Ultrabook", "Zenith", "Lightweight laptop with Core i5, 16GB RAM, 512GB SSD. Great for coding, travel and office work.", 48990, "💻"),
  ("CodeBook Pro 15", "Zenith", "Developer laptop with Ryzen 7, 16GB RAM, fast SSD and a sharp 15 inch display for programming.", 74990, "🖥️"),
  ("StudyMate 11", "Nova", "Budget laptop for students: Core i3, 8GB RAM, long battery life, perfect for online classes.", 31990, "💻"),
  ("Predator Gaming X", "Nova", "Gaming laptop with RTX graphics, 144Hz screen and RGB keyboard for gamers and video editing.", 98990, "🎮")],
 ("Smartphones", "📱"): [
  ("Pixel Lite 5G", "Orbit", "Affordable 5G smartphone with 6GB RAM, 128GB storage, big battery and great camera.", 14999, "📱"),
  ("Orbit Ultra 12", "Orbit", "Flagship phone with 108MP camera, AMOLED display, fast charging and premium design.", 64999, "📲"),
  ("Nova Note 9", "Nova", "Mid-range phone with stylus, 8GB RAM and super smooth display for work and gaming.", 24999, "📱"),
  ("Spark Go", "Zenith", "Entry level phone under 10000 with 4GB RAM and all day battery for calls and social media.", 8999, "📱")],
 ("Footwear", "👟"): [
  ("AirRun Pro Running Shoes", "Stride", "Cushioned running shoes with breathable mesh, ideal for daily jogging and marathons.", 2999, "👟"),
  ("TrailBlazer Sneakers", "Stride", "Durable sneakers with grip sole for trekking and everyday casual wear.", 2499, "🥾"),
  ("CloudWalk Comfort Sandals", "Nimbus", "Soft memory foam sandals for all-day comfort at home and travel.", 899, "🩴"),
  ("Court King Sports Shoes", "Nimbus", "Lightweight sports shoes for badminton, gym and training with strong ankle support.", 3499, "👟")],
 ("Headphones", "🎧"): [
  ("QuietMax ANC Headphones", "Sonic", "Over-ear wireless headphones with active noise cancelling and 40 hour battery.", 4999, "🎧"),
  ("BassBuds True Wireless", "Sonic", "True wireless earbuds with deep bass, touch control and 24 hour case battery.", 1999, "🎧"),
  ("Studio Pro Wired Headset", "Orbit", "Studio quality wired headphones with flat sound for music production and gaming.", 3499, "🎧"),
  ("Sport Fit Earphones", "Nimbus", "Sweatproof neckband earphones for running and workouts with secure fit.", 999, "🎧")],
 ("Watches", "⌚"): [
  ("FitPulse Smartwatch", "Orbit", "Smartwatch with heart-rate, SpO2, sleep tracking, GPS and 7 day battery for fitness.", 3999, "⌚"),
  ("Classic Steel Analog", "Tempo", "Elegant stainless steel analog watch, water resistant, perfect for formal wear.", 5499, "⌚"),
  ("Tempo Active Band", "Tempo", "Slim fitness band with step counter, calls alerts and AMOLED display.", 1999, "⌚"),
  ("Orbit Watch Ultra", "Orbit", "Premium smartwatch with AMOLED display, LTE, ECG and sapphire glass.", 18999, "⌚")],
 ("Home & Kitchen", "🍳"): [
  ("PowerBlend Mixer Grinder", "Hearth", "750W mixer grinder with 3 jars, ideal for Indian kitchens, chutneys and smoothies.", 3299, "🥤"),
  ("QuickCook Pressure Cooker", "Hearth", "5 litre stainless steel pressure cooker with safety valve, induction compatible kitchen essential.", 1799, "🍲"),
  ("ZipClean Robot Vacuum", "Nimbus", "Smart robot vacuum cleaner with app control, auto charging and strong suction.", 15999, "🧹"),
  ("BoilPro Electric Kettle", "Hearth", "1.5 litre electric kettle with auto shut off, boils water in minutes.", 899, "☕")],
}

class Command(BaseCommand):
    help = "Load demo catalogue, reviews and demo users"

    def handle(self, *a, **k):
        random.seed(7)
        Product.objects.all().delete(); Category.objects.all().delete()
        for u, pw, staff in (("admin", "admin123", True), ("demo", "demo1234", False), ("riya", "demo1234", False), ("arjun", "demo1234", False)):
            usr, new = User.objects.get_or_create(username=u, defaults={"email": f"{u}@example.com", "is_staff": staff, "is_superuser": staff})
            if new: usr.set_password(pw); usr.save()
        users = list(User.objects.filter(is_staff=False))
        notes = ["Great value!", "Works perfectly.", "Loved it, fast delivery.", "Good quality for the price.", "Would buy again."]
        for (cname, icon), items in DATA.items():
            c = Category.objects.create(category_name=cname, icon=icon)
            for title, brand, desc, price, emoji in items:
                p = Product.objects.create(category=c, title=title, brand=brand, description=desc, price=price, stock=random.choice([3, 8, 15, 25, 40]), emoji=emoji)
                for u in users:
                    Review.objects.create(user=u, product=p, rating=random.choice([3, 4, 4, 5, 5]), comment=random.choice(notes))
        self.stdout.write(self.style.SUCCESS("Seeded. Admin: admin/admin123 · Customer: demo/demo1234"))
