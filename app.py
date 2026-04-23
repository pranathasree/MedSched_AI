from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
import re
import random
from datetime import datetime, date
from agent import analyze_symptoms
from database import create_tables, insert_sample_data
from email_service import send_email, send_otp_email
from calendar_service import create_calendar_event

app = Flask(__name__)
app.secret_key = "medsched_secret_key"

# Initialize database
create_tables()
insert_sample_data()


def generate_otp():
    return str(random.randint(100000, 999999))


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form["name"].strip()
        age = request.form["age"]
        email = request.form["email"].strip()
        phone = request.form["phone"]
        preferred_date = request.form["preferred_date"]
        symptoms = request.form["symptoms"].strip()

        # ========================
        # NAME VALIDATION
        # ========================

        if not re.match(r"^[A-Za-z ]{3,50}$", name):
            return "Invalid name. Only letters allowed."

        if not re.search(r"[AEIOUaeiou]", name):
            return "Please enter a valid name."

        # ========================
        # AGE VALIDATION
        # ========================

        try:
            age = int(age)
            if age <= 0 or age > 120:
                return "Invalid age."
        except:
            return "Age must be a number."

        # ========================
        # PHONE VALIDATION
        # ========================

        if not re.match(r"^[6-9][0-9]{9}$", phone):
            return "Invalid phone number."

        # ========================
        # SYMPTOMS VALIDATION
        # ========================

        if len(symptoms) < 10:
            return "Please describe symptoms clearly."

        if not re.search(r"[A-Za-z]", symptoms):
            return "Symptoms must contain medical description."

        if re.match(r"^[0-9 ]+$", symptoms):
            return "Symptoms cannot be numbers only."

        valid_symptoms = [
            "pain","fever","cough","cold","headache","chest","breathing",
            "vomiting","nausea","dizziness","infection","injury",
            "tooth","ear","eye","skin","allergy","swelling","fracture",
            "burn","bleeding","weakness","fatigue","back","stomach"
        ]

        symptoms_lower = symptoms.lower()

        if not any(word in symptoms_lower for word in valid_symptoms):
            return "Please enter real medical symptoms (example: chest pain, fever, headache)."

        # ========================
        # DATE VALIDATION
        # ========================

        try:
            selected_date = datetime.strptime(preferred_date, "%Y-%m-%d").date()
        except:
            return "Invalid date format."

        if selected_date < date.today():
            return "Cannot book appointment for past dates."

        # ========================
        # EMAIL VALIDATION
        # ========================

        email_pattern = r'^(?=.*[A-Za-z])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(email_pattern, email):
            return "Please enter a valid email address."

        # ========================
        # GENERATE OTP
        # ========================

        otp = generate_otp()

        session["otp"] = otp
        session["form_data"] = {
            "name": name,
            "age": age,
            "email": email,
            "phone": phone,
            "preferred_date": preferred_date,
            "symptoms": symptoms
        }

        # Send OTP
        try:
            send_otp_email(email, otp)
        except Exception as e:
            print("OTP Email failed:", e)

        return redirect(url_for("verify_otp"))

    return render_template("index.html")


@app.route("/verify", methods=["GET", "POST"])
def verify_otp():

    if request.method == "POST":

        user_otp = request.form["otp"]

        if user_otp != session.get("otp"):
            return render_template("verify_otp.html", error="Invalid OTP")

        data = session.get("form_data")

        name = data["name"]
        age = data["age"]
        email = data["email"]
        phone = data["phone"]
        preferred_date = data["preferred_date"]
        symptoms = data["symptoms"]

        specialization = analyze_symptoms(symptoms)

        conn = sqlite3.connect("medsched.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT doctors.name, doctors.email, availability.date, availability.time
        FROM doctors
        JOIN availability ON doctors.id = availability.doctor_id
        WHERE doctors.specialization = ?
        AND availability.date = ?
        AND availability.status = 'Available'
        LIMIT 1
        """, (specialization, preferred_date))

        result = cursor.fetchone()

        if not result:
            conn.close()
            return "No doctor available for selected date."

        doctor, doctor_email, date_slot, time = result

        # Insert appointment
        cursor.execute("""
        INSERT INTO appointments
        (patient_name, age, email, phone, department, doctor_name, date, time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, age, email, phone, specialization, doctor, date_slot, time))

        # Update availability
        cursor.execute("""
        UPDATE availability
        SET status='Booked'
        WHERE doctor_id = (
            SELECT id FROM doctors WHERE name = ?
        )
        AND date = ?
        AND time = ?
        """, (doctor, date_slot, time))

        conn.commit()
        conn.close()

        # ========================
        # SEND CONFIRMATION EMAIL
        # ========================

        try:
            send_email(email, name, specialization, doctor, date_slot, time)
        except Exception as e:
            print("Email sending failed:", e)

        # ========================
        # CREATE GOOGLE CALENDAR EVENT
        # ========================

        try:
            create_calendar_event(name, doctor, date_slot, time, doctor_email)
        except Exception as e:
            print("Calendar creation failed:", e)

        # Clear session
        session.pop("otp", None)
        session.pop("form_data", None)

        return render_template(
            "confirmation.html",
            name=name,
            department=specialization,
            doctor=doctor,
            date=date_slot,
            time=time
        )

    return render_template("verify_otp.html")


if __name__ == "__main__":
    app.run(debug=True)