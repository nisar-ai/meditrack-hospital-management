from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort
)

import os
from datetime import timedelta
from functools import wraps

from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.security import check_password_hash, generate_password_hash

import oracledb
from db import get_connection


# ==========================================================
# STEP 49: APPLICATION SECURITY CONFIGURATION
# ==========================================================

load_dotenv()

app = Flask(__name__)

# Secret key
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError(
        "SECRET_KEY is missing from environment variables"
    )

# Session security
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# False locally; set SESSION_COOKIE_SECURE=True on HTTPS hosting
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
)

# Session expiration
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

# CSRF protection
app.config["WTF_CSRF_ENABLED"] = True
app.config["WTF_CSRF_TIME_LIMIT"] = 3600

csrf = CSRFProtect(app)


# ==========================================================
# STEP 45: USER LOGIN AND AUTHENTICATION
# ==========================================================

# Protect the application from unauthorized access.

@app.before_request
def require_login():

    public_endpoints = ["login", "static"]

    if request.endpoint in public_endpoints:
        return None

    if "user_id" not in session:
        return redirect(url_for("login"))


# ==========================================================
# LOGIN ROUTE
# ==========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash(
                "Please enter both username and password.",
                "warning"
            )
            return redirect(url_for("login"))

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    user_id,
                    username,
                    password_hash,
                    full_name,
                    role,
                    is_active
                FROM users
                WHERE UPPER(username) = UPPER(:username)
            """, {"username": username})

            user = cursor.fetchone()

            if not user:
                flash(
                    "Invalid username or password.",
                    "danger"
                )
                return redirect(url_for("login"))

            user_id = user[0]
            stored_username = user[1]
            password_hash = user[2]
            full_name = user[3]
            role = user[4]
            is_active = user[5]

            if str(is_active).upper() != "Y":
                flash(
                    "Your account is inactive. Contact the administrator.",
                    "danger"
                )
                return redirect(url_for("login"))

            if not password_hash or not check_password_hash(
                password_hash, password
            ):
                flash(
                    "Invalid username or password.",
                    "danger"
                )
                return redirect(url_for("login"))

            session.clear()
            session.permanent = True

            session["user_id"] = user_id
            session["username"] = stored_username
            session["full_name"] = full_name
            session["role"] = role

            flash(f"Welcome, {full_name}!", "success")

            return redirect(url_for("home"))

        except Exception as error:
            print("LOGIN ERROR:", error)

            flash(
                "Unable to log in. Please try again.",
                "danger"
            )

            return redirect(url_for("login"))

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("login.html")


# ==========================================================
# LOGOUT ROUTE
# ==========================================================

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have successfully logged out.",
        "success"
    )

    return redirect(url_for("login"))


# =====================================================
# 1. HOSPITAL DASHBOARD
# =====================================================


# ==========================================================
# STEP 48: IMPROVED DASHBOARD
# ==========================================================


@app.route("/")
def home():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # 1. Total patients
        cursor.execute("""
            SELECT COUNT(*)
            FROM patients
        """)
        total_patients = cursor.fetchone()[0]

        # 2. Total doctors
        cursor.execute("""
            SELECT COUNT(*)
            FROM doctors
        """)
        total_doctors = cursor.fetchone()[0]

        # 3. Total appointments
        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments
        """)
        total_appointments = cursor.fetchone()[0]

        # 4. Pending appointments
        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments
            WHERE UPPER(appointment_status) = 'PENDING'
        """)
        pending_appointments = cursor.fetchone()[0]

        # 5. Total admissions
        cursor.execute("""
            SELECT COUNT(*)
            FROM admissions
            WHERE UPPER(admission_status) = 'ADMITTED'
        """)
        total_admissions = cursor.fetchone()[0]

        # 6. Total active medicines
        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE UPPER(medicine_status) = 'ACTIVE'
        """)
        total_medicines = cursor.fetchone()[0]

        # 7. Total invoices
        cursor.execute("""
            SELECT COUNT(*)
            FROM invoices
        """)
        total_invoices = cursor.fetchone()[0]

        # 8. Total revenue received
        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE UPPER(payment_status) = 'COMPLETED'
        """)
        total_revenue = cursor.fetchone()[0]

        return render_template(
            "index.html",
            total_patients=total_patients,
            total_doctors=total_doctors,
            total_appointments=total_appointments,
            pending_appointments=pending_appointments,
            total_admissions=total_admissions,
            total_medicines=total_medicines,
            total_invoices=total_invoices,
            total_revenue=total_revenue
        )

    except Exception as error:
        print("DASHBOARD ERROR:", error)

        flash("Unable to load dashboard information.", "danger")

        return render_template(
            "index.html",
            total_patients=0,
            total_doctors=0,
            total_appointments=0,
            pending_appointments=0,
            total_admissions=0,
            total_medicines=0,
            total_invoices=0,
            total_revenue=0
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =====================================================
# 3. REGISTER NEW PATIENT
# =====================================================
@app.route("/patients")
def patients():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                patient_id,
                first_name,
                last_name,
                date_of_birth,
                gender,
                phone,
                email,
                blood_group,
                patient_status
            FROM patients
            WHERE LOWER(first_name) LIKE LOWER(:search)
               OR LOWER(last_name) LIKE LOWER(:search)
               OR phone LIKE :search
               OR TO_CHAR(patient_id) LIKE :search
            ORDER BY patient_id DESC
        """, {"search": "%" + search + "%"})

        rows = cursor.fetchall()

        columns = [column[0].lower() for column in cursor.description]

        patient_list = [
            dict(zip(columns, row))
            for row in rows
        ]

        return render_template(
            "patients.html",
            patients=patient_list,
            search=search
        )

    except Exception as error:
        print("PATIENTS PAGE ERROR:", error)
        flash("Unable to load patients.", "danger")

        return render_template(
            "patients.html",
            patients=[],
            search=search
        )

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

