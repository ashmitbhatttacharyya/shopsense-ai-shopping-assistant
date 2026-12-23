# ✦ ShopSense — AI Shopping Assistant
Internship project (Euphoria GenX) · Django · scikit-learn · SQLite/MySQL

## Run in 4 commands
```bash
python -m venv venv && venv\Scripts\activate      # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate && python manage.py seed
python manage.py runserver
```
Open http://127.0.0.1:8000 — Admin dashboard (login `admin / admin123`): /panel/ · Django admin: /admin/
Customer demo login: `demo / demo1234`

## Try the assistant
"laptop under 50000 for coding" · "best running shoes under 3000" · "phone under 15000" · "compare headphones" · "track my order" · "show me something nice" (vague → asks for more)

## Report ↔ code map
| Report section | Where |
|---|---|
| 7 / 14 Data model, schema (users, categories, products, orders, order_items, chat_log, reviews) | `store/models.py` (users = Django `auth.User`, role = `is_staff`) |
| 8 Use cases (auth, chat, search, recommend, order, manage products, analytics) | `store/views.py`, `store/urls.py` |
| NLP intent + budget/category extraction | `store/nlp.py` |
| Recommendation (TF-IDF similarity + popularity/rating) | `store/recommender.py` |
| 15 UI design (home, chat cards) | `store/templates/store/*.html`, `static/store/style.css`, `app.js` |
| 18 Security (hashed passwords, CSRF, redirect from internal pages, ORM) | `config/settings.py`, `views.py` |
| 9 Reliability fallback (keyword search if sklearn fails) | `recommender.py` |

## Switch to MySQL 8 (as in the report)
`pip install mysqlclient`, then in `config/settings.py`:
```python
DATABASES = {"default": {"ENGINE": "django.db.backends.mysql", "NAME": "shopsense", "USER": "shopsense_user", "PASSWORD": "***", "HOST": "localhost", "PORT": "3306"}}
```
