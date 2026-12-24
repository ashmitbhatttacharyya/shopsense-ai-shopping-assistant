# shopsense-ai-shopping-assistant

ShopSense — AI Shopping Assistant

Shop by simply asking. ShopSense is a full-stack e-commerce web application with a built-in AI shopping assistant. Customers describe what they need in plain English — "laptop under 50000 for coding" — and the assistant understands the request, filters and ranks the catalogue, and recommends the best products with a match score and a clear explanation of how it decided.

Internship project · Euphoria GenX  |  Built with: Django · Python · scikit-learn · HTML/CSS/JavaScript · SQLite / PostgreSQL / MySQL · Docker


Project Overview

Online shopping usually means opening many tabs, applying filters and comparing specifications by hand. ShopSense replaces this with a conversation. The customer types a request in natural language (or speaks it), and the assistant:

Understands the request (intent, category, brand, budget),
Searches the in-stock catalogue,
Ranks products with text similarity, ratings and popularity,
Explains its picks (match %, "₹1,010 under your budget · rated 4.5★") and lets the user add items to the cart straight from the chat.

The project also includes a complete store (catalogue, product pages, reviews, cart, orders) and an admin dashboard that turns chat history into business insight — what customers ask, which questions the assistant could not answer, and which products are running low.

 Problem Statement & Objectives

Problem: Traditional shopping sites rely on rigid filters and keyword search. Users who only know what they need and what they can spend struggle to find the right product quickly.

Objectives

Build a working e-commerce application using the Django framework.
Add an AI assistant that understands plain-language shopping requests.
Recommend products using a content-based recommender (TF-IDF + cosine similarity).
Make the AI transparent — show detected details, reasoning steps and a match score.
Give store owners analytics from real customer questions.
Deliver a polished, responsive, modern user interface (light and dark mode).
Follow secure-coding basics and make the app deployable with Docker.
 Key Features
 Storefront
Home page with animated hero, brand strip, category tiles and "Picked for you" (top-rated) products
Instant sidebar filters — category, maximum price slider and minimum rating — without page reload
Text search and sorting (price low→high, high→low, top rated)
Product detail page with description, stock status, reviews and "You may also like" (content-based similar products)
Star-rating reviews by logged-in customers
Wishlist hearts (saved in the browser), light/dark theme toggle, fully responsive layout
Original illustrated product artwork (inline SVG) — no external image dependencies
 Cart & Orders
Session-based cart with quantity +/− and remove
Login is requested only when the user tries to add to cart
Checkout with delivery address; stock is validated and reduced inside a database transaction
Order history with an order-status tracker (Placed → Shipped → Delivered)
 AI Shopping Assistant (floating chat window)
Natural-language intent detection — search, recommend, compare, track order, greet, help
Entity extraction — category, brand, maximum / minimum budget (understands 50000, 50,000, 50k, ₹3000, "under", "below", "up to", "above")
TF-IDF + cosine-similarity ranking blended with rating and popularity
Match score ring (0–99%) on every recommended product
Transparent reasoning — animated thinking steps and a "✦ How I decided" panel
Detected-details chips (intent, category, budget) under every answer
Product comparison, "cheapest / top rated" sorting words, order tracking for logged-in users
Smart replies for vague questions and "nothing matched" cases
Context-aware follow-up suggestion buttons
Voice input (Web Speech API in Chrome/Edge)
Personalised home row — "✦ AI · Because you asked about …" built from the user's recent chats
Add-to-cart directly from chat cards
Admin Dashboard (/panel/, staff only)
KPIs: products, orders, revenue, chats, assistant answer rate
Bar charts of the most common intents and most-asked categories
Unanswered questions list — shows where the catalogue or the assistant needs improvement
Catalogue table with low-stock warnings and quick links to edit products
Full CRUD through the Django admin site (/admin/), including order-status updates
 How the AI Works

Honest summary: the assistant uses rule-based NLP for understanding and a content-based recommender (TF-IDF + cosine similarity) for ranking. It does not use a large language model or deep learning.

 User message  ──►  1. Intent detection  ──►  2. Entity extraction  ──►  3. Filter catalogue
 "best running          (regex rules)           category = Footwear        in-stock, ≤ ₹3,000,
  shoes under 3000"      → recommend            max price = 3000           category = Footwear
                                                                                  │
 Reply + cards  ◄──  6. Explain (reasons,  ◄──  5. Rank & score  ◄──  4. TF-IDF vectors +
 + follow-ups          match %, steps)           (relevance, rating,     cosine similarity
                                                  popularity, budget)     with the query
Step	What happens	File
1. Intent	Ordered regex rules classify the message as greet, track, compare, help, recommend or search	store/nlp.py
2. Entities	Regex pulls the budget (under 50k, above 2000) and matches category synonyms (e.g. sneakers → Footwear) and brand names	store/nlp.py
3. Filter	Django ORM filters in-stock products by category, brand and price range	store/views.py
4. Similarity	TfidfVectorizer converts product text (title + brand + category + description) and the query into vectors; cosine similarity gives a relevance score	store/recommender.py
5. Ranking	relevance + 0.05 × (rating/5) + 0.01 × min(purchases, 10); "cheapest" or "top rated" in the query changes the sort	store/recommender.py, views.py
6. Explain	Each card gets a reason string and a match %	store/views.py

