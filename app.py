import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
csrf = CSRFProtect(app)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY o‘rnatilmagan")

DATABASE = "travel.db"

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


@app.route("/search")
def search():
    city = request.args.get("city", "").strip()

    db = get_db()
    results = db.execute(
        "SELECT * FROM destinations WHERE name LIKE ?",
        (f"%{city}%",)
    ).fetchall()

    favorite_ids = []
    if "user_id" in session:
        favorites = db.execute(
            "SELECT destination_id FROM favorites WHERE user_id = ?",
            (session["user_id"],)
        ).fetchall()
        favorite_ids = [item["destination_id"] for item in favorites]

    db.close()

    return render_template(
        "search.html",
        results=results,
        city=city,
        favorite_ids=favorite_ids
    )

@app.route("/")
def index():
    db = get_db()

    destinations = db.execute(
        "SELECT * FROM destinations"
    ).fetchall()

    hotels = db.execute("""
        SELECT hotels.*, destinations.name AS destination_name
        FROM hotels
        LEFT JOIN destinations
        ON hotels.destination_id = destinations.id
    """).fetchall()

    favorite_ids = []

    if "user_id" in session:
        favorites = db.execute(
            "SELECT destination_id FROM favorites WHERE user_id = ?",
            (session["user_id"],)
        ).fetchall()

        favorite_ids = [item["destination_id"] for item in favorites]

    db.close()

    return render_template(
        "index.html",
        destinations=destinations,
        hotels=hotels,
        favorite_ids=favorite_ids
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            flash("Barcha maydonlarni to'ldiring. Parol kamida 8 belgidan iborat bo'lsin.")
            return redirect(url_for("register"))

        db = get_db()

        existing_user = db.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()

        if existing_user:
            db.close()
            flash("Bu email allaqachon ro'yxatdan o'tgan.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        db.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password)
        )

        db.commit()
        db.close()

        flash("Ro'yxatdan muvaffaqiyatli o'tdingiz!")
        return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["is_admin"] = user["is_admin"]
            flash("Tizimga muvaffaqiyatli kirdingiz!")
            return redirect(url_for("index"))

        flash("Email yoki parol noto'g'ri.")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Tizimdan muvaffaqiyatli chiqdingiz!")
    return redirect(url_for("index"))


@app.route("/trips", methods=["GET", "POST"])
def trips():
    if "user_id" not in session:
        flash("Sayohat rejasini yaratish uchun avval tizimga kiring.")
        return redirect(url_for("login"))

    db = get_db()

    if request.method == "POST":
        destination = request.form.get("destination", "").strip()
        start_date = request.form.get("start_date", "")
        end_date = request.form.get("end_date", "")
        notes = request.form.get("notes", "").strip()
        hotel_id = request.form.get("hotel_id") or None

        if not destination or not start_date or not end_date:
            db.close()
            flash("Manzil va safar sanalarini to'ldiring.")
            return redirect(url_for("trips"))

        if end_date < start_date:
            db.close()
            flash("Qaytish sanasi boshlanish sanasidan oldin bo'lmasligi kerak.")
            return redirect(url_for("trips"))

        db.execute(
            """INSERT INTO trips
               (user_id, destination, start_date, end_date, notes, hotel_id)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (session["user_id"], destination, start_date, end_date, notes, hotel_id)
        )
        db.commit()
        flash("Sayohat rejangiz saqlandi!")

    user_trips = db.execute(
        """SELECT trips.*, hotels.name AS hotel_name
           FROM trips
           LEFT JOIN hotels ON trips.hotel_id = hotels.id
           WHERE trips.user_id = ?
           ORDER BY trips.start_date""",
        (session["user_id"],)
    ).fetchall()

    hotels = db.execute("SELECT * FROM hotels ORDER BY name").fetchall()

    db.close()
    return render_template("trips.html", trips=user_trips, hotels=hotels)



@app.route("/delete-trip/<int:trip_id>", methods=["POST"])
def delete_trip(trip_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    db.execute(
        "DELETE FROM trips WHERE id = ? AND user_id = ?",
        (trip_id, session["user_id"])
    )
    db.commit()
    db.close()

    flash("Sayohat rejasi o‘chirildi!")
    return redirect(url_for("trips"))


@app.route("/edit-trip/<int:trip_id>", methods=["GET", "POST"])
def edit_trip(trip_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()

    trip = db.execute(
        "SELECT * FROM trips WHERE id = ? AND user_id = ?",
        (trip_id, session["user_id"])
    ).fetchone()

    if trip is None:
        db.close()
        flash("Sayohat rejasi topilmadi.")
        return redirect(url_for("trips"))

    if request.method == "POST":
        destination = request.form.get("destination", "").strip()
        start_date = request.form.get("start_date", "")
        end_date = request.form.get("end_date", "")
        notes = request.form.get("notes", "").strip()
        hotel_id = request.form.get("hotel_id") or None

        if not destination or not start_date or not end_date:
            db.close()
            flash("Barcha kerakli maydonlarni to‘ldiring.")
            return redirect(url_for("edit_trip", trip_id=trip_id))

        if end_date < start_date:
            db.close()
            flash("Qaytish sanasi boshlanish sanasidan oldin bo‘lmasligi kerak.")
            return redirect(url_for("edit_trip", trip_id=trip_id))

        db.execute(
            """UPDATE trips
               SET destination = ?, start_date = ?, end_date = ?, notes = ?,
                   hotel_id = ?
               WHERE id = ? AND user_id = ?""",
            (destination, start_date, end_date, notes, hotel_id,
             trip_id, session["user_id"])
        )
        db.commit()
        db.close()

        flash("Sayohat rejangiz yangilandi!")
        return redirect(url_for("trips"))

    hotels = db.execute("SELECT * FROM hotels ORDER BY name").fetchall()
    db.close()
    return render_template("edit_trip.html", trip=trip, hotels=hotels)

if __name__ == "__main__":
    app.run(debug=True)

@app.route("/favorite/<int:destination_id>", methods=["POST"])
def add_favorite(destination_id):
    if "user_id" not in session:
        flash("Sevimlilarga qo‘shish uchun avval tizimga kiring.")
        return redirect(url_for("login"))

    db = get_db()

    destination = db.execute(
        "SELECT id FROM destinations WHERE id = ?",
        (destination_id,)
    ).fetchone()

    if destination:
        db.execute(
            "INSERT OR IGNORE INTO favorites (user_id, destination_id) VALUES (?, ?)",
            (session["user_id"], destination_id)
        )
        db.commit()
        flash("Yo‘nalish sevimlilarga qo‘shildi!")

    db.close()
    return redirect(url_for("index"))

@app.route("/unfavorite/<int:destination_id>", methods=["POST"])
def remove_favorite(destination_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    db.execute(
        "DELETE FROM favorites WHERE user_id = ? AND destination_id = ?",
        (session["user_id"], destination_id)
    )
    db.commit()
    db.close()

    flash("Yo‘nalish sevimlilardan olib tashlandi!")
    return redirect(url_for("favorites"))

@app.route("/favorites")
def favorites():
    if "user_id" not in session:
        flash("Sevimli yo‘nalishlarni ko‘rish uchun tizimga kiring.")
        return redirect(url_for("login"))

    db = get_db()

    favorite_destinations = db.execute("""
        SELECT destinations.*
        FROM favorites
        JOIN destinations
        ON favorites.destination_id = destinations.id
        WHERE favorites.user_id = ?
        ORDER BY destinations.name
    """, (session["user_id"],)).fetchall()

    db.close()

    return render_template(
        "favorites.html",
        destinations=favorite_destinations
    )


@app.route("/hotels")
def hotels():
    db = get_db()

    hotel_list = db.execute("""
        SELECT hotels.*, destinations.name AS destination_name
        FROM hotels
        LEFT JOIN destinations
        ON hotels.destination_id = destinations.id
        ORDER BY hotels.name
    """).fetchall()

    db.close()

    return render_template("hotels.html", hotels=hotel_list)


@app.route("/hotel/<int:hotel_id>")
def hotel_detail(hotel_id):
    db = get_db()

    hotel = db.execute("""
        SELECT hotels.*, destinations.name AS destination_name
        FROM hotels
        LEFT JOIN destinations
        ON hotels.destination_id = destinations.id
        WHERE hotels.id = ?
    """, (hotel_id,)).fetchone()

    db.close()

    if hotel is None:
        flash("Mehmonxona topilmadi.")
        return redirect(url_for("hotels"))

    return render_template("hotel_detail.html", hotel=hotel)


def admin_required():
    return "user_id" in session and session.get("is_admin") == 1


@app.route("/admin")
def admin():
    if not admin_required():
        flash("Bu sahifa faqat administratorlar uchun.")
        return redirect(url_for("index"))

    db = get_db()
    destinations = db.execute("SELECT * FROM destinations").fetchall()
    hotels = db.execute("SELECT * FROM hotels").fetchall()
    users = db.execute(
        "SELECT id, name, email, is_admin FROM users"
    ).fetchall()
    trips = db.execute("SELECT * FROM trips").fetchall()
    db.close()

    return render_template(
        "admin.html",
        destinations=destinations,
        hotels=hotels,
        users=users,
        trips=trips
    )


@app.route("/admin/destination/add", methods=["POST"])
def admin_add_destination():
    if not admin_required():
        flash("Ruxsat yo‘q.")
        return redirect(url_for("index"))

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    country = request.form.get("country", "").strip()

    if not name or not description or not country:
        flash("Barcha maydonlarni to‘ldiring.")
        return redirect(url_for("admin"))

    db = get_db()
    db.execute(
        "INSERT INTO destinations (name, description, country) VALUES (?, ?, ?)",
        (name, description, country)
    )
    db.commit()
    db.close()

    flash("Yangi yo‘nalish qo‘shildi!")
    return redirect(url_for("admin"))


@app.route("/admin/destination/delete/<int:destination_id>", methods=["POST"])
def admin_delete_destination(destination_id):
    if not admin_required():
        flash("Ruxsat yo‘q.")
        return redirect(url_for("index"))

    db = get_db()

    linked_hotels = db.execute(
        "SELECT COUNT(*) FROM hotels WHERE destination_id = ?",
        (destination_id,)
    ).fetchone()[0]

    linked_favorites = db.execute(
        "SELECT COUNT(*) FROM favorites WHERE destination_id = ?",
        (destination_id,)
    ).fetchone()[0]

    if linked_hotels or linked_favorites:
        db.close()
        flash("Bu yo‘nalishga mehmonxona yoki sevimli yozuvlar bog‘langan. Avval ularni boshqaring.")
        return redirect(url_for("admin"))

    db.execute("DELETE FROM destinations WHERE id = ?", (destination_id,))
    db.commit()
    db.close()

    flash("Yo‘nalish o‘chirildi.")
    return redirect(url_for("admin"))


@app.route("/admin/hotel/add", methods=["POST"])
def admin_add_hotel():
    if not admin_required():
        flash("Ruxsat yo‘q.")
        return redirect(url_for("index"))

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    destination_id = request.form.get("destination_id", "").strip()

    if not name or not description or not destination_id:
        flash("Barcha maydonlarni to‘ldiring.")
        return redirect(url_for("admin"))

    db = get_db()
    destination = db.execute(
        "SELECT id FROM destinations WHERE id = ?",
        (destination_id,)
    ).fetchone()

    if not destination:
        db.close()
        flash("Bunday yo‘nalish topilmadi.")
        return redirect(url_for("admin"))

    db.execute(
        """INSERT INTO hotels (name, description, destination_id)
           VALUES (?, ?, ?)""",
        (name, description, destination_id)
    )
    db.commit()
    db.close()

    flash("Yangi mehmonxona qo‘shildi!")
    return redirect(url_for("admin"))


@app.route("/admin/hotel/delete/<int:hotel_id>", methods=["POST"])
def admin_delete_hotel(hotel_id):
    if not admin_required():
        flash("Ruxsat yo‘q.")
        return redirect(url_for("index"))

    db = get_db()
    db.execute("DELETE FROM hotels WHERE id = ?", (hotel_id,))
    db.commit()
    db.close()

    flash("Mehmonxona o‘chirildi.")
    return redirect(url_for("admin"))
