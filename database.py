import sqlite3

def create_tables():
    conn = sqlite3.connect("medsched.db")
    cursor = conn.cursor()

    # Doctors Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        specialization TEXT,
        email TEXT
    )
    """)

    # Availability Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS availability (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER,
        date TEXT,
        time TEXT,
        status TEXT
    )
    """)

    # Appointments Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT,
    age INTEGER,
    email TEXT,
    phone TEXT,
    department TEXT,
    severity TEXT,
    doctor_name TEXT,
    date TEXT,
    time TEXT
)
    """)

    conn.commit()
    conn.close()


def insert_sample_data():
    conn = sqlite3.connect("medsched.db")
    cursor = conn.cursor()

    # 🔹 Check if doctors already exist
    cursor.execute("SELECT COUNT(*) FROM doctors")
    count = cursor.fetchone()[0]

    if count == 0:

        # 🔹 Doctors for each department
        doctors = [
            ("Dr. Kumar", "General"),
            ("Dr. Raj", "Cardiology"),
            ("Dr. Meera", "Dermatology"),
            ("Dr. Arjun", "ENT"),
            ("Dr. Priya", "Orthopedics"),
            ("Dr. Neha", "Pediatrics"),
            ("Dr. Anjali", "Gynecology"),
            ("Dr. Vikram", "Neurology"),
            ("Dr. Sanjay", "Ophthalmology"),
            ("Dr. Ramesh", "Psychiatry"),
            ("Dr. Deepak", "Dentistry")
        ]

        for name, dept in doctors:
            cursor.execute(
                "INSERT INTO doctors (name, specialization, email) VALUES (?, ?, ?)",
                (name, dept, f"{name.lower().replace(' ', '')}@hospital.com")
            )

        conn.commit()

        # 🔹 Get doctor IDs
        cursor.execute("SELECT id FROM doctors")
        doctors_ids = cursor.fetchall()

        # 🔹 Time slots
        time_slots = ["10:00 AM", "11:00 AM", "12:00 PM", "2:00 PM", "3:00 PM"]

        # 🔹 Generate availability for March
        year = 2026

        for doctor in doctors_ids:
            doctor_id = doctor[0]

            for day in range(1, 32):
                date_str = f"{year}-03-{day:02d}"

                for time in time_slots:
                    cursor.execute("""
                    INSERT INTO availability (doctor_id, date, time, status)
                    VALUES (?, ?, ?, 'Available')
                    """, (doctor_id, date_str, time))

    conn.commit()
    conn.close()