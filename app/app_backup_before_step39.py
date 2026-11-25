
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
import oracledb
from db import get_connection

app = Flask(__name__)
app.secret_key = "medtrack-development-secret-key"


# =====================================================
# 1. HOSPITAL DASHBOARD
# =====================================================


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

        # 4. Total medicines
        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
        """)
        total_medicines = cursor.fetchone()[0]

        # 5. Today's appointments
        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments
            WHERE appointment_date >= TRUNC(SYSDATE)
              AND appointment_date < TRUNC(SYSDATE) + 1
              AND UPPER(appointment_status) <> 'CANCELLED'
        """)
        today_appointments = cursor.fetchone()[0]

        # 6. Available doctors
        cursor.execute("""
            SELECT COUNT(*)
            FROM doctors
            WHERE UPPER(availability_status) = 'AVAILABLE'
        """)
        available_doctors = cursor.fetchone()[0]

        # 7. Available beds
        cursor.execute("""
            SELECT COUNT(*)
            FROM beds
            WHERE UPPER(bed_status) = 'AVAILABLE'
        """)
        available_beds = cursor.fetchone()[0]

        # 8. Low-stock medicines
        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE stock_quantity <= reorder_level
              AND UPPER(medicine_status) = 'ACTIVE'
        """)
        low_stock_medicines = cursor.fetchone()[0]

        # 9. Total revenue
        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE UPPER(payment_status) = 'COMPLETED'
        """)
        total_revenue = cursor.fetchone()[0]

        # 10. Outstanding invoices
        cursor.execute("""
            SELECT NVL(SUM(
                GREATEST(
                    i.net_amount -
                    NVL((
                        SELECT SUM(p.amount_paid)
                        FROM payments p
                        WHERE p.invoice_id = i.invoice_id
                          AND UPPER(p.payment_status) = 'COMPLETED'
                    ), 0),
                    0
                )
            ), 0)
            FROM invoices i
            WHERE UPPER(i.invoice_status) <> 'CANCELLED'
        """)
        outstanding_invoices = cursor.fetchone()[0]

        return render_template(
            "index.html",
            total_patients=total_patients,
            total_doctors=total_doctors,
            total_appointments=total_appointments,
            total_medicines=total_medicines,
            today_appointments=today_appointments,
            available_doctors=available_doctors,
            available_beds=available_beds,
            low_stock_medicines=low_stock_medicines,
            total_revenue=total_revenue,
            outstanding_invoices=outstanding_invoices
        )

    except Exception as error:
        print("DASHBOARD ERROR:", error)
        return f"Dashboard error: {error}", 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()



# =====================================================
# 2. VIEW AND SEARCH PATIENTS
# =====================================================

@app.route("/patients")
def patients():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()

    try:
        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            SELECT
                patient_id,
                first_name,
                last_name,
                date_of_birth,
                gender,
                blood_group,
                phone,
                email,
                patient_status
            FROM patients
        """

        if search:
            sql += """
                WHERE TO_CHAR(patient_id) LIKE :search
                OR LOWER(first_name) LIKE LOWER(:search)
                OR LOWER(last_name) LIKE LOWER(:search)
                OR phone LIKE :search
            """

            cursor.execute(
                sql + " ORDER BY patient_id DESC",
                {"search": f"%{search}%"}
            )
        else:
            cursor.execute(sql + " ORDER BY patient_id DESC")

        patient_records = cursor.fetchall()

        return render_template(
            "patients.html",
            patients=patient_records,
            search=search
        )

    except Exception as error:
        print("Patient Page Error:", error)
        return f"Patient page error: {error}", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# =====================================================
# 3. REGISTER NEW PATIENT
# =====================================================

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


if __name__ == "__main__":
    app.run(debug=True)
