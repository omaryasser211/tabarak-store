import os
import urllib.parse
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# ---------------- إعداد التطبيق وقاعدة البيانات ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "store.db")

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = "change_this_secret_in_production"
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    return app

app = create_app()
db = SQLAlchemy(app)

# ---------------- موديلات قاعدة البيانات ----------------
class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(300), nullable=True)
    specs = db.Column(db.Text, nullable=True)
    rating = db.Column(db.Float, nullable=True, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(200), nullable=False)
    price = db.Column(db.Float, nullable=False)
    fullname = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    govern = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    pay_method = db.Column(db.String(50), nullable=False)
    shipping = db.Column(db.Float, nullable=False)
    total = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email_phone = db.Column(db.String(200), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ---------------- بيانات عامة ----------------
OWNER_WHATSAPP = "201062856027"
INSTAPAY_ACCOUNT = "saeedomar@instapay"

# ---------------- دوال مساعدة ----------------
def shipping_price(govern):
    ship = {
        "القاهرة": 50,
        "الجيزة": 60,
        "القليوبية": 70,
        "الإسكندرية": 80,
        "الدلتا": 70,
        "الصعيد": 90,
        "البحر الأحمر": 100
    }
    return ship.get(govern, 100)

# ---------------- بيانات الأقسام ----------------
CATEGORIES = {
    "air_fryer": "اير فراير Air Fryer",
    "perineum": "عجان Perineum",
    "mixer": "خلاط Mixer",
    "hand_blender": "هاند بلندر Hand Blender",
    "egg_beater": "مضرب بيض Egg Beater",
    "grinder": "مطحنه Grinder",
    "kibbeh": "كبه Kibbeh",
    "washing_machine": "مكنسه غسيل Washing Machine",
    "vacuum_cleaner": "مكنسه كهربائيه Vacuum Cleaner",
    "kettle": "كاتل Kettle",
    "coffee_machine": "ماكينه قهوه Coffee Machine",
    "tea_thermos": "ترمس شاي Tea Thermos",
    "water_cooler": "مبرد مياه Water Cooler",
    "iron": "مكواه Iron",
    "pressure_cooker": "حله ضغط Pressure Cooker",
    "radio": "راديو Radio",
    "orange_juicer": "عصاره برتقال Orange Juicer",
    "fruit_juicer": "عصاره فواكه Fruit Juicer",
    "sandwich_maker": "ساندوتش ميكر Sandwich Maker",
    "cake_maker": "قالب كيك Cake Maker",
    "small_washing_machine": "غساله صغيره Small Washing Machine",
    "steam_device": "جهاز البخار Steam Device",
    "microwave": "ميكروويف Microwave",
    "stainless_set": "طقم استانلس Stainless Steel Set",
    "broast_machine": "ماكينه بروست Broast Machine",
    "flashlight": "كشاف Flashlight"
}

# ---------------- صفحات المستخدم ----------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email_phone = request.form.get("email_phone","").strip()
        password = request.form.get("password","").strip()
        user = User.query.filter_by(email_phone=email_phone, password=password).first()
        if user:
            session["user_id"] = user.id
            session["user_name"] = user.name
            flash(f"مرحبًا {user.name}", "success")
            return redirect(url_for("home"))
        else:
            flash("الإيميل أو كلمة المرور غير صحيحة", "error")
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email_phone = request.form.get("email_phone","").strip()
        password = request.form.get("password","").strip()

        existing = User.query.filter_by(email_phone=email_phone).first()
        if existing:
            flash("المستخدم موجود بالفعل", "error")
            return redirect(url_for("register"))

        new_user = User(name=name, email_phone=email_phone, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash("تم إنشاء الحساب بنجاح، سجل دخولك الآن", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    flash("تم تسجيل الخروج", "info")
    return redirect(url_for("login"))

# ---------------- صفحات الموقع ----------------
@app.route("/")
def home():
    prods = Product.query.order_by(Product.created_at.desc()).limit(8).all()
    return render_template("index.html", products=prods, categories=CATEGORIES)

@app.route("/category/<cat>")
def show_category(cat):
    if cat not in CATEGORIES:
        return "القسم غير موجود", 404
    prods = Product.query.filter_by(category=cat).all()
    return render_template("category.html", category_key=cat, category_title=CATEGORIES[cat], products=prods)

@app.route("/product/<int:pid>")
def show_product(pid):
    p = Product.query.get_or_404(pid)
    specs = p.specs.split("||") if p.specs else []
    return render_template("product.html", product=p, specs=specs)

@app.route("/checkout/<int:pid>")
def checkout(pid):
    p = Product.query.get_or_404(pid)
    return render_template("checkout.html", product=p)

@app.route("/confirm", methods=["POST"])
def confirm():
    fullname = request.form.get("fullname","").strip()
    phone = request.form.get("phone","").strip()
    govern = request.form.get("govern","").strip()
    address = request.form.get("address","").strip()
    pay = request.form.get("pay","cod")
    product_name = request.form.get("product_name","")
    price = float(request.form.get("price","0") or 0)
    shipping = float(shipping_price(govern))
    total = price + shipping

    order = Order(
        product_name=product_name,
        price=price,
        fullname=fullname,
        phone=phone,
        govern=govern,
        address=address,
        pay_method=pay,
        shipping=shipping,
        total=total
    )
    db.session.add(order)
    db.session.commit()

    if pay == "instapay":
        text = f"تم دفع طلب: {product_name} | المبلغ: {int(total)} جنيه | الاسم: {fullname} | الموبايل: {phone} | العنوان: {govern} - {address}"
        wa_link = f"https://wa.me/{OWNER_WHATSAPP}?text={urllib.parse.quote(text)}"
        return render_template("confirm.html", pay="instapay", product=product_name, price=int(total), wa_link=wa_link, instapay_account=INSTAPAY_ACCOUNT)
    else:
        text = f"طلب جديد: {product_name} | الدفع عند الاستلام | الاسم: {fullname} | الموبايل: {phone} | العنوان: {govern} - {address} | السعر: {int(total)} جنيه"
        wa_link = f"https://wa.me/{OWNER_WHATSAPP}?text={urllib.parse.quote(text)}"
        return render_template("confirm.html", pay="cod", product=product_name, price=int(total), wa_link=wa_link)


@app.route("/about")
def about():
    return render_template("about.html")

# ---------------- لوحة الإدارة ----------------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("admin_logged"):
            return f(*args, **kwargs)
        return redirect(url_for("admin_login"))
    return wrapper

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        user = request.form.get("username","")
        pwd = request.form.get("password","")
        if user == ADMIN_USERNAME and pwd == ADMIN_PASSWORD:
            session["admin_logged"] = True
            flash("تم تسجيل الدخول كمسؤول", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("اسم مستخدم أو كلمة مرور خاطئة", "error")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged", None)
    flash("تم تسجيل الخروج", "info")
    return redirect(url_for("admin_login"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    prods = Product.query.order_by(Product.created_at.desc()).all()
    orders = Order.query.order_by(Order.created_at.desc()).limit(20).all()
    return render_template("admin_dashboard.html", products=prods, orders=orders)

@app.route("/admin/product/new", methods=["GET","POST"])
@admin_required
def admin_product_new():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        category = request.form.get("category","").strip()
        price = float(request.form.get("price","0") or 0)
        image = request.form.get("image","/static/images/placeholder.jpg").strip()
        specs = request.form.get("specs","").strip()
        rating = float(request.form.get("rating","0") or 0)
        p = Product(name=name, category=category, price=price, image=image, specs=specs, rating=rating)
        db.session.add(p)
        db.session.commit()
        flash("تم إضافة المنتج", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin_product_form.html", categories=CATEGORIES, action="إضافة")

@app.route("/admin/product/edit/<int:pid>", methods=["GET","POST"])
@admin_required
def admin_product_edit(pid):
    p = Product.query.get_or_404(pid)
    if request.method == "POST":
        p.name = request.form.get("name","").strip()
        p.category = request.form.get("category","").strip()
        p.price = float(request.form.get("price","0") or 0)
        p.image = request.form.get("image","/static/images/placeholder.jpg").strip()
        p.specs = request.form.get("specs","").strip()
        p.rating = float(request.form.get("rating","0") or 0)
        db.session.commit()
        flash("تم تعديل المنتج", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin_edit.html", product=p, categories=CATEGORIES)

@app.route("/admin/product/delete/<int:pid>", methods=["POST"])
@admin_required
def admin_product_delete(pid):
    p = Product.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash("تم حذف المنتج", "info")
    return redirect(url_for("admin_dashboard"))

# ---------------- تشغيل التطبيق ----------------
# إنشاء الجداول عند بدء التشغيل للتأكد من وجودها
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