Match score (shown as the ring on each card):

match % = 100 × ( 0.5 × relative_relevance  +  0.3 × (rating / 5)  +  0.2 × budget_fit )     (capped at 99)
budget_fit = 1 − 0.6 × (price / max_budget)       (cheaper than the budget → higher score)

Reliability: if scikit-learn is unavailable the recommender automatically falls back to simple keyword-overlap scoring, so the assistant keeps working.

Personalisation: the last four successful queries are stored in the session and used to build the "Because you asked about…" recommendations on the home page.

Analytics loop: every question is saved in ChatLog with its intent, category and whether products were found (matched). The dashboard reads this log to compute the answer rate and list unanswered questions.

Tech Stack
Layer	Technology
Backend	Python 3.10+, Django
AI / ML	Rule-based NLP (regex), scikit-learn (TF-IDF, cosine similarity)
Frontend	Django templates, custom CSS (no framework), vanilla JavaScript, inline SVG art, Google Font Plus Jakarta Sans
Database	SQLite (default) · PostgreSQL via DATABASE_URL · MySQL (optional)
Deployment	Docker, Gunicorn, WhiteNoise, Render
Tools	VS Code, Git & GitHub
🏗️ System Architecture
┌──────────────────────────── Browser ────────────────────────────┐
│  Templates (HTML) · CSS · app.js (chat widget, filters, theme)  │
└──────────────┬───────────────────────────────▲──────────────────┘
               │ HTTP / fetch (JSON)           │ HTML / JSON
┌──────────────▼───────────────────────────────┴──────────────────┐
│                     Django (config + store app)                  │
│  urls.py ─► views.py ─┬─► nlp.py          (intent + entities)     │
│                       ├─► recommender.py  (TF-IDF + cosine)       │
│                       └─► models.py (ORM) ─► Database             │
│  Sessions (cart, recent queries) · Auth · CSRF · Django Admin     │
└───────────────────────────────────────────────────────────────────┘
 Database Design
Table	Purpose	Main fields
auth_user (Django)	Customers and admins (is_staff = admin)	username, email, password (hashed), is_staff
Category	Product categories	category_name, icon
Product	Catalogue	category (FK), title, brand, description, price, stock, emoji, image_url
Order	A placed order	user (FK), total, status, address, ordered_on
OrderItem	Items in an order	order (FK), product (FK), qty, unit_price
Review	Product ratings	user (FK), product (FK), rating (1–5), comment
ChatLog	Every assistant conversation turn	user (FK, optional), query_text, intent, category, reply_text, matched, asked_on
User 1───* Order 1───* OrderItem *───1 Product *───1 Category
User 1───* Review *───1 Product          User 1───* ChatLog
Project Structure
shopassist/
├── manage.py
├── requirements.txt          # local dependencies (Django, scikit-learn)
├── requirements-prod.txt     # + gunicorn, whitenoise, dj-database-url, psycopg2
├── Dockerfile · docker-compose.yml · render.yaml · start.sh
├── config/                   # Django project settings, urls, wsgi
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── store/                    # Main application
    ├── models.py             # Category, Product, Order, OrderItem, ChatLog, Review
    ├── views.py              # Pages, chat endpoint, cart, orders, dashboard
    ├── urls.py
    ├── nlp.py                # Intent detection + entity extraction
    ├── recommender.py        # TF-IDF + cosine similarity recommender
    ├── forms.py · admin.py · context.py
    ├── management/commands/seed.py     # Demo catalogue, users, reviews, orders, chat logs
    ├── templates/store/      # base, home, product, cart, orders, login, register, panel, _card, _sprite
    └── static/store/         # style.css, app.js
<img width="1901" height="962" alt="image" src="https://github.com/user-attachments/assets/d7dd18ad-1008-46d5-9190-edc80d7726e6" />
<img width="1911" height="958" alt="image" src="https://github.com/user-attachments/assets/de9dab86-bace-4133-bbab-65049b5a481e" />
<img width="1908" height="957" alt="image" src="https://github.com/user-attachments/assets/1406c60c-2061-4b04-8192-a1e9674b515d" />
<img width="1901" height="965" alt="image" src="https://github.com/user-attachments/assets/041d905a-486c-4613-8345-22a0cb375506" />
<img width="1898" height="958" alt="image" src="https://github.com/user-attachments/assets/4bcf5339-1e6e-4001-86a5-2596753015fd" />
<img width="1915" height="962" alt="image" src="https://github.com/user-attachments/assets/90abc4f9-12be-4731-8c6b-c1087c2b8f5c" />
<img width="1903" height="957" alt="image" src="https://github.com/user-attachments/assets/3b7c70e8-f5a9-4fb2-a1ef-356a2d7971e7" />