@app.route("/patients/add", methods=["POST"])
def add_patient():

    connection = None
    cursor = None

    try:
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        dob = request.form.get("date_of_birth") or None
        gender = request.form["gender"]
        blood_group = request.form.get("blood_group") or None
        phone = request.form["phone"].strip()
        email = request.form.get("email") or None
        address = request.form.get("address") or None
        emergency_name = request.form.get("emergency_contact_name") or None
        emergency_phone = request.form.get("emergency_contact_phone") or None

        if not first_name or not last_name or not phone:
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("patients"))

        if gender not in ("MALE", "FEMALE", "OTHER"):
            flash("Please select a valid gender.", "danger")
            return redirect(url_for("patients"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO patients (
                first_name, last_name, date_of_birth, gender,
                blood_group, phone, email, address,
                emergency_contact_name, emergency_contact_phone
            )
            VALUES (
                :first_name, :last_name,
                TO_DATE(:dob, 'YYYY-MM-DD'),
                :gender, :blood_group, :phone, :email,
                :address, :emergency_name, :emergency_phone
            )
        """, {
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob,
            "gender": gender,
            "blood_group": blood_group,
            "phone": phone,
            "email": email,
            "address": address,
            "emergency_name": emergency_name,
            "emergency_phone": emergency_phone
        })

        connection.commit()
        flash("Patient registered successfully!", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Patient Registration Error:", error)
        flash(f"Patient registration failed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("patients"))


# =====================================================
# 4. EDIT PATIENT - DISPLAY FORM
# =====================================================

@app.route("/patients/edit/<int:patient_id>")
def edit_patient(patient_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                patient_id, first_name, last_name,
                TO_CHAR(date_of_birth, 'YYYY-MM-DD'),
                gender, blood_group, phone, email,
                address, emergency_contact_name,
                emergency_contact_phone
            FROM patients
            WHERE patient_id = :patient_id
        """, {"patient_id": patient_id})

        patient = cursor.fetchone()

        if not patient:
            flash("Patient not found.", "danger")
            return redirect(url_for("patients"))

        return render_template(
            "edit_patient.html",
            patient=patient
        )

    except Exception as error:
        print("Edit Patient Error:", error)
        return f"Edit patient error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 5. UPDATE PATIENT INFORMATION
# =====================================================

@app.route("/patients/update/<int:patient_id>", methods=["POST"])
def update_patient(patient_id):

    connection = None
    cursor = None

    try:
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        dob = request.form.get("date_of_birth") or None
        gender = request.form["gender"]
        blood_group = request.form.get("blood_group") or None
        phone = request.form["phone"].strip()
        email = request.form.get("email") or None
        address = request.form.get("address") or None
        emergency_name = request.form.get("emergency_contact_name") or None
        emergency_phone = request.form.get("emergency_contact_phone") or None

        if not first_name or not last_name or not phone:
            flash("First name, last name and phone are required.", "danger")
            return redirect(url_for("edit_patient", patient_id=patient_id))

        if gender not in ("MALE", "FEMALE", "OTHER"):
            flash("Please select a valid gender.", "danger")
            return redirect(url_for("edit_patient", patient_id=patient_id))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE patients
            SET
                first_name = :first_name,
                last_name = :last_name,
                date_of_birth = TO_DATE(:dob, 'YYYY-MM-DD'),
                gender = :gender,
                blood_group = :blood_group,
                phone = :phone,
                email = :email,
                address = :address,
                emergency_contact_name = :emergency_name,
                emergency_contact_phone = :emergency_phone
            WHERE patient_id = :patient_id
        """, {
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob,
            "gender": gender,
            "blood_group": blood_group,
            "phone": phone,
            "email": email,
            "address": address,
            "emergency_name": emergency_name,
            "emergency_phone": emergency_phone,
            "patient_id": patient_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Patient not found.", "danger")
        else:
            connection.commit()
            flash("Patient information updated successfully!", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Update Patient Error:", error)
        flash(f"Patient update failed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("patients"))


# =====================================================
# 6. DEACTIVATE PATIENT
# =====================================================

@app.route("/patients/deactivate/<int:patient_id>", methods=["POST"])
def deactivate_patient(patient_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE patients
            SET patient_status = 'INACTIVE'
            WHERE patient_id = :patient_id
        """, {"patient_id": patient_id})

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Patient not found.", "danger")
        else:
            connection.commit()
            flash("Patient deactivated successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Deactivate Patient Error:", error)
        flash(f"Unable to deactivate patient: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("patients"))


# =====================================================
# 7. REACTIVATE PATIENT
# =====================================================

@app.route("/patients/activate/<int:patient_id>", methods=["POST"])
def activate_patient(patient_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE patients
            SET patient_status = 'ACTIVE'
            WHERE patient_id = :patient_id
        """, {"patient_id": patient_id})

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Patient not found.", "danger")
        else:
            connection.commit()
            flash("Patient reactivated successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Activate Patient Error:", error)
        flash(f"Unable to reactivate patient: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("patients"))


# =====================================================
# 8. DOCTOR MANAGEMENT - VIEW AND SEARCH
# =====================================================


@app.route("/doctors")
def doctors():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                d.doctor_id,
                d.first_name,
                d.last_name,
                d.specialization,
                d.gender,
                d.phone,
                d.email,
                d.consultation_fee,
                d.years_experience,
                d.availability_status,
                d.dept_id,
                dep.dept_name
            FROM doctors d
            JOIN departments dep
                ON d.dept_id = dep.dept_id
        """

        if search:
            sql += """
                WHERE TO_CHAR(d.doctor_id) LIKE :search
                OR LOWER(d.first_name) LIKE LOWER(:search)
                OR LOWER(d.last_name) LIKE LOWER(:search)
                OR LOWER(d.specialization) LIKE LOWER(:search)
                OR LOWER(dep.dept_name) LIKE LOWER(:search)
            """

            cursor.execute(
                sql + " ORDER BY d.doctor_id DESC",
                {"search": f"%{search}%"}
            )

        else:
            cursor.execute(
                sql + " ORDER BY d.doctor_id DESC"
            )

        doctor_records = cursor.fetchall()

        cursor.execute("""
            SELECT dept_id, dept_name
            FROM departments
            WHERE active_status = 'ACTIVE'
            ORDER BY dept_name
        """)

        departments = cursor.fetchall()

        return render_template(
            "doctors.html",
            doctors=doctor_records,
            departments=departments,
            search=search
        )

    except Exception as error:
        import traceback

        print("\n========== DOCTOR PAGE ERROR ==========")
        traceback.print_exc()
        print("=======================================\n")

        return f"Doctor page error: {error}", 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

# =====================================================
# 9. REGISTER NEW DOCTOR
# =====================================================

@app.route("/doctors/add", methods=["POST"])
def add_doctor():

    connection = None
    cursor = None

    try:
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        dept_id = request.form["dept_id"]
        specialization = request.form["specialization"].strip()
        gender = request.form["gender"]
        phone = request.form["phone"].strip()
        email = request.form.get("email") or None
        fee = request.form["consultation_fee"]
        experience = request.form["years_experience"]

        if not first_name or not last_name or not specialization or not phone:
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("doctors"))

        if gender not in ("MALE", "FEMALE", "OTHER"):
            flash("Please select a valid gender.", "danger")
            return redirect(url_for("doctors"))

        fee = float(fee)
        experience = int(experience)
        dept_id = int(dept_id)

        if fee < 0 or experience < 0:
            flash("Fee and experience cannot be negative.", "danger")
            return redirect(url_for("doctors"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO doctors (
                dept_id,
                first_name,
                last_name,
                specialization,
                gender,
                phone,
                email,
                consultation_fee,
                years_experience,
                availability_status,
                hire_date
            )
            VALUES (
                :dept_id,
                :first_name,
                :last_name,
                :specialization,
                :gender,
                :phone,
                :email,
                :fee,
                :experience,
                'AVAILABLE',
                SYSDATE
            )
        """, {
            "dept_id": dept_id,
            "first_name": first_name,
            "last_name": last_name,
            "specialization": specialization,
            "gender": gender,
            "phone": phone,
            "email": email,
            "fee": fee,
            "experience": experience
        })

        connection.commit()
        flash("Doctor registered successfully!", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Doctor Registration Error:", error)
        flash(f"Doctor registration failed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("doctors"))


# =====================================================
# 10. EDIT DOCTOR - DISPLAY FORM
# =====================================================

@app.route("/doctors/edit/<int:doctor_id>")
def edit_doctor(doctor_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                doctor_id,
                dept_id,
                first_name,
                last_name,
                specialization,
                gender,
                phone,
                email,
                consultation_fee,
                years_experience
            FROM doctors
            WHERE doctor_id = :doctor_id
        """, {"doctor_id": doctor_id})

        doctor = cursor.fetchone()

        if not doctor:
            flash("Doctor not found.", "danger")
            return redirect(url_for("doctors"))

        cursor.execute("""
            SELECT dept_id, dept_name
            FROM departments
            WHERE active_status = 'ACTIVE'
            ORDER BY dept_name
        """)

        departments = cursor.fetchall()

        return render_template(
            "edit_doctor.html",
            doctor=doctor,
            departments=departments
        )

    except Exception as error:
        print("Edit Doctor Error:", error)
        return f"Edit doctor error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 11. UPDATE DOCTOR
# =====================================================

@app.route("/doctors/update/<int:doctor_id>", methods=["POST"])
def update_doctor(doctor_id):

    connection = None
    cursor = None

    try:
        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        dept_id = int(request.form["dept_id"])
        specialization = request.form["specialization"].strip()
        gender = request.form["gender"]
        phone = request.form["phone"].strip()
        email = request.form.get("email") or None
        fee = float(request.form["consultation_fee"])
        experience = int(request.form["years_experience"])

        if not first_name or not last_name or not specialization or not phone:
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("edit_doctor", doctor_id=doctor_id))

        if gender not in ("MALE", "FEMALE", "OTHER"):
            flash("Please select a valid gender.", "danger")
            return redirect(url_for("edit_doctor", doctor_id=doctor_id))

        if fee < 0 or experience < 0:
            flash("Fee and experience cannot be negative.", "danger")
            return redirect(url_for("edit_doctor", doctor_id=doctor_id))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE doctors
            SET
                dept_id = :dept_id,
                first_name = :first_name,
                last_name = :last_name,
                specialization = :specialization,
                gender = :gender,
                phone = :phone,
                email = :email,
                consultation_fee = :fee,
                years_experience = :experience
            WHERE doctor_id = :doctor_id
        """, {
            "dept_id": dept_id,
            "first_name": first_name,
            "last_name": last_name,
            "specialization": specialization,
            "gender": gender,
            "phone": phone,
            "email": email,
            "fee": fee,
            "experience": experience,
            "doctor_id": doctor_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Doctor not found.", "danger")
        else:
            connection.commit()
            flash("Doctor information updated successfully!", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Update Doctor Error:", error)
        flash(f"Doctor update failed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("doctors"))


# =====================================================
# 12. CHANGE DOCTOR AVAILABILITY
# =====================================================

@app.route("/doctors/status/<int:doctor_id>", methods=["POST"])
def change_doctor_status(doctor_id):

    connection = None
    cursor = None

    try:
        new_status = request.form.get("status") or request.form.get("availability_status")

        if new_status not in ("AVAILABLE", "UNAVAILABLE"):
            flash("Invalid doctor availability status.", "danger")
            return redirect(url_for("doctors"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE doctors
            SET availability_status = :new_status
            WHERE doctor_id = :doctor_id
        """, {
            "new_status": new_status,
            "doctor_id": doctor_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Doctor not found.", "danger")
        else:
            connection.commit()
            flash("Doctor availability updated successfully!", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Doctor Status Error:", error)
        flash(f"Unable to update doctor status: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("doctors"))




# =====================================================
# 13. APPOINTMENT MANAGEMENT - VIEW AND SEARCH
# =====================================================

@app.route("/appointments")
def appointments():

    connection = None
    cursor = None
    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                a.appointment_id,
                p.first_name,
                p.last_name,
                d.first_name,
                d.last_name,
                dep.dept_name,
                a.appointment_date,
                a.appointment_time,
                a.token_number,
                a.reason,
                a.appointment_status
            FROM appointments a
            JOIN patients p
                ON a.patient_id = p.patient_id
            JOIN doctors d
                ON a.doctor_id = d.doctor_id
            JOIN departments dep
                ON d.dept_id = dep.dept_id
        """

        if search:
            sql += """
                WHERE TO_CHAR(a.appointment_id) LIKE :search
                OR LOWER(p.first_name) LIKE LOWER(:search)
                OR LOWER(p.last_name) LIKE LOWER(:search)
                OR LOWER(d.first_name) LIKE LOWER(:search)
                OR LOWER(d.last_name) LIKE LOWER(:search)
                OR LOWER(dep.dept_name) LIKE LOWER(:search)
                OR LOWER(a.appointment_status) LIKE LOWER(:search)
            """
            cursor.execute(
                sql + " ORDER BY a.appointment_date DESC, a.token_number",
                {"search": f"%{search}%"}
            )
        else:
            cursor.execute(
                sql + " ORDER BY a.appointment_date DESC, a.token_number"
            )

        appointment_records = cursor.fetchall()

        cursor.execute("""
            SELECT patient_id, first_name, last_name
            FROM patients
            WHERE patient_status = 'ACTIVE'
            ORDER BY first_name, last_name
        """)
        patients_list = cursor.fetchall()

        cursor.execute("""
            SELECT doctor_id, first_name, last_name, specialization
            FROM doctors
            WHERE availability_status = 'AVAILABLE'
            ORDER BY first_name, last_name
        """)
        doctors_list = cursor.fetchall()

        return render_template(
            "appointments.html",
            appointments=appointment_records,
            patients=patients_list,
            doctors=doctors_list,
            search=search
        )

    except Exception as error:
        import traceback
        print("\n========== APPOINTMENT PAGE ERROR ==========")
        traceback.print_exc()
        print("============================================\n")
        return f"Appointment page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 14. BOOK NEW APPOINTMENT
# =====================================================

@app.route("/appointments/add", methods=["POST"])
def add_appointment():

    connection = None
    cursor = None

    try:
        patient_id = int(request.form["patient_id"])
        doctor_id = int(request.form["doctor_id"])
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]
        reason = request.form.get("reason", "").strip() or None

        if not appointment_date or not appointment_time:
            flash("Please select an appointment date and time.", "danger")
            return redirect(url_for("appointments"))

        connection = get_connection()
        cursor = connection.cursor()

        # Generate the next token number for this doctor on this date.
        cursor.execute("""
            SELECT NVL(MAX(token_number), 0) + 1
            FROM appointments
            WHERE doctor_id = :doctor_id
              AND appointment_date = TO_DATE(:appointment_date, 'YYYY-MM-DD')
        """, {
            "doctor_id": doctor_id,
            "appointment_date": appointment_date
        })
        token_number = cursor.fetchone()[0]

        cursor.execute("""
            INSERT INTO appointments (
                patient_id,
                doctor_id,
                appointment_date,
                appointment_time,
                token_number,
                reason,
                appointment_status
            )
            VALUES (
                :patient_id,
                :doctor_id,
                TO_DATE(:appointment_date, 'YYYY-MM-DD'),
                :appointment_time,
                :token_number,
                :reason,
                'BOOKED'
            )
        """, {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_date": appointment_date,
            "appointment_time": appointment_time,
            "token_number": token_number,
            "reason": reason
        })

        connection.commit()
        flash(
            f"Appointment booked successfully! Token number: {token_number}",
            "success"
        )

    except ValueError:
        if connection:
            connection.rollback()
        flash("Please select a valid patient and doctor.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Appointment Booking Error:", error)
        flash(f"Appointment booking failed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("appointments"))


# =====================================================
# 15. UPDATE APPOINTMENT STATUS
# =====================================================

@app.route("/appointments/status/<int:appointment_id>", methods=["POST"])
def update_appointment_status(appointment_id):

    connection = None
    cursor = None

    try:
        new_status = request.form.get("status", "").upper()

        allowed_statuses = (
            "BOOKED",
            "CONFIRMED",
            "COMPLETED",
            "CANCELLED",
            "NO_SHOW"
        )

        if new_status not in allowed_statuses:
            flash("Invalid appointment status.", "danger")
            return redirect(url_for("appointments"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE appointments
            SET appointment_status = :new_status
            WHERE appointment_id = :appointment_id
        """, {
            "new_status": new_status,
            "appointment_id": appointment_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Appointment not found.", "danger")
        else:
            connection.commit()
            flash("Appointment status updated successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Appointment Status Error:", error)
        flash(f"Unable to update appointment status: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("appointments"))



# =====================================================
# 16. RUN FLASK APPLICATION
# =====================================================



# =====================================================
# 16. PATIENT VISIT AND MEDICAL RECORD MANAGEMENT
# =====================================================

@app.route("/visits")
def visits():

    connection = None
    cursor = None
    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                v.visit_id,
                v.appointment_id,
                p.patient_id,
                p.first_name || ' ' || p.last_name AS patient_name,
                d.first_name || ' ' || d.last_name AS doctor_name,
                TO_CHAR(v.visit_date, 'YYYY-MM-DD') AS visit_date,
                v.symptoms,
                v.diagnosis,
                v.treatment_notes,
                TO_CHAR(v.follow_up_date, 'YYYY-MM-DD') AS follow_up_date
            FROM visits v
            JOIN patients p ON v.patient_id = p.patient_id
            JOIN doctors d ON v.doctor_id = d.doctor_id
        """

        if search:
            sql += """
                WHERE TO_CHAR(v.visit_id) LIKE :search
                   OR TO_CHAR(v.appointment_id) LIKE :search
                   OR LOWER(p.first_name) LIKE LOWER(:search)
                   OR LOWER(p.last_name) LIKE LOWER(:search)
                   OR LOWER(d.first_name) LIKE LOWER(:search)
                   OR LOWER(d.last_name) LIKE LOWER(:search)
                   OR LOWER(v.diagnosis) LIKE LOWER(:search)
            """
            cursor.execute(
                sql + " ORDER BY v.visit_date DESC, v.visit_id DESC",
                {"search": f"%{search}%"}
            )
        else:
            cursor.execute(
                sql + " ORDER BY v.visit_date DESC, v.visit_id DESC"
            )

        visit_records = cursor.fetchall()

        # Only completed appointments without an existing visit can be selected.
        cursor.execute("""
            SELECT
                a.appointment_id,
                p.first_name || ' ' || p.last_name AS patient_name,
                d.first_name || ' ' || d.last_name AS doctor_name,
                TO_CHAR(a.appointment_date, 'YYYY-MM-DD') AS appointment_date
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN doctors d ON a.doctor_id = d.doctor_id
            WHERE a.appointment_status = 'COMPLETED'
              AND NOT EXISTS (
                  SELECT 1
                  FROM visits v
                  WHERE v.appointment_id = a.appointment_id
              )
            ORDER BY a.appointment_date DESC, a.appointment_id DESC
        """)

        completed_appointments = cursor.fetchall()

        return render_template(
            "visits.html",
            visits=visit_records,
            completed_appointments=completed_appointments,
            search=search
        )

    except Exception as error:
        import traceback
        print("\n========== VISIT PAGE ERROR ==========")
        traceback.print_exc()
        print("======================================\n")
        return f"Visit page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 17. RECORD A PATIENT VISIT
# =====================================================

@app.route("/visits/add", methods=["POST"])
def add_visit():

    connection = None
    cursor = None

    try:
        appointment_id = int(request.form["appointment_id"])
        symptoms = request.form.get("symptoms", "").strip()
        diagnosis = request.form.get("diagnosis", "").strip()
        treatment_notes = request.form.get("treatment_notes", "").strip()
        follow_up_date = request.form.get("follow_up_date") or None

        if not symptoms or not diagnosis:
            flash("Symptoms and diagnosis are required.", "danger")
            return redirect(url_for("visits"))

        connection = get_connection()
        cursor = connection.cursor()

        # Get patient and doctor from the selected completed appointment.
        cursor.execute("""
            SELECT patient_id, doctor_id
            FROM appointments
            WHERE appointment_id = :appointment_id
              AND appointment_status = 'COMPLETED'
        """, {"appointment_id": appointment_id})

        appointment = cursor.fetchone()

        if not appointment:
            connection.rollback()
            flash(
                "A visit can only be recorded for a completed appointment.",
                "danger"
            )
            return redirect(url_for("visits"))

        patient_id, doctor_id = appointment

        # Prevent creating a second visit for the same appointment.
        cursor.execute("""
            SELECT COUNT(*)
            FROM visits
            WHERE appointment_id = :appointment_id
        """, {"appointment_id": appointment_id})

        if cursor.fetchone()[0] > 0:
            connection.rollback()
            flash("A visit record already exists for this appointment.", "warning")
            return redirect(url_for("visits"))

        cursor.execute("""
            INSERT INTO visits (
                appointment_id,
                patient_id,
                doctor_id,
                visit_date,
                symptoms,
                diagnosis,
                treatment_notes,
                follow_up_date
            )
            VALUES (
                :appointment_id,
                :patient_id,
                :doctor_id,
                SYSDATE,
                :symptoms,
                :diagnosis,
                :treatment_notes,
                TO_DATE(:follow_up_date, 'YYYY-MM-DD')
            )
        """, {
            "appointment_id": appointment_id,
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "symptoms": symptoms,
            "diagnosis": diagnosis,
            "treatment_notes": treatment_notes or None,
            "follow_up_date": follow_up_date
        })

        connection.commit()
        flash("Patient visit and medical record saved successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()
        flash("Please select a valid appointment.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()
        print("Add Visit Error:", error)
        flash(f"Unable to save patient visit: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("visits"))


# =====================================================
# 18. VIEW PATIENT MEDICAL HISTORY
# =====================================================

@app.route("/patients/<int:patient_id>/history")
def patient_history(patient_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                patient_id,
                first_name,
                last_name,
                TO_CHAR(date_of_birth, 'YYYY-MM-DD'),
                gender,
                blood_group,
                phone
            FROM patients
            WHERE patient_id = :patient_id
        """, {"patient_id": patient_id})

        patient = cursor.fetchone()

        if not patient:
            flash("Patient not found.", "danger")
            return redirect(url_for("patients"))

        cursor.execute("""
            SELECT
                v.visit_id,
                v.appointment_id,
                TO_CHAR(v.visit_date, 'YYYY-MM-DD') AS visit_date,
                d.first_name || ' ' || d.last_name AS doctor_name,
                d.specialization,
                v.symptoms,
                v.diagnosis,
                v.treatment_notes,
                TO_CHAR(v.follow_up_date, 'YYYY-MM-DD') AS follow_up_date
            FROM visits v
            JOIN doctors d ON v.doctor_id = d.doctor_id
            WHERE v.patient_id = :patient_id
            ORDER BY v.visit_date DESC, v.visit_id DESC
        """, {"patient_id": patient_id})

        medical_records = cursor.fetchall()

        return render_template(
            "patient_history.html",
            patient=patient,
            medical_records=medical_records
        )

    except Exception as error:
        import traceback
        print("\n========== PATIENT HISTORY ERROR ==========")
        traceback.print_exc()
        print("===========================================\n")
        return f"Patient history error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# =====================================================
# 19. PRESCRIPTION MANAGEMENT - VIEW AND SEARCH
# =====================================================

@app.route("/prescriptions")
def prescriptions():

    connection = None
    cursor = None
    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                pr.prescription_id,
                pr.visit_id,
                p.patient_id,
                p.first_name || ' ' || p.last_name AS patient_name,
                d.first_name || ' ' || d.last_name AS doctor_name,
                TO_CHAR(pr.prescription_date, 'YYYY-MM-DD') AS prescription_date,
                pr.instructions,
                COUNT(pi.item_id) AS medicine_count
            FROM prescriptions pr
            JOIN patients p ON pr.patient_id = p.patient_id
            JOIN doctors d ON pr.doctor_id = d.doctor_id
            LEFT JOIN prescription_items pi
                ON pr.prescription_id = pi.prescription_id
        """

        if search:
            sql += """
                WHERE TO_CHAR(pr.prescription_id) LIKE :search
                   OR TO_CHAR(pr.visit_id) LIKE :search
                   OR LOWER(p.first_name) LIKE LOWER(:search)
                   OR LOWER(p.last_name) LIKE LOWER(:search)
                   OR LOWER(d.first_name) LIKE LOWER(:search)
                   OR LOWER(d.last_name) LIKE LOWER(:search)
            """

        sql += """
            GROUP BY
                pr.prescription_id,
                pr.visit_id,
                p.patient_id,
                p.first_name,
                p.last_name,
                d.first_name,
                d.last_name,
                pr.prescription_date,
                pr.instructions
            ORDER BY pr.prescription_date DESC,
                     pr.prescription_id DESC
        """

        if search:
            cursor.execute(sql, {"search": f"%{search}%"})
        else:
            cursor.execute(sql)

        prescription_records = cursor.fetchall()

        # Visits without an existing prescription
        cursor.execute("""
            SELECT
                v.visit_id,
                p.first_name || ' ' || p.last_name,
                d.first_name || ' ' || d.last_name,
                TO_CHAR(v.visit_date, 'YYYY-MM-DD'),
                v.diagnosis
            FROM visits v
            JOIN patients p ON v.patient_id = p.patient_id
            JOIN doctors d ON v.doctor_id = d.doctor_id
            WHERE NOT EXISTS (
                SELECT 1
                FROM prescriptions pr
                WHERE pr.visit_id = v.visit_id
            )
            ORDER BY v.visit_date DESC, v.visit_id DESC
        """)

        available_visits = cursor.fetchall()

        # Active medicines with available stock
        cursor.execute("""
            SELECT
                medicine_id,
                medicine_name,
                category,
                stock_quantity,
                unit_price
            FROM medicines
            WHERE medicine_status = 'ACTIVE'
              AND stock_quantity > 0
            ORDER BY medicine_name
        """)

        medicines_list = cursor.fetchall()

        return render_template(
            "prescriptions.html",
            prescriptions=prescription_records,
            available_visits=available_visits,
            medicines=medicines_list,
            search=search
        )

    except Exception as error:
        import traceback
        print("PRESCRIPTION PAGE ERROR:")
        traceback.print_exc()
        return f"Prescription page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 20. CREATE PRESCRIPTION WITH MEDICINE ITEMS
# =====================================================

@app.route("/prescriptions/add", methods=["POST"])
def add_prescription():

    connection = None
    cursor = None

    try:
        visit_id = int(request.form["visit_id"])

        prescription_instructions = (
            request.form.get("instructions", "").strip() or None
        )

        medicine_ids = request.form.getlist("medicine_id[]")
        dosages = request.form.getlist("dosage[]")
        frequencies = request.form.getlist("frequency[]")
        durations = request.form.getlist("duration_days[]")
        quantities = request.form.getlist("quantity[]")
        item_instructions = request.form.getlist("item_instructions[]")

        items = []

        for index, medicine_id in enumerate(medicine_ids):

            if not medicine_id:
                continue

            dosage = dosages[index].strip() if index < len(dosages) else ""
            frequency = frequencies[index].strip() if index < len(frequencies) else ""
            duration = durations[index].strip() if index < len(durations) else ""
            quantity = quantities[index].strip() if index < len(quantities) else ""
            item_note = (
                item_instructions[index].strip()
                if index < len(item_instructions) else ""
            )

            if not dosage or not frequency or not duration or not quantity:
                flash(
                    "Complete dosage, frequency, duration and quantity for every selected medicine.",
                    "danger"
                )
                return redirect(url_for("prescriptions"))

            duration_value = int(duration)
            quantity_value = int(quantity)
            medicine_id_value = int(medicine_id)

            if duration_value <= 0 or quantity_value <= 0:
                flash(
                    "Duration and quantity must be greater than zero.",
                    "danger"
                )
                return redirect(url_for("prescriptions"))

            items.append((
                medicine_id_value,
                dosage,
                frequency,
                duration_value,
                quantity_value,
                item_note or None
            ))

        if not items:
            flash("Select at least one medicine.", "danger")
            return redirect(url_for("prescriptions"))

        connection = get_connection()
        cursor = connection.cursor()

        # Get patient and doctor from the visit
        cursor.execute("""
            SELECT patient_id, doctor_id
            FROM visits
            WHERE visit_id = :visit_id
        """, {"visit_id": visit_id})

        visit = cursor.fetchone()

        if not visit:
            connection.rollback()
            flash("Selected patient visit was not found.", "danger")
            return redirect(url_for("prescriptions"))

        patient_id, doctor_id = visit

        # Prevent duplicate prescriptions for the same visit
        cursor.execute("""
            SELECT COUNT(*)
            FROM prescriptions
            WHERE visit_id = :visit_id
        """, {"visit_id": visit_id})

        if cursor.fetchone()[0] > 0:
            connection.rollback()
            flash(
                "A prescription already exists for this visit.",
                "warning"
            )
            return redirect(url_for("prescriptions"))

        # Insert prescription header
        prescription_id_var = cursor.var(oracledb.NUMBER)

        cursor.execute("""
            INSERT INTO prescriptions (
                visit_id,
                patient_id,
                doctor_id,
                prescription_date,
                instructions
            )
            VALUES (
                :visit_id,
                :patient_id,
                :doctor_id,
                SYSDATE,
                :instructions
            )
            RETURNING prescription_id INTO :new_id
        """, {
            "visit_id": visit_id,
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "instructions": prescription_instructions,
            "new_id": prescription_id_var
        })

        prescription_id = int(prescription_id_var.getvalue()[0])

        # Insert medicine items
        for item in items:

            medicine_id, dosage, frequency, duration, quantity, item_note = item

            cursor.execute("""
                SELECT COUNT(*)
                FROM medicines
                WHERE medicine_id = :medicine_id
                  AND medicine_status = 'ACTIVE'
                  AND stock_quantity > 0
            """, {"medicine_id": medicine_id})

            if cursor.fetchone()[0] == 0:
                raise ValueError(
                    f"Medicine ID {medicine_id} is unavailable or out of stock."
                )

            cursor.execute("""
                INSERT INTO prescription_items (
                    prescription_id,
                    medicine_id,
                    dosage,
                    frequency,
                    duration_days,
                    quantity,
                    instructions
                )
                VALUES (
                    :prescription_id,
                    :medicine_id,
                    :dosage,
                    :frequency,
                    :duration_days,
                    :quantity,
                    :instructions
                )
            """, {
                "prescription_id": prescription_id,
                "medicine_id": medicine_id,
                "dosage": dosage,
                "frequency": frequency,
                "duration_days": duration,
                "quantity": quantity,
                "instructions": item_note
            })

        connection.commit()

        flash(
            f"Prescription #{prescription_id} created successfully.",
            "success"
        )

    except ValueError as error:
        if connection:
            connection.rollback()

        flash(f"Prescription was not saved: {error}", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("ADD PRESCRIPTION ERROR:")
        traceback.print_exc()

        flash(f"Unable to create prescription: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("prescriptions"))


# =====================================================
# 21. VIEW PRESCRIPTION DETAILS
# =====================================================

@app.route("/prescriptions/<int:prescription_id>")
def prescription_details(prescription_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                pr.prescription_id,
                pr.visit_id,
                p.patient_id,
                p.first_name || ' ' || p.last_name,
                d.first_name || ' ' || d.last_name,
                TO_CHAR(pr.prescription_date, 'YYYY-MM-DD'),
                pr.instructions
            FROM prescriptions pr
            JOIN patients p ON pr.patient_id = p.patient_id
            JOIN doctors d ON pr.doctor_id = d.doctor_id
            WHERE pr.prescription_id = :prescription_id
        """, {"prescription_id": prescription_id})

        prescription = cursor.fetchone()

        if not prescription:
            flash("Prescription not found.", "danger")
            return redirect(url_for("prescriptions"))

        cursor.execute("""
            SELECT
                m.medicine_name,
                m.category,
                pi.dosage,
                pi.frequency,
                pi.duration_days,
                pi.quantity,
                pi.instructions
            FROM prescription_items pi
            JOIN medicines m ON pi.medicine_id = m.medicine_id
            WHERE pi.prescription_id = :prescription_id
            ORDER BY pi.item_id
        """, {"prescription_id": prescription_id})

        prescription_items = cursor.fetchall()

        return render_template(
            "prescription_details.html",
            prescription=prescription,
            prescription_items=prescription_items
        )

    except Exception as error:
        import traceback
        print("PRESCRIPTION DETAILS ERROR:")
        traceback.print_exc()
        return f"Prescription details error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 22. MEDICINE INVENTORY - VIEW AND SEARCH
# =====================================================

@app.route("/medicines")
def medicines():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()
    stock_filter = request.args.get("stock", "").strip().upper()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                medicine_id,
                medicine_name,
                category,
                manufacturer,
                unit_price,
                stock_quantity,
                reorder_level,
                TO_CHAR(expiry_date, 'YYYY-MM-DD') AS expiry_date,
                medicine_status
            FROM medicines
            WHERE 1 = 1
        """

        params = {}

        if search:
            sql += """
                AND (
                    TO_CHAR(medicine_id) LIKE :search
                    OR LOWER(medicine_name) LIKE LOWER(:search)
                    OR LOWER(category) LIKE LOWER(:search)
                    OR LOWER(manufacturer) LIKE LOWER(:search)
                )
            """
            params["search"] = f"%{search}%"

        if stock_filter == "LOW":
            sql += " AND stock_quantity <= reorder_level"

        elif stock_filter == "AVAILABLE":
            sql += " AND stock_quantity > reorder_level"

        elif stock_filter == "OUT":
            sql += " AND stock_quantity = 0"

        sql += " ORDER BY medicine_name"

        cursor.execute(sql, params)
        medicine_records = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE medicine_status = 'ACTIVE'
        """)
        total_medicines = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE medicine_status = 'ACTIVE'
              AND stock_quantity <= reorder_level
        """)
        low_stock_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE medicine_status = 'ACTIVE'
              AND stock_quantity = 0
        """)
        out_of_stock_count = cursor.fetchone()[0]

        return render_template(
            "medicines.html",
            medicines=medicine_records,
            search=search,
            stock_filter=stock_filter,
            total_medicines=total_medicines,
            low_stock_count=low_stock_count,
            out_of_stock_count=out_of_stock_count
        )

    except Exception as error:
        import traceback
        print("MEDICINE PAGE ERROR:")
        traceback.print_exc()
        return f"Medicine page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 23. ADD NEW MEDICINE
# =====================================================

@app.route("/medicines/add", methods=["POST"])
def add_medicine():

    connection = None
    cursor = None

    try:
        medicine_name = request.form.get("medicine_name", "").strip()
        category = request.form.get("category", "").strip() or None
        manufacturer = request.form.get("manufacturer", "").strip() or None

        unit_price = float(request.form.get("unit_price", "0"))
        stock_quantity = int(request.form.get("stock_quantity", "0"))
        reorder_level = int(request.form.get("reorder_level", "0"))

        expiry_date = request.form.get("expiry_date", "").strip() or None

        if not medicine_name:
            flash("Medicine name is required.", "danger")
            return redirect(url_for("medicines"))

        if unit_price < 0 or stock_quantity < 0 or reorder_level < 0:
            flash("Price, stock and reorder level cannot be negative.", "danger")
            return redirect(url_for("medicines"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO medicines (
                medicine_name,
                category,
                manufacturer,
                unit_price,
                stock_quantity,
                reorder_level,
                expiry_date,
                medicine_status,
                created_at
            )
            VALUES (
                :medicine_name,
                :category,
                :manufacturer,
                :unit_price,
                :stock_quantity,
                :reorder_level,
                TO_DATE(:expiry_date, 'YYYY-MM-DD'),
                'ACTIVE',
                SYSDATE
            )
        """, {
            "medicine_name": medicine_name,
            "category": category,
            "manufacturer": manufacturer,
            "unit_price": unit_price,
            "stock_quantity": stock_quantity,
            "reorder_level": reorder_level,
            "expiry_date": expiry_date
        })

        connection.commit()
        flash("Medicine added to inventory successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()

        flash("Enter valid numeric values for price, stock and reorder level.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("ADD MEDICINE ERROR:")
        traceback.print_exc()

        flash(f"Unable to add medicine: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("medicines"))


# =====================================================
# 24. UPDATE MEDICINE STOCK AND REORDER LEVEL
# =====================================================

@app.route("/medicines/stock/<int:medicine_id>", methods=["POST"])
def update_medicine_stock(medicine_id):

    connection = None
    cursor = None

    try:
        new_stock = int(request.form.get("stock_quantity", "0"))
        new_reorder_level = int(request.form.get("reorder_level", "0"))

        if new_stock < 0 or new_reorder_level < 0:
            flash("Stock and reorder level cannot be negative.", "danger")
            return redirect(url_for("medicines"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE medicines
            SET
                stock_quantity = :stock_quantity,
                reorder_level = :reorder_level
            WHERE medicine_id = :medicine_id
        """, {
            "stock_quantity": new_stock,
            "reorder_level": new_reorder_level,
            "medicine_id": medicine_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Medicine not found.", "danger")
        else:
            connection.commit()
            flash("Medicine stock updated successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()

        flash("Enter valid whole numbers for stock and reorder level.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        print("UPDATE MEDICINE STOCK ERROR:", error)
        flash(f"Unable to update medicine stock: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("medicines"))


# =====================================================
# 25. CHANGE MEDICINE STATUS
# =====================================================

@app.route("/medicines/status/<int:medicine_id>", methods=["POST"])
def change_medicine_status(medicine_id):

    connection = None
    cursor = None

    try:
        new_status = request.form.get("status", "").upper()

        if new_status not in ("ACTIVE", "INACTIVE"):
            flash("Invalid medicine status.", "danger")
            return redirect(url_for("medicines"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE medicines
            SET medicine_status = :new_status
            WHERE medicine_id = :medicine_id
        """, {
            "new_status": new_status,
            "medicine_id": medicine_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Medicine not found.", "danger")
        else:
            connection.commit()
            flash("Medicine status updated successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        print("MEDICINE STATUS ERROR:", error)
        flash(f"Unable to update medicine status: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("medicines"))


# =====================================================
# 26. WARD AND BED MANAGEMENT
# =====================================================

@app.route("/wards")
def wards():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Get ward details and bed statistics
        sql = """
            SELECT
                w.ward_id,
                w.ward_name,
                w.ward_type,
                w.floor_no,
                w.total_beds,
                w.ward_status,
                COUNT(b.bed_id) AS actual_beds,
                NVL(SUM(CASE WHEN b.bed_status = 'AVAILABLE'
                             THEN 1 ELSE 0 END), 0) AS available_beds,
                NVL(SUM(CASE WHEN b.bed_status = 'OCCUPIED'
                             THEN 1 ELSE 0 END), 0) AS occupied_beds,
                NVL(SUM(CASE WHEN b.bed_status = 'MAINTENANCE'
                             THEN 1 ELSE 0 END), 0) AS maintenance_beds
            FROM wards w
            LEFT JOIN beds b ON w.ward_id = b.ward_id
            WHERE 1 = 1
        """

        params = {}

        if search:
            sql += """
                AND (
                    TO_CHAR(w.ward_id) LIKE :search
                    OR LOWER(w.ward_name) LIKE LOWER(:search)
                    OR LOWER(w.ward_type) LIKE LOWER(:search)
                )
            """
            params["search"] = f"%{search}%"

        sql += """
            GROUP BY
                w.ward_id,
                w.ward_name,
                w.ward_type,
                w.floor_no,
                w.total_beds,
                w.ward_status
            ORDER BY w.ward_name
        """

        cursor.execute(sql, params)
        ward_records = cursor.fetchall()

        # Get all beds with their ward names
        cursor.execute("""
            SELECT
                b.bed_id,
                b.ward_id,
                w.ward_name,
                b.bed_number,
                b.bed_type,
                b.bed_status
            FROM beds b
            JOIN wards w ON b.ward_id = w.ward_id
            ORDER BY w.ward_name, b.bed_number
        """)

        bed_records = cursor.fetchall()

        # Overall bed statistics
        cursor.execute("""
            SELECT
                COUNT(*),
                NVL(SUM(CASE WHEN bed_status = 'AVAILABLE'
                             THEN 1 ELSE 0 END), 0),
                NVL(SUM(CASE WHEN bed_status = 'OCCUPIED'
                             THEN 1 ELSE 0 END), 0),
                NVL(SUM(CASE WHEN bed_status = 'MAINTENANCE'
                             THEN 1 ELSE 0 END), 0)
            FROM beds
        """)

        bed_statistics = cursor.fetchone()

        # Active wards for the Add Bed form
        cursor.execute("""
            SELECT ward_id, ward_name
            FROM wards
            WHERE ward_status = 'ACTIVE'
            ORDER BY ward_name
        """)

        active_wards = cursor.fetchall()

        return render_template(
            "wards.html",
            wards=ward_records,
            beds=bed_records,
            bed_statistics=bed_statistics,
            active_wards=active_wards,
            search=search
        )

    except Exception as error:
        import traceback
        print("WARD PAGE ERROR:")
        traceback.print_exc()
        return f"Ward page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 27. ADD NEW WARD
# =====================================================

@app.route("/wards/add", methods=["POST"])
def add_ward():

    connection = None
    cursor = None

    try:
        ward_name = request.form.get("ward_name", "").strip()
        ward_type = request.form.get("ward_type", "").strip()
        floor_no = int(request.form.get("floor_no", "0"))

        if not ward_name or not ward_type:
            flash("Ward name and ward type are required.", "danger")
            return redirect(url_for("wards"))

        if floor_no < 0:
            flash("Floor number cannot be negative.", "danger")
            return redirect(url_for("wards"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO wards (
                ward_name,
                ward_type,
                floor_no,
                total_beds,
                ward_status
            )
            VALUES (
                :ward_name,
                :ward_type,
                :floor_no,
                0,
                'ACTIVE'
            )
        """, {
            "ward_name": ward_name,
            "ward_type": ward_type,
            "floor_no": floor_no
        })

        connection.commit()
        flash("New ward created successfully. You can now add beds.", "success")

    except ValueError:
        if connection:
            connection.rollback()
        flash("Enter a valid floor number.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("ADD WARD ERROR:")
        traceback.print_exc()
        flash(f"Unable to add ward: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("wards"))


# =====================================================
# 28. ADD BED TO A WARD
# =====================================================

@app.route("/beds/add", methods=["POST"])
def add_bed():

    connection = None
    cursor = None

    try:
        ward_id = int(request.form.get("ward_id", "0"))
        bed_number = request.form.get("bed_number", "").strip()
        bed_type = request.form.get("bed_type", "").strip()

        if not bed_number or not bed_type:
            flash("Bed number and bed type are required.", "danger")
            return redirect(url_for("wards"))

        connection = get_connection()
        cursor = connection.cursor()

        # Confirm that the selected ward is active
        cursor.execute("""
            SELECT COUNT(*)
            FROM wards
            WHERE ward_id = :ward_id
              AND ward_status = 'ACTIVE'
        """, {"ward_id": ward_id})

        if cursor.fetchone()[0] == 0:
            connection.rollback()
            flash("Selected ward does not exist or is inactive.", "danger")
            return redirect(url_for("wards"))

        # Add the bed
        cursor.execute("""
            INSERT INTO beds (
                ward_id,
                bed_number,
                bed_type,
                bed_status
            )
            VALUES (
                :ward_id,
                :bed_number,
                :bed_type,
                'AVAILABLE'
            )
        """, {
            "ward_id": ward_id,
            "bed_number": bed_number,
            "bed_type": bed_type
        })

        # Keep the ward capacity synchronized with its bed records
        cursor.execute("""
            UPDATE wards
            SET total_beds = (
                SELECT COUNT(*)
                FROM beds
                WHERE beds.ward_id = wards.ward_id
            )
            WHERE ward_id = :ward_id
        """, {"ward_id": ward_id})

        connection.commit()
        flash("New bed added successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()
        flash("Select a valid ward.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("ADD BED ERROR:")
        traceback.print_exc()
        flash(f"Unable to add bed: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("wards"))


# =====================================================
# 29. UPDATE BED STATUS
# =====================================================

@app.route("/beds/status/<int:bed_id>", methods=["POST"])
def update_bed_status(bed_id):

    connection = None
    cursor = None

    try:
        new_status = request.form.get("bed_status", "").upper()

        # Occupancy must be controlled by admission/discharge operations
        if new_status not in ("AVAILABLE", "MAINTENANCE"):
            flash("Invalid bed status selection.", "danger")
            return redirect(url_for("wards"))

        connection = get_connection()
        cursor = connection.cursor()

        # Do not change an occupied bed manually
        cursor.execute("""
            SELECT bed_status
            FROM beds
            WHERE bed_id = :bed_id
            FOR UPDATE
        """, {"bed_id": bed_id})

        bed = cursor.fetchone()

        if not bed:
            connection.rollback()
            flash("Bed not found.", "danger")
            return redirect(url_for("wards"))

        if bed[0] == "OCCUPIED":
            connection.rollback()
            flash(
                "This bed is occupied. Discharge the patient before changing its status.",
                "warning"
            )
            return redirect(url_for("wards"))

        cursor.execute("""
            UPDATE beds
            SET bed_status = :new_status
            WHERE bed_id = :bed_id
        """, {
            "new_status": new_status,
            "bed_id": bed_id
        })

        connection.commit()
        flash("Bed status updated successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("UPDATE BED STATUS ERROR:")
        traceback.print_exc()
        flash(f"Unable to update bed status: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("wards"))


# =====================================================
# 30. PATIENT ADMISSION AND DISCHARGE MANAGEMENT
# =====================================================

@app.route("/admissions")
def admissions():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip().upper()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Display admission records
        sql = """
            SELECT
                a.admission_id,
                a.patient_id,
                p.first_name,
                p.last_name,
                a.bed_id,
                b.bed_number,
                w.ward_name,
                TO_CHAR(a.admission_date, 'DD-MON-YYYY HH:MI AM'),
                TO_CHAR(a.discharge_date, 'DD-MON-YYYY HH:MI AM'),
                a.admission_reason,
                a.admission_status,
                a.discharge_notes
            FROM admissions a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN beds b ON a.bed_id = b.bed_id
            JOIN wards w ON b.ward_id = w.ward_id
            WHERE 1 = 1
        """

        params = {}

        if search:
            sql += """
                AND (
                    TO_CHAR(a.admission_id) LIKE :search
                    OR TO_CHAR(a.patient_id) LIKE :search
                    OR LOWER(p.first_name) LIKE LOWER(:search)
                    OR LOWER(p.last_name) LIKE LOWER(:search)
                    OR LOWER(w.ward_name) LIKE LOWER(:search)
                    OR LOWER(b.bed_number) LIKE LOWER(:search)
                )
            """
            params["search"] = f"%{search}%"

        if status_filter in ("ADMITTED", "DISCHARGED", "CANCELLED"):
            sql += " AND a.admission_status = :status_filter"
            params["status_filter"] = status_filter

        sql += " ORDER BY a.admission_date DESC"

        cursor.execute(sql, params)
        admission_records = cursor.fetchall()

        # Active patients available for admission
        cursor.execute("""
            SELECT patient_id, first_name, last_name
            FROM patients
            WHERE patient_status = 'ACTIVE'
            ORDER BY first_name, last_name
        """)

        active_patients = cursor.fetchall()

        # Beds currently available in active wards
        cursor.execute("""
            SELECT
                b.bed_id,
                b.bed_number,
                w.ward_name,
                b.bed_type
            FROM beds b
            JOIN wards w ON b.ward_id = w.ward_id
            WHERE b.bed_status = 'AVAILABLE'
              AND w.ward_status = 'ACTIVE'
            ORDER BY w.ward_name, b.bed_number
        """)

        available_beds = cursor.fetchall()

        # Admission statistics
        cursor.execute("""
            SELECT
                COUNT(*),
                NVL(SUM(CASE WHEN admission_status = 'ADMITTED'
                             THEN 1 ELSE 0 END), 0),
                NVL(SUM(CASE WHEN admission_status = 'DISCHARGED'
                             THEN 1 ELSE 0 END), 0),
                NVL(SUM(CASE WHEN admission_status = 'CANCELLED'
                             THEN 1 ELSE 0 END), 0)
            FROM admissions
        """)

        admission_statistics = cursor.fetchone()

        return render_template(
            "admissions.html",
            admissions=admission_records,
            active_patients=active_patients,
            available_beds=available_beds,
            admission_statistics=admission_statistics,
            search=search,
            status_filter=status_filter
        )

    except Exception as error:
        import traceback
        print("ADMISSIONS PAGE ERROR:")
        traceback.print_exc()
        return f"Admissions page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 31. ADMIT A PATIENT
# =====================================================

@app.route("/admissions/add", methods=["POST"])
def add_admission():

    connection = None
    cursor = None

    try:
        patient_id = int(request.form.get("patient_id", "0"))
        bed_id = int(request.form.get("bed_id", "0"))
        admission_reason = request.form.get(
            "admission_reason", ""
        ).strip()

        if patient_id <= 0 or bed_id <= 0:
            flash("Please select a valid patient and bed.", "danger")
            return redirect(url_for("admissions"))

        if not admission_reason:
            flash("Admission reason is required.", "danger")
            return redirect(url_for("admissions"))

        connection = get_connection()
        cursor = connection.cursor()

        # Lock the selected bed to prevent simultaneous admissions
        cursor.execute("""
            SELECT b.bed_status, w.ward_status
            FROM beds b
            JOIN wards w ON b.ward_id = w.ward_id
            WHERE b.bed_id = :bed_id
            FOR UPDATE OF b.bed_status
        """, {"bed_id": bed_id})

        bed = cursor.fetchone()

        if not bed:
            connection.rollback()
            flash("Selected bed does not exist.", "danger")
            return redirect(url_for("admissions"))

        if bed[0] != "AVAILABLE" or bed[1] != "ACTIVE":
            connection.rollback()
            flash("Selected bed is no longer available.", "warning")
            return redirect(url_for("admissions"))

        # Confirm that the patient exists and is active
        cursor.execute("""
            SELECT patient_status
            FROM patients
            WHERE patient_id = :patient_id
        """, {"patient_id": patient_id})

        patient = cursor.fetchone()

        if not patient or patient[0] != "ACTIVE":
            connection.rollback()
            flash("Selected patient does not exist or is inactive.", "danger")
            return redirect(url_for("admissions"))

        # Prevent multiple active admissions for the same patient
        cursor.execute("""
            SELECT COUNT(*)
            FROM admissions
            WHERE patient_id = :patient_id
              AND admission_status = 'ADMITTED'
        """, {"patient_id": patient_id})

        if cursor.fetchone()[0] > 0:
            connection.rollback()
            flash("This patient already has an active admission.", "warning")
            return redirect(url_for("admissions"))

        # Insert admission; existing Oracle triggers manage bed occupancy
        cursor.execute("""
            INSERT INTO admissions (
                patient_id,
                bed_id,
                admission_date,
                admission_reason,
                admission_status
            )
            VALUES (
                :patient_id,
                :bed_id,
                SYSDATE,
                :admission_reason,
                'ADMITTED'
            )
        """, {
            "patient_id": patient_id,
            "bed_id": bed_id,
            "admission_reason": admission_reason
        })

        connection.commit()
        flash("Patient admitted successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()
        flash("Please select valid patient and bed IDs.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("ADD ADMISSION ERROR:")
        traceback.print_exc()
        flash(f"Unable to admit patient: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("admissions"))


# =====================================================
# 32. DISCHARGE A PATIENT
# =====================================================

@app.route("/admissions/discharge/<int:admission_id>", methods=["POST"])
def discharge_patient(admission_id):

    connection = None
    cursor = None

    try:
        discharge_notes = request.form.get(
            "discharge_notes", ""
        ).strip()

        connection = get_connection()
        cursor = connection.cursor()

        # Only an admitted patient can be discharged
        cursor.execute("""
            SELECT admission_status
            FROM admissions
            WHERE admission_id = :admission_id
            FOR UPDATE
        """, {"admission_id": admission_id})

        admission = cursor.fetchone()

        if not admission:
            connection.rollback()
            flash("Admission record not found.", "danger")
            return redirect(url_for("admissions"))

        if admission[0] != "ADMITTED":
            connection.rollback()
            flash("This admission is not currently active.", "warning")
            return redirect(url_for("admissions"))

        # Existing Oracle trigger releases the bed on discharge
        cursor.execute("""
            UPDATE admissions
            SET
                admission_status = 'DISCHARGED',
                discharge_date = SYSDATE,
                discharge_notes = :discharge_notes
            WHERE admission_id = :admission_id
              AND admission_status = 'ADMITTED'
        """, {
            "discharge_notes": discharge_notes,
            "admission_id": admission_id
        })

        if cursor.rowcount == 0:
            connection.rollback()
            flash("Admission could not be discharged.", "warning")
            return redirect(url_for("admissions"))

        connection.commit()
        flash("Patient discharged successfully.", "success")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("DISCHARGE PATIENT ERROR:")
        traceback.print_exc()
        flash(f"Unable to discharge patient: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("admissions"))


# =====================================================
# 33. BILLING AND INVOICE MANAGEMENT
# =====================================================

@app.route("/billing")
def billing():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip().upper()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Invoice list with paid amount and outstanding balance
        sql = """
            SELECT
                i.invoice_id,
                i.patient_id,
                p.first_name,
                p.last_name,
                TO_CHAR(i.invoice_date, 'DD-MON-YYYY'),
                i.total_amount,
                i.discount_amount,
                i.tax_amount,
                i.net_amount,
                NVL((
                    SELECT SUM(py.amount_paid)
                    FROM payments py
                    WHERE py.invoice_id = i.invoice_id
                      AND py.payment_status = 'COMPLETED'
                ), 0) AS paid_amount,
                i.net_amount - NVL((
                    SELECT SUM(py.amount_paid)
                    FROM payments py
                    WHERE py.invoice_id = i.invoice_id
                      AND py.payment_status = 'COMPLETED'
                ), 0) AS balance_amount,
                i.invoice_status
            FROM invoices i
            JOIN patients p ON i.patient_id = p.patient_id
            WHERE 1 = 1
        """

        params = {}

        if search:
            sql += """
                AND (
                    TO_CHAR(i.invoice_id) LIKE :search
                    OR TO_CHAR(i.patient_id) LIKE :search
                    OR LOWER(p.first_name) LIKE LOWER(:search)
                    OR LOWER(p.last_name) LIKE LOWER(:search)
                )
            """
            params["search"] = f"%{search}%"

        if status_filter in ("UNPAID", "PARTIAL", "PAID", "CANCELLED"):
            sql += " AND i.invoice_status = :status_filter"
            params["status_filter"] = status_filter

        sql += " ORDER BY i.invoice_date DESC, i.invoice_id DESC"

        cursor.execute(sql, params)
        invoice_records = cursor.fetchall()

        # Patients for invoice creation
        cursor.execute("""
            SELECT patient_id, first_name, last_name
            FROM patients
            WHERE patient_status = 'ACTIVE'
            ORDER BY first_name, last_name
        """)

        active_patients = cursor.fetchall()

        # Visits that can be linked to invoices
        cursor.execute("""
            SELECT
                v.visit_id,
                v.patient_id,
                p.first_name,
                p.last_name,
                TO_CHAR(v.visit_date, 'DD-MON-YYYY')
            FROM visits v
            JOIN patients p ON v.patient_id = p.patient_id
            ORDER BY v.visit_date DESC
        """)

        visits = cursor.fetchall()

        # Admissions that can be linked to invoices
        cursor.execute("""
            SELECT
                a.admission_id,
                a.patient_id,
                p.first_name,
                p.last_name,
                a.admission_status
            FROM admissions a
            JOIN patients p ON a.patient_id = p.patient_id
            ORDER BY a.admission_date DESC
        """)

        admissions_list = cursor.fetchall()

        # Invoices that still have an outstanding balance
        cursor.execute("""
            SELECT
                i.invoice_id,
                i.patient_id,
                p.first_name,
                p.last_name,
                i.net_amount -
                NVL((
                    SELECT SUM(py.amount_paid)
                    FROM payments py
                    WHERE py.invoice_id = i.invoice_id
                      AND py.payment_status = 'COMPLETED'
                ), 0) AS balance_amount
            FROM invoices i
            JOIN patients p ON i.patient_id = p.patient_id
            WHERE i.invoice_status IN ('UNPAID', 'PARTIAL')
              AND i.net_amount >
                NVL((
                    SELECT SUM(py.amount_paid)
                    FROM payments py
                    WHERE py.invoice_id = i.invoice_id
                      AND py.payment_status = 'COMPLETED'
                ), 0)
            ORDER BY i.invoice_id DESC
        """)

        payable_invoices = cursor.fetchall()

        # Billing statistics
        cursor.execute("""
            SELECT
                COUNT(*),
                NVL(SUM(net_amount), 0),
                NVL(SUM(CASE WHEN invoice_status = 'PAID'
                             THEN 1 ELSE 0 END), 0),
                NVL(SUM(CASE WHEN invoice_status IN ('UNPAID', 'PARTIAL')
                             THEN 1 ELSE 0 END), 0)
            FROM invoices
            WHERE invoice_status <> 'CANCELLED'
        """)

        billing_statistics = cursor.fetchone()

        # Total completed payments
        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE payment_status = 'COMPLETED'
        """)

        total_payments = cursor.fetchone()[0]

        # Total outstanding balance
        cursor.execute("""
            SELECT NVL(SUM(
                i.net_amount -
                NVL((
                    SELECT SUM(py.amount_paid)
                    FROM payments py
                    WHERE py.invoice_id = i.invoice_id
                      AND py.payment_status = 'COMPLETED'
                ), 0)
            ), 0)
            FROM invoices i
            WHERE i.invoice_status IN ('UNPAID', 'PARTIAL')
        """)

        total_outstanding = cursor.fetchone()[0]

        return render_template(
            "billing.html",
            invoices=invoice_records,
            active_patients=active_patients,
            visits=visits,
            admissions=admissions_list,
            payable_invoices=payable_invoices,
            billing_statistics=billing_statistics,
            total_payments=total_payments,
            total_outstanding=total_outstanding,
            search=search,
            status_filter=status_filter
        )

    except Exception as error:
        import traceback
        print("BILLING PAGE ERROR:")
        traceback.print_exc()
        return f"Billing page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 34. CREATE NEW INVOICE
# =====================================================

@app.route("/billing/invoice/add", methods=["POST"])
def add_invoice():

    connection = None
    cursor = None

    try:
        patient_id = int(request.form.get("patient_id", "0"))

        visit_id = int(request.form.get("visit_id") or 0)
        admission_id = int(request.form.get("admission_id") or 0)

        discount_amount = float(
            request.form.get("discount_amount") or 0
        )

        tax_amount = float(
            request.form.get("tax_amount") or 0
        )

        if patient_id <= 0:
            flash("Please select a valid patient.", "danger")
            return redirect(url_for("billing"))

        if discount_amount < 0 or tax_amount < 0:
            flash("Discount and tax cannot be negative.", "danger")
            return redirect(url_for("billing"))

        connection = get_connection()
        cursor = connection.cursor()

        # Confirm that the patient exists
        cursor.execute("""
            SELECT patient_id
            FROM patients
            WHERE patient_id = :patient_id
              AND patient_status = 'ACTIVE'
        """, {"patient_id": patient_id})

        if not cursor.fetchone():
            connection.rollback()
            flash("Selected patient does not exist or is inactive.", "danger")
            return redirect(url_for("billing"))

        # If a visit is selected, confirm it belongs to this patient
        if visit_id > 0:
            cursor.execute("""
                SELECT COUNT(*)
                FROM visits
                WHERE visit_id = :visit_id
                  AND patient_id = :patient_id
            """, {
                "visit_id": visit_id,
                "patient_id": patient_id
            })

            if cursor.fetchone()[0] == 0:
                connection.rollback()
                flash("Selected visit does not belong to this patient.", "danger")
                return redirect(url_for("billing"))

        # If an admission is selected, confirm it belongs to this patient
        if admission_id > 0:
            cursor.execute("""
                SELECT COUNT(*)
                FROM admissions
                WHERE admission_id = :admission_id
                  AND patient_id = :patient_id
            """, {
                "admission_id": admission_id,
                "patient_id": patient_id
            })

            if cursor.fetchone()[0] == 0:
                connection.rollback()
                flash("Selected admission does not belong to this patient.", "danger")
                return redirect(url_for("billing"))

        # Read invoice item rows from the form
        allowed_types = (
            "CONSULTATION",
            "MEDICINE",
            "BED",
            "LAB_TEST",
            "OTHER"
        )

        invoice_items_data = []
        total_amount = 0

        for number in range(1, 4):

            description = request.form.get(
                f"item_description_{number}", ""
            ).strip()

            item_type = request.form.get(
                f"item_type_{number}", ""
            ).strip().upper()

            quantity_text = request.form.get(
                f"quantity_{number}", ""
            ).strip()

            unit_price_text = request.form.get(
                f"unit_price_{number}", ""
            ).strip()

            # Ignore completely empty rows
            if not description and not quantity_text and not unit_price_text:
                continue

            if not description or not quantity_text or not unit_price_text:
                raise ValueError(
                    f"Complete all fields in invoice item row {number}."
                )

            if item_type not in allowed_types:
                raise ValueError(
                    f"Invalid item type in row {number}."
                )

            quantity = int(quantity_text)
            unit_price = float(unit_price_text)

            if quantity <= 0 or unit_price < 0:
                raise ValueError(
                    f"Invalid quantity or price in row {number}."
                )

            subtotal = quantity * unit_price
            total_amount += subtotal

            invoice_items_data.append((
                description,
                item_type,
                quantity,
                unit_price,
                subtotal
            ))

        if not invoice_items_data:
            raise ValueError("Add at least one invoice item.")

        if total_amount <= 0:
            raise ValueError("Invoice total must be greater than zero.")

        if discount_amount > total_amount:
            raise ValueError("Discount cannot exceed the invoice subtotal.")

        net_amount = total_amount - discount_amount + tax_amount

        if net_amount <= 0:
            raise ValueError("Net invoice amount must be greater than zero.")

        # Create invoice and retrieve its generated ID
        invoice_id_var = cursor.var(int)

        cursor.execute("""
            INSERT INTO invoices (
                patient_id,
                visit_id,
                admission_id,
                invoice_date,
                total_amount,
                discount_amount,
                tax_amount,
                net_amount,
                invoice_status
            )
            VALUES (
                :patient_id,
                :visit_id,
                :admission_id,
                SYSDATE,
                :total_amount,
                :discount_amount,
                :tax_amount,
                :net_amount,
                'UNPAID'
            )
            RETURNING invoice_id INTO :invoice_id
        """, {
            "patient_id": patient_id,
            "visit_id": visit_id if visit_id > 0 else None,
            "admission_id": admission_id if admission_id > 0 else None,
            "total_amount": total_amount,
            "discount_amount": discount_amount,
            "tax_amount": tax_amount,
            "net_amount": net_amount,
            "invoice_id": invoice_id_var
        })

        invoice_id = invoice_id_var.getvalue()

        if isinstance(invoice_id, list):
            invoice_id = invoice_id[0]

        # Insert invoice item details
        for item in invoice_items_data:

            cursor.execute("""
                INSERT INTO invoice_items (
                    invoice_id,
                    item_description,
                    item_type,
                    quantity,
                    unit_price,
                    subtotal
                )
                VALUES (
                    :invoice_id,
                    :description,
                    :item_type,
                    :quantity,
                    :unit_price,
                    :subtotal
                )
            """, {
                "invoice_id": invoice_id,
                "description": item[0],
                "item_type": item[1],
                "quantity": item[2],
                "unit_price": item[3],
                "subtotal": item[4]
            })

        connection.commit()

        flash(
            f"Invoice #{invoice_id} created successfully. "
            f"Net amount: {net_amount:.2f}",
            "success"
        )

    except ValueError as error:
        if connection:
            connection.rollback()
        flash(str(error), "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("CREATE INVOICE ERROR:")
        traceback.print_exc()
        flash(f"Unable to create invoice: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("billing"))


# =====================================================
# 35. RECORD PAYMENT
# =====================================================

@app.route("/billing/payment/add", methods=["POST"])
def add_payment():

    connection = None
    cursor = None

    try:
        invoice_id = int(request.form.get("invoice_id", "0"))
        amount_paid = float(request.form.get("amount_paid", "0"))

        payment_method = request.form.get(
            "payment_method", ""
        ).strip().upper()

        transaction_reference = request.form.get(
            "transaction_reference", ""
        ).strip()

        allowed_methods = (
            "CASH",
            "CARD",
            "BANK_TRANSFER",
            "ONLINE"
        )

        if invoice_id <= 0:
            flash("Please select a valid invoice.", "danger")
            return redirect(url_for("billing"))

        if amount_paid <= 0:
            flash("Payment amount must be greater than zero.", "danger")
            return redirect(url_for("billing"))

        if payment_method not in allowed_methods:
            flash("Select a valid payment method.", "danger")
            return redirect(url_for("billing"))

        connection = get_connection()
        cursor = connection.cursor()

        # Lock invoice while checking its outstanding balance
        cursor.execute("""
            SELECT net_amount, invoice_status
            FROM invoices
            WHERE invoice_id = :invoice_id
            FOR UPDATE
        """, {"invoice_id": invoice_id})

        invoice = cursor.fetchone()

        if not invoice:
            connection.rollback()
            flash("Invoice not found.", "danger")
            return redirect(url_for("billing"))

        net_amount = float(invoice[0])
        invoice_status = invoice[1]

        if invoice_status == "CANCELLED":
            connection.rollback()
            flash("Payment cannot be recorded for a cancelled invoice.", "danger")
            return redirect(url_for("billing"))

        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE invoice_id = :invoice_id
              AND payment_status = 'COMPLETED'
        """, {"invoice_id": invoice_id})

        paid_amount = float(cursor.fetchone()[0])
        outstanding = net_amount - paid_amount

        if outstanding <= 0:
            connection.rollback()
            flash("This invoice is already fully paid.", "warning")
            return redirect(url_for("billing"))

        if amount_paid > outstanding:
            connection.rollback()
            flash(
                f"Payment exceeds outstanding balance of {outstanding:.2f}.",
                "danger"
            )
            return redirect(url_for("billing"))

        # Insert payment as completed.
        # Existing Oracle trigger recalculates invoice status.
        cursor.execute("""
            INSERT INTO payments (
                invoice_id,
                payment_date,
                amount_paid,
                payment_method,
                transaction_reference,
                payment_status
            )
            VALUES (
                :invoice_id,
                SYSDATE,
                :amount_paid,
                :payment_method,
                :transaction_reference,
                'COMPLETED'
            )
        """, {
            "invoice_id": invoice_id,
            "amount_paid": amount_paid,
            "payment_method": payment_method,
            "transaction_reference": transaction_reference or None
        })

        connection.commit()

        flash("Payment recorded successfully.", "success")

    except ValueError:
        if connection:
            connection.rollback()
        flash("Enter valid invoice and payment amounts.", "danger")

    except Exception as error:
        if connection:
            connection.rollback()

        import traceback
        print("RECORD PAYMENT ERROR:")
        traceback.print_exc()
        flash(f"Unable to record payment: {error}", "danger")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return redirect(url_for("billing"))

# =====================================================
# 36. INVOICE DETAILS AND PRINTABLE RECEIPT
# =====================================================

@app.route("/billing/invoice/<int:invoice_id>")
def invoice_details(invoice_id):

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Get invoice and patient information
        cursor.execute("""
            SELECT
                i.invoice_id,
                i.patient_id,
                p.first_name,
                p.last_name,
                p.phone,
                p.email,
                p.address,
                TO_CHAR(i.invoice_date, 'DD-MON-YYYY'),
                i.visit_id,
                i.admission_id,
                i.total_amount,
                i.discount_amount,
                i.tax_amount,
                i.net_amount,
                i.invoice_status
            FROM invoices i
            JOIN patients p ON i.patient_id = p.patient_id
            WHERE i.invoice_id = :invoice_id
        """, {"invoice_id": invoice_id})

        invoice = cursor.fetchone()

        if not invoice:
            return "Invoice not found.", 404

        # Get itemized invoice charges
        cursor.execute("""
            SELECT
                invoice_item_id,
                item_description,
                item_type,
                quantity,
                unit_price,
                subtotal
            FROM invoice_items
            WHERE invoice_id = :invoice_id
            ORDER BY invoice_item_id
        """, {"invoice_id": invoice_id})

        invoice_items = cursor.fetchall()

        # Get all payments made against this invoice
        cursor.execute("""
            SELECT
                payment_id,
                TO_CHAR(payment_date, 'DD-MON-YYYY HH:MI AM'),
                amount_paid,
                payment_method,
                transaction_reference,
                payment_status
            FROM payments
            WHERE invoice_id = :invoice_id
            ORDER BY payment_date, payment_id
        """, {"invoice_id": invoice_id})

        payment_records = cursor.fetchall()

        # Calculate completed payments and remaining balance
        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE invoice_id = :invoice_id
              AND payment_status = 'COMPLETED'
        """, {"invoice_id": invoice_id})

        paid_amount = cursor.fetchone()[0] or 0

        net_amount = invoice[13] or 0
        balance_amount = net_amount - paid_amount

        return render_template(
            "invoice_details.html",
            invoice=invoice,
            invoice_items=invoice_items,
            payment_records=payment_records,
            paid_amount=paid_amount,
            balance_amount=balance_amount
        )

    except Exception as error:
        import traceback
        print("INVOICE DETAILS ERROR:")
        traceback.print_exc()
        return f"Invoice details error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ==========================================================
# STEP 45: USER LOGIN AND AUTHENTICATION
# ==========================================================

# ==========================================================
# ROLE-BASED ACCESS CONTROL
# ==========================================================

# ==========================================================
# STEP 46: ROLE-BASED ACCESS CONTROL
# ==========================================================

@app.before_request
def check_user_access():

    # Pages that do not require login
    public_endpoints = [
        "login",
        "logout",
        "static"
    ]

    if request.endpoint in public_endpoints:
        return None

    # Check whether user is logged in
    if not session.get("user_id"):
        return redirect(url_for("login"))

    role = str(session.get("role", "")).upper()
    path = request.path

    # ADMIN can access every page
    if role == "ADMIN":
        return None

    # Permissions for each role
    allowed_paths = {

        "RECEPTIONIST": [
            "/",
            "/patients",
            "/doctors",
            "/appointments",
            "/visits",
            "/admissions",
            "/wards"
        ],

        "DOCTOR": [
            "/",
            "/appointments",
            "/visits",
            "/prescriptions"
        ],

        "PHARMACIST": [
            "/",
            "/prescriptions",
            "/medicines"
        ],

        "ACCOUNTANT": [
            "/",
            "/billing"
        ]
    }

    permitted = allowed_paths.get(role, [])

    # Check permitted paths
    for allowed_path in permitted:

        if allowed_path == "/":

            if path == "/":
                return None

        elif path == allowed_path or path.startswith(
            allowed_path + "/"
        ):
            return None

    # Doctors can view patient history
    if role == "DOCTOR":

        path_parts = path.strip("/").split("/")

        if (
            len(path_parts) == 3
            and path_parts[0] == "patients"
            and path_parts[1].isdigit()
            and path_parts[2] == "history"
        ):
            return None

    # Deny access if permission is not available
    abort(403)


# ==========================================================
# 403 ACCESS DENIED ERROR PAGE
# ==========================================================

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    return render_template("403.html"), 400
def access_denied(error):

    return render_template("403.html"), 403


# ==========================================================
# STEP 47: USER MANAGEMENT
# ==========================================================


def users():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                user_id,
                username,
                full_name,
                email,
                role,
                doctor_id,
                is_active,
                created_at
            FROM users
            ORDER BY user_id
        """)

        user_list = cursor.fetchall()

        return render_template(
            "users.html",
            users=user_list
        )

    except Exception as error:
        print("USER LIST ERROR:", error)
        flash("Unable to load users.", "danger")
        return redirect(url_for("home"))

    finally:
        if cursor:
            cursor.close()

        if connection:
                    connection.close()


# ==========================================================
# ADD NEW USER
# ==========================================================

@app.route("/users")
def users():

    # Only ADMIN can access user management
    if session.get("role", "").upper() != "ADMIN":
        abort(403)

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                user_id,
                username,
                full_name,
                email,
                role,
                doctor_id,
                is_active,
                created_at
            FROM users
            ORDER BY user_id DESC
        """)

        users_list = cursor.fetchall()

        return render_template(
            "users.html",
            users=users_list
        )

    except Exception as error:
        print("USERS PAGE ERROR:", error)
        flash("Unable to load user management page.", "danger")
        return redirect(url_for("home"))

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()




@app.route("/users/add", methods=["GET", "POST"])
def add_user():

    connection = None
    cursor = None

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "").upper()
        doctor_id = request.form.get("doctor_id", "").strip()

        allowed_roles = [
            "ADMIN",
            "RECEPTIONIST",
            "DOCTOR",
            "PHARMACIST",
            "ACCOUNTANT"
        ]

        if not username or not password or not full_name or not role:
            flash("Please complete all required fields.", "warning")
            return redirect(url_for("add_user"))

        if role not in allowed_roles:
            flash("Invalid user role.", "danger")
            return redirect(url_for("add_user"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "warning")
            return redirect(url_for("add_user"))

        if role == "DOCTOR" and not doctor_id:
            flash("Please select a doctor for this account.", "warning")
            return redirect(url_for("add_user"))

        if role != "DOCTOR":
            doctor_id = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            # Check duplicate username
            cursor.execute("""
                SELECT COUNT(*)
                FROM users
                WHERE UPPER(username) = UPPER(:username)
            """, {"username": username})

            if cursor.fetchone()[0] > 0:
                flash("This username already exists.", "danger")
                return redirect(url_for("add_user"))

            # Insert user without USER_ID.
            # Oracle automatically generates USER_ID.
            cursor.execute("""
                INSERT INTO users (
                    username,
                    password_hash,
                    full_name,
                    email,
                    role,
                    doctor_id,
                    is_active,
                    created_at
                )
                VALUES (
                    :username,
                    :password_hash,
                    :full_name,
                    :email,
                    :role,
                    :doctor_id,
                    'Y',
                    SYSTIMESTAMP
                )
            """, {
                "username": username,
                "password_hash": generate_password_hash(password),
                "full_name": full_name,
                "email": email if email else None,
                "role": role,
                "doctor_id": int(doctor_id) if doctor_id else None
            })

            connection.commit()

            flash("New user created successfully.", "success")

            return redirect(url_for("users"))

        except Exception as error:
            if connection:
                connection.rollback()

            print("ADD USER ERROR:", error)
            flash("Unable to create user. Check the entered information.", "danger")

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # Load doctors for the doctor selection dropdown
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                doctor_id,
                first_name,
                last_name
            FROM doctors
            ORDER BY first_name
        """)

        doctor_list = cursor.fetchall()

        return render_template(
            "add_user.html",
            doctors=doctor_list
        )

    except Exception as error:
        print("DOCTOR LIST ERROR:", error)
        flash("Unable to load the doctor list.", "danger")
        return redirect(url_for("users"))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


@app.route("/users/<int:user_id>/reset-password", methods=["GET", "POST"])
def reset_user_password(user_id):

    # Only ADMIN users can reset passwords
    if session.get("role", "").upper() != "ADMIN":
        abort(403)

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # Find the selected user
        cursor.execute("""
            SELECT username, full_name
            FROM users
            WHERE user_id = :user_id
        """, {"user_id": user_id})

        target_user = cursor.fetchone()

        if not target_user:
            flash("User account not found.", "danger")
            return redirect(url_for("users"))

        username = target_user[0]
        full_name = target_user[1]

        if request.method == "POST":

            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")

            if len(new_password) < 8:
                flash("Password must contain at least 8 characters.", "warning")
                return redirect(url_for(
                    "reset_user_password",
                    user_id=user_id
                ))

            if new_password != confirm_password:
                flash("Passwords do not match.", "danger")
                return redirect(url_for(
                    "reset_user_password",
                    user_id=user_id
                ))

            # Hash the new password before saving
            password_hash = generate_password_hash(new_password)

            cursor.execute("""
                UPDATE users
                SET password_hash = :password_hash
                WHERE user_id = :user_id
            """, {
                "password_hash": password_hash,
                "user_id": user_id
            })

            connection.commit()

            flash(
                f"Password reset successfully for {username}.",
                "success"
            )

            return redirect(url_for("users"))

        return render_template(
            "reset_user_password.html",
            user_id=user_id,
            username=username,
            full_name=full_name
        )

    except Exception as error:
        if connection:
            connection.rollback()

        print("RESET USER PASSWORD ERROR:", error)
        flash("Unable to reset the user's password.", "danger")
        return redirect(url_for("users"))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

# ==========================================================
# ACTIVATE / DEACTIVATE USER
# ==========================================================

@app.route("/users/status/<int:user_id>", methods=["POST"])
def change_user_status(user_id):

    connection = None
    cursor = None

    try:

        # Prevent an administrator from deactivating their own account
        if user_id == session.get("user_id"):
            flash("You cannot deactivate your own account.", "warning")
            return redirect(url_for("users"))

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT is_active
            FROM users
            WHERE user_id = :user_id
        """, {"user_id": user_id})

        user = cursor.fetchone()

        if not user:
            flash("User not found.", "danger")
            return redirect(url_for("users"))

        new_status = "N" if str(user[0]).upper() == "Y" else "Y"

        cursor.execute("""
            UPDATE users
            SET is_active = :new_status
            WHERE user_id = :user_id
        """, {
            "new_status": new_status,
            "user_id": user_id
        })

        connection.commit()

        if new_status == "Y":
            flash("User account activated successfully.", "success")
        else:
            flash("User account deactivated successfully.", "success")

        return redirect(url_for("users"))

    except Exception as error:
        if connection:
            connection.rollback()

        print("USER STATUS ERROR:", error)
        flash("Unable to update user status.", "danger")
        return redirect(url_for("users"))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()

if __name__ == "__main__":
    app.run(debug=True)
