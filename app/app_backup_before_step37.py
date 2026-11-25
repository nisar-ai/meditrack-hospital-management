
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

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

        cursor.execute("SELECT COUNT(*) FROM patients")
        total_patients = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM doctors")
        total_doctors = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM appointments")
        total_appointments = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM medicines")
        total_medicines = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM appointments
            WHERE appointment_date >= TRUNC(SYSDATE)
            AND appointment_date < TRUNC(SYSDATE) + 1
            AND appointment_status <> 'CANCELLED'
        """)
        today_appointments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM doctors
            WHERE availability_status = 'AVAILABLE'
        """)
        available_doctors = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM beds
            WHERE bed_status = 'AVAILABLE'
        """)
        available_beds = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE stock_quantity <= reorder_level
            AND medicine_status = 'ACTIVE'
        """)
        low_stock_medicines = cursor.fetchone()[0]

        cursor.execute("""
            SELECT NVL(SUM(amount_paid), 0)
            FROM payments
            WHERE payment_status = 'COMPLETED'
        """)
        total_revenue = cursor.fetchone()[0]

        cursor.execute("""
            SELECT NVL(SUM(
                GREATEST(
                    i.net_amount -
                    NVL((
                        SELECT SUM(p.amount_paid)
                        FROM payments p
                        WHERE p.invoice_id = i.invoice_id
                        AND p.payment_status = 'COMPLETED'
                    ), 0),
                    0
                )
            ), 0)
            FROM invoices i
            WHERE i.invoice_status <> 'CANCELLED'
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
        print("Dashboard Error:", error)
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
        new_status = request.form.get("availability_status")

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
# 13. RUN FLASK APPLICATION
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
