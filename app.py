from flask import Flask,request, render_template, redirect, url_for,flash
from flask_sqlalchemy import SQLAlchemy as sa 
from flask_login import UserMixin,LoginManager,login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import date, timedelta, time,datetime
from sqlalchemy import or_,func
from sqlalchemy.exc import IntegrityError
from forms import RegistrationForm,LoginForm,AddDoctor,EditDoctor,TreatmentForm,UpdateProfileForm
import os


load_dotenv()

app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project.db' 
app.config['SECRET_KEY']=os.getenv("SECRETKEY")
db=sa(app)
loginmanager = LoginManager(app)
loginmanager.init_app(app)
loginmanager.login_view='login'


class User(db.Model,UserMixin):
    id=db.Column(db.Integer,primary_key=True) #This auto increments so do not need to add the value manually in EACH STEP.
    username=db.Column(db.String(100),unique=True,nullable=False)
    email=db.Column(db.String(200),nullable=False,unique=True)
    password_hash =db.Column(db.String(125),nullable=False)
    role=db.Column(db.String(30),nullable=False,default='patient')
    is_active = db.Column(db.Boolean, nullable=False, default=True)



    def set_password(self,password):
        self.password_hash=generate_password_hash(password)
    def check_password(self,password):
        if self.password_hash is None:
            return False
        return check_password_hash(self.password_hash,password)

class Department(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    deptname=db.Column(db.String(80),unique=True,nullable=False)
    description=db.Column(db.String(200),nullable=True)
    doctors = db.relationship('Doctor', backref='department', lazy=True)


class Doctor(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    dept_id=db.Column(db.Integer,db.ForeignKey('department.id'),nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    quals=db.Column(db.String(200),nullable=True)
    bio = db.Column(db.Text, nullable=True)
    user = db.relationship('User', backref=db.backref('doctor', uselist=False))


class Patient(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    dob=db.Column(db.Date,nullable=True)
    contact_number = db.Column(db.String(20), nullable=False)
    bloodgroup=db.Column(db.String(10),nullable=True)
    allergies=db.Column(db.String(500),nullable=True)
    address=db.Column(db.String(600),nullable=True)
    user = db.relationship('User', backref=db.backref('patient', uselist=False))

class Appointment(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    patient_id=db.Column(db.Integer,db.ForeignKey('patient.id'),nullable=False)
    doctor_id=db.Column(db.Integer,db.ForeignKey('doctor.id'),nullable=False)
    appointment_datetime = db.Column(db.DateTime, nullable=False, index=True) 
    status = db.Column(db.Enum('Booked', 'Completed', 'Cancelled', name='appointmentstatus'), default='Booked', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    patient = db.relationship('Patient', backref=db.backref('appointments', lazy=True))
    doctor = db.relationship('Doctor', backref=db.backref('appointments', lazy=True))

class Treatment(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False, unique=True)
    diagnosis=db.Column(db.String(500),nullable=True)
    prescription=db.Column(db.String(400),nullable=True)
    further_tests=db.Column(db.String(500),nullable=True)
    notes=db.Column(db.String(500),nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    appointment = db.relationship('Appointment', backref=db.backref('treatment', uselist=False))

class DoctorAvailability(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    available_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.Enum('Available', 'Booked', name='slot_status'), default='Available', nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=True) # Who booked it
    __table_args__ = (db.UniqueConstraint('doctor_id', 'available_date', 'start_time', name='_doctor_time_slot_uc'),)


@loginmanager.user_loader
def load_user(id):
    return db.session.get(User, int(id))


@app.route("/")
def hello():
    if current_user.is_authenticated:
        if current_user.role=='admin':
            return redirect(url_for('admin__dashboard'))
        elif current_user.role=='doctor':
            return redirect(url_for('doctor__dashboard'))
        elif current_user.role=='patient':
            return redirect(url_for('patient__dashboard'))  
        else:
            return redirect(url_for("login"))
    else:
        return redirect(url_for("login"))

@app.route("/register",methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('hello'))
    form=RegistrationForm()
    if form.validate_on_submit():
        
        uname=form.username.data
        email=form.email.data
        password=form.password.data
        first_name=form.first_name.data 
        last_name=form.last_name.data
        dob=form.dob.data 
        contact_number=form.contact_number.data 
        bloodgroup=form.bloodgroup.data 
        allergies=form.allergies.data 
        address=form.address.data 

        if form.dob.data > date.today():
            flash('Date of birth cannot be in the future', 'danger')
            return render_template("register.html", form=form)

        exists=User.query.filter((User.username==uname)| (User.email==email)).first()
        if exists:
            flash('Username or Email already exists. Please choose another one.', 'danger')
            return redirect(url_for('register'))
        newuser=User(
            username=uname,
            email=email,
            role='patient'
        )
        newuser.set_password(password)
        db.session.add(newuser)

        newpatient=Patient(user=newuser,first_name=first_name,last_name=last_name,
                           dob=dob,contact_number=contact_number,bloodgroup=bloodgroup,
                           allergies=allergies,address=address)
        db.session.add(newpatient)
        db.session.commit()
        flash("User Registeration Successful",'success')
        login_user(newuser)
        return redirect(url_for('patient__dashboard'))

    return render_template("register.html",form=form)


@app.route("/login",methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('hello'))
    form=LoginForm()
    if form.validate_on_submit():
        user=User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("You have been blacklisted, please contact the admin for assitance",'danger')
                return redirect(url_for('login'))
            login_user(user)
            if user.role=='admin':
                return redirect(url_for('admin__dashboard'))
            elif user.role=='doctor':
                return redirect(url_for('doctor__dashboard'))
            else:
                return redirect(url_for('patient__dashboard'))
        else:
            flash('Login Unsuccessful. Please check your username and password and try again.','danger')
    return render_template("login.html",form=form)

@app.route("/logout")  
@login_required
def logout():
    logout_user()
    return redirect(url_for('hello'))



#DOCTOR ROUTES 
@app.route("/doctor/dashboard")
@login_required
def doctor__dashboard():
    if current_user.role!='doctor':
        return redirect(url_for('login'))
    doctor = current_user.doctor
    upcoming_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, 
        status='Booked'
    ).order_by(Appointment.appointment_datetime).all()


    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())  
    end_of_week = start_of_week + timedelta(days=6)          

    patient_ids = db.session.query(Appointment.patient_id).filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_datetime >= start_of_week,
        Appointment.appointment_datetime <= end_of_week
    ).distinct().all()
    patient_ids = [pid[0] for pid in patient_ids]
    assigned_patients = []
    for patient_id in patient_ids:
        patient = Patient.query.get(patient_id)
        
        appointments = Appointment.query.filter_by(
            doctor_id=doctor.id,
            patient_id=patient_id
        ).order_by(Appointment.appointment_datetime.desc()).all()
        
        last_visit = None
        total_visits = len([appt for appt in appointments if appt.status == 'Completed'])
        
        if appointments:
            last_visit = appointments[0].appointment_datetime
        
        assigned_patients.append({
            'patient': patient,
            'last_visit': last_visit,
            'total_visits': total_visits
        })
    
    assigned_patients.sort(key=lambda x: x['last_visit'] or datetime.min, reverse=True)

    return render_template('doctor_dashboard.html', appointments=upcoming_appointments,assigned_patients=assigned_patients)

@app.route("/doctor/consultation/<int:appointment_id>",methods=['GET','POST'])
@login_required
def consult(appointment_id):
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    appointment=Appointment.query.get_or_404(appointment_id)
    if appointment.doctor_id != current_user.doctor.id:
        flash("You are not authorized to view this appointment.", "danger")
        return redirect(url_for('doctor__dashboard'))
    patient=appointment.patient
    history=Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient.id,
        Appointment.status == 'Completed'
    ).order_by(Appointment.appointment_datetime.desc()).all()
    form=TreatmentForm()
    if form.validate_on_submit():
        new_treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data
        )
        db.session.add(new_treatment)
        appointment.status='Completed'
        db.session.commit()
        flash("Appointment has been marked completed.", "success")
        return redirect(url_for('doctor__dashboard'))
    return render_template('consultation.html', 
                           appointment=appointment, 
                           form=form, 
                           history=history)

@app.route("/doctor/patient/<int:patient_id>/medical-history")
@login_required
def patient_medical_history(patient_id):
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    
    doctor = current_user.doctor
    patient = Patient.query.get_or_404(patient_id)
    
    patient_assigned = Appointment.query.filter_by(
        doctor_id=doctor.id,
        patient_id=patient_id
    ).first()
    
    if not patient_assigned:
        flash("This patient is not assigned to you.", "danger")
        return redirect(url_for('doctor__dashboard'))
    
    treatments = Treatment.query.join(Appointment).filter(
        Appointment.patient_id == patient_id,
        Appointment.doctor_id == doctor.id
    ).order_by(Appointment.appointment_datetime.desc()).all()
    
    return render_template('patient_medical_history.html',
                         patient=patient,
                         treatments=treatments,
                         doctor=doctor)
@app.route("/doctor/cancel_appointment/<int:appointment_id>/confirm",methods=['GET'])
@login_required
def cancel_appointment(appointment_id):
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    appointment_cancel=Appointment.query.get_or_404(appointment_id)
    if appointment_cancel.doctor_id != current_user.doctor.id:
        flash("You are not authorized to view this appointment.", "danger")
        return redirect(url_for('doctor__dashboard'))
    return render_template('cancel_appointment_confirm.html', appointment=appointment_cancel)

@app.route("/doctor/consultation_cancel/<int:appointment_id>",methods=['POST'])
@login_required
def cancel_consult(appointment_id):
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    appointment_cancel=Appointment.query.get_or_404(appointment_id)
    if appointment_cancel.doctor_id != current_user.doctor.id:
        flash("You are not authorized to view this appointment.", "danger")
        return redirect(url_for('doctor__dashboard'))
    appointment_cancel.status='Cancelled'
    slot = DoctorAvailability.query.filter_by(
        doctor_id=current_user.doctor.id,
        available_date=appointment_cancel.appointment_datetime.date(),
        start_time=appointment_cancel.appointment_datetime.time()
    ).first()

    if slot:
        slot.status = 'Available'
        slot.patient_id = None

    db.session.commit()
    flash("The appointment has been successfully cancelled.", "success")
    return redirect(url_for('doctor__dashboard'))


@app.route("/book_appointment/confirm", methods=['POST'])
@login_required
def book_appointment_confirm():
    if current_user.role != 'patient':
        return redirect(url_for('login'))

    doctor_id = request.form.get('doctor_id')
    appointment_date_str = request.form.get('appointment_date')
    appointment_time_str = request.form.get('appointment_time')
    
    if not all([doctor_id, appointment_date_str, appointment_time_str]):
        flash('Booking information was incomplete. Please try again.', 'danger')
        return redirect(url_for('patient__dashboard'))


    try:
        appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
        appointment_time = time.fromisoformat(appointment_time_str)
        final_datetime = datetime.combine(appointment_date, appointment_time)
    except ValueError:
        flash('Invalid date or time format.', 'danger')
        return redirect(url_for('doc_availability_newpage', doc_id=doctor_id))

    try:
        available_slot = DoctorAvailability.query.filter_by(
            doctor_id=doctor_id,
            available_date=appointment_date,
            start_time=appointment_time,
            status='Available'
        ).first()
        if not available_slot:
            flash('Sorry, this time slot is no longer available. Please select another time.', 'danger')
            return redirect(url_for('doc_availability_newpage', doc_id=doctor_id))
        existing_appointment = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_datetime=final_datetime,
            status='Booked'
        ).first()

        if existing_appointment:
            flash('Sorry, this time slot was just booked by someone else. Please select another time.', 'danger')
            return redirect(url_for('doc_availability_newpage', doc_id=doctor_id))

        available_slot.status = 'Booked'
        available_slot.patient_id = current_user.patient.id
        new_appointment = Appointment(
            patient_id=current_user.patient.id,
            doctor_id=doctor_id,
            appointment_datetime=final_datetime,
            status='Booked'
        )
        
        db.session.add(new_appointment)
        db.session.commit()

        flash('Your appointment has been booked successfully!', 'success')
        return redirect(url_for('patient__dashboard'))

    except IntegrityError:
        db.session.rollback()
        flash('Booking failed due to a conflict. Please try again.', 'danger')
        return redirect(url_for('doc_availability_newpage', doc_id=doctor_id))


@app.route('/doctor/availability', methods=['GET', 'POST'])
@login_required
def availability():
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))

    doctor = current_user.doctor
    
    morning_slots = [time(8, 0), time(9, 0), time(10, 0), time(11, 0)]
    evening_slots = [time(16, 0), time(17, 0), time(18, 0), time(19, 0), time(20, 0)]

    if request.method == 'POST':
        date_str = request.form.get('date')
        slot_type = request.form.get('slot_type') 
        action = request.form.get('action') 
        
        if not all([date_str, slot_type, action]):
            flash('Invalid form submission.', 'danger')
            return redirect(url_for('availability'))
            
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        slots_to_process = []
        if slot_type == 'morning':
            slots_to_process = morning_slots
        elif slot_type == 'evening':
            slots_to_process = evening_slots

        if action == 'add':
            added_count = 0

            for slot_time in slots_to_process:
                exists = DoctorAvailability.query.filter_by(
                    doctor_id=doctor.id, available_date=target_date, start_time=slot_time
                ).first()
                if not exists:
                    new_slot = DoctorAvailability(doctor_id=doctor.id, available_date=target_date, start_time=slot_time,status='Available')
                    added_count += 1
                    db.session.add(new_slot)
            flash(f'{slot_type.capitalize()} slots for {target_date.strftime("%d %b")} have been added.', 'success')
            if added_count > 0:
                db.session.commit()
                flash(f'Added {added_count} {slot_type} slots for {target_date.strftime("%d %b")}.', 'success')
            else:
                flash(f'All {slot_type} slots for {target_date.strftime("%d %b")} already exist.', 'info')

        elif action == 'remove':
            slots_to_delete =DoctorAvailability.query.filter(
                DoctorAvailability.doctor_id == doctor.id,
                DoctorAvailability.available_date == target_date,
                DoctorAvailability.start_time.in_(slots_to_process),
                DoctorAvailability.status == 'Available'  
            ).all()

            removed_count = len(slots_to_delete)
            for slot in slots_to_delete:
                db.session.delete(slot)
            
            if removed_count > 0:
                db.session.commit()
                flash(f'Removed {removed_count} available {slot_type} slots for {target_date.strftime("%d %b")}.', 'warning')
            else:
                flash(f'No available {slot_type} slots found to remove for {target_date.strftime("%d %b")}. Some may already be booked.', 'info')

        return redirect(url_for('availability'))
    today = date.today()
    days_in_week = [today + timedelta(days=i) for i in range(7)]
    
    existing_slots_query = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.available_date.in_(days_in_week)
    ).all()
    
    existing_slots = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.available_date.in_(days_in_week)
    ).all()

    availability_by_date = {}
    for day in days_in_week:
        availability_by_date[day] = {'morning': False, 'evening': False}
        
        morning_count = sum(1 for slot in existing_slots 
                          if slot.available_date == day and slot.start_time in morning_slots)
        if morning_count > 0:
            availability_by_date[day]['morning'] = True
            
        evening_count = sum(1 for slot in existing_slots 
                          if slot.available_date == day and slot.start_time in evening_slots)
        if evening_count > 0:
            availability_by_date[day]['evening'] = True
    doctor_availability_stats = {}
    for day in days_in_week:
        morning_booked = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.available_date == day,
            DoctorAvailability.start_time.in_(morning_slots),
            DoctorAvailability.status == 'Booked'
        ).count()
        
        evening_booked = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.available_date == day,
            DoctorAvailability.start_time.in_(evening_slots),
            DoctorAvailability.status == 'Booked'
        ).count()
        
        doctor_availability_stats[day] = {
            'morning_booked': morning_booked,
            'evening_booked': evening_booked
        }

    return render_template('manage_availability.html', 
                        availability_schedule=availability_by_date,
                        dates_in_week=days_in_week,
                        doctor_availability_stats=doctor_availability_stats,
                        today=date.today())

            
@app.route('/doctor/availability/delete/<int:availability_id>', methods=['POST'])
@login_required
def delete_availability(availability_id):
    if current_user.role != 'doctor':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    slot_to_delete = DoctorAvailability.query.get_or_404(availability_id)
    if slot_to_delete.doctor_id != current_user.doctor.id:
        flash('You are not authorized to delete this availability slot.', 'danger')
        return redirect(url_for('availability'))
    db.session.delete(slot_to_delete)
    db.session.commit()
    flash('The availability slot has been removed successuflly.', 'success')
    return redirect(url_for('availability'))


#PATIENT ROUTES

@app.route("/patient/dashboard",methods=['GET'])
@login_required
def patient__dashboard():
    if current_user.role!='patient':
        flash("This page is for patients only.", "warning")
        if current_user.role == 'admin':
            return redirect(url_for('admin__dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor__dashboard'))
        else:
            return redirect(url_for('login')) 
    patient_details = current_user.patient

    upcoming_appointments = Appointment.query.filter_by(
        patient_id=patient_details.id,
        status='Booked'
    ).order_by(Appointment.appointment_datetime).all()
    all_depts = Department.query.order_by(Department.deptname).all()
    return render_template("patient_dashboard.html", 
                           patient=patient_details, 
                           appointments=upcoming_appointments,departments=all_depts)

@app.route("/department/<int:dept_id>")
@login_required
def department_details(dept_id):
    if current_user.role != 'patient':
        return redirect(url_for('login'))        
    department = Department.query.get_or_404(dept_id)
    doctors_in_dept = [doc for doc in department.doctors if doc.user.is_active]
    
    return render_template("department_details.html", 
                           department=department, 
                           doctors=doctors_in_dept)

@app.route("/doctor/profile/<int:doctor_id>")
@login_required
def doctor_profile(doctor_id):
    if current_user.role != 'patient':
        return redirect(url_for('login'))
    
    doctor = Doctor.query.get_or_404(doctor_id)
    department = Department.query.get(doctor.dept_id)
    
    return render_template('doctor_profile.html', 
                         doctor=doctor, 
                         department=department)

@app.route("/doctor/<int:doc_id>/availability")
@login_required
def doc_availability_newpage(doc_id):
    if current_user.role != 'patient':
        flash("You are not authorized to view this page", 'warning')
        return redirect(url_for('login'))
        
    doctor = Doctor.query.get_or_404(doc_id)
    today = date.today()
    week_end = today + timedelta(days=7)

    booked_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.status.in_(['Booked','Completed']),
        Appointment.appointment_datetime >= datetime.combine(today, time.min),
        Appointment.appointment_datetime < datetime.combine(week_end, time.min)
    ).all()

    booked_slots_set = {(appointment.appointment_datetime.date(), appointment.appointment_datetime.time()) for appointment in booked_appointments}

    morning_slots = [time(8, 0), time(9, 0), time(10, 0), time(11, 0)]
    evening_slots = [time(16, 0), time(17, 0), time(18, 0), time(19, 0), time(20, 0)]
    all_possible_slots = morning_slots + evening_slots

    existing_slots = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.available_date >= today,
        DoctorAvailability.available_date < week_end
    ).all()

    existing_slots_set = {(slot.available_date, slot.start_time) for slot in existing_slots}

    availability_by_date = {}
    dates_in_week = [today + timedelta(days=i) for i in range(7)]

    for day in dates_in_week:
        availability_by_date[day] = []
        
        for slot_time in all_possible_slots:
            slot_exists = (day, slot_time) in existing_slots_set
            is_booked = (day, slot_time) in booked_slots_set
            
            if slot_exists and not is_booked:
                availability_by_date[day].append({
                    "time": slot_time,
                    "is_available": True
                })
            elif slot_exists and is_booked:
                availability_by_date[day].append({
                    "time": slot_time,
                    "is_available": False
                })
    for day_slots in availability_by_date.values():
        day_slots.sort(key=lambda x: x['time'])

    return render_template('doctor_availability.html', 
                           doctor=doctor, 
                           availability_schedule=availability_by_date,
                           dates_in_week=dates_in_week)

@app.route("/patient/profile",methods=['GET','POST'])
def profile_update():
    if current_user.role!='patient':
        return redirect(url_for('login'))
    updatepatient=current_user.patient
    form=UpdateProfileForm()
    if form.validate_on_submit():
        if current_user.username != form.username.data:
            if User.query.filter_by(username=form.username.data).first():
                flash('That username is already taken. Please choose anither username.', 'danger')
                return render_template('update_profile.html', form=form)
            current_user.username = form.username.data
        if current_user.email != form.email.data :
            if User.query.filter_by(email=form.email.data).first():
                flash('That email is already registered. Please choose another.', 'danger')
                return render_template('update_profile.html', form=form)
            current_user.email = form.email.data
        if form.password.data:
            current_user.set_password(form.password.data)
        updatepatient.first_name = form.first_name.data
        updatepatient.last_name = form.last_name.data
        updatepatient.dob = form.dob.data

        updatepatient.contact_number = form.contact_number.data
        updatepatient.bloodgroup = form.bloodgroup.data
        updatepatient.allergies = form.allergies.data
        updatepatient.address = form.address.data
        db.session.commit()
        
        flash('Your profile has been updated successfully.', 'success')
        return redirect(url_for('patient__dashboard'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.first_name.data = updatepatient.first_name
        form.last_name.data = updatepatient.last_name
        form.dob.data = updatepatient.dob
    
        form.contact_number.data = updatepatient.contact_number
        form.bloodgroup.data = updatepatient.bloodgroup
        form.allergies.data = updatepatient.allergies
        form.address.data = updatepatient.address

    return render_template('update_profile.html', form=form)


@app.route("/patient/history")
@login_required
def history_of_patient():
    if current_user.role!='patient':
        return redirect(url_for('login'))
    comp_appointments=Appointment.query.filter_by(patient_id=current_user.patient.id,status='Completed').order_by(Appointment.appointment_datetime.desc()).all()
    return render_template('patient_history.html', appointments=comp_appointments)

@app.route("/patient/find_doctor")
@login_required
def find_doctor():
    if current_user.role!='patient':
        flash("This page is for patients only.", "warning")
        if current_user.role == 'admin':
            return redirect(url_for('admin__dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor__dashboard'))
        else:
            return redirect(url_for('login'))
    search=request.args.get('search_name')
    deptfilter=request.args.get('dept_filter')
    query = Doctor.query.join(User).filter(User.is_active == True)


    if search:
        doctor_full_name = func.concat(Doctor.first_name, ' ', Doctor.last_name)
        query = query.filter(
            or_(
                doctor_full_name.ilike(f'%{search}%')
            ))
    if deptfilter:
        query = query.filter(Doctor.dept_id == deptfilter)


    doclist=query.order_by(Doctor.first_name).all()
    alldept=Department.query.order_by('deptname').all()
    return render_template('find_doctor.html', 
                           doctors=doclist, 
                           departments=alldept)


@app.route('/patient/cancel_appointment/<int:appointment_id>', methods=['GET','POST'])
@login_required
def patient_cancel_appointment(appointment_id):
    if current_user.role != 'patient':
        return redirect(url_for('login'))
    
    appointment_to_cancel = Appointment.query.get_or_404(appointment_id)

    if appointment_to_cancel.patient_id != current_user.patient.id:
        flash('You are not authorized to cancel this appointment.', 'danger')
        return redirect(url_for('patient__dashboard'))
    return render_template('patient_cancel_confirm.html', appointment=appointment_to_cancel)

@app.route("/patient/cancel_appointment/<int:appointment_id>/confirm",methods=['POST'])
@login_required
def patient_cancel_appointment_confirm(appointment_id):
    if current_user.role != 'patient':
            return redirect(url_for('login'))
    appointmentcancel = Appointment.query.get_or_404(appointment_id)
    if appointmentcancel.patient_id != current_user.patient.id:
        flash('You are not authorized to cancel this appointment.', 'danger')
        return redirect(url_for('patient__dashboard'))
    try:
        slot_date = appointmentcancel.appointment_datetime.date()
        slot_time = appointmentcancel.appointment_datetime.time()
        doctor_id = appointmentcancel.doctor_id
        
        appointmentcancel.status = 'Cancelled'
        
        slot = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.available_date == slot_date,
            DoctorAvailability.start_time == slot_time
        ).first()
        
        if slot:
            slot.status = 'Available'  
            slot.patient_id = None    
        else:
            new_slot = DoctorAvailability(
                doctor_id=doctor_id,
                available_date=slot_date,
                start_time=slot_time,
                status='Available',    
                patient_id=None      
            )
            db.session.add(new_slot)
        
        db.session.commit()
        flash('Your appointment has been successfully cancelled and the slot is now available for others.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error cancelling appointment. Please try again.', 'danger')
        print(f"Error: {e}")

    flash('Your appointment has been successfully cancelled.', 'success')
    return redirect(url_for('patient__dashboard'))


#ADMIN ROUTES

@app.route("/admin/dashboard")
@login_required
def admin__dashboard():
    if current_user.role!='admin':
        flash("You do not have authorization to view this page",'danger')
        if current_user.role=='doctor':
            return redirect(url_for('doctor__dashboard'))
        elif current_user.role=='patient':
            return redirect(url_for('patient__dashboard'))
        else:
            return redirect(url_for('login'))
    docs=Doctor.query.count()
    appointment_count =Appointment.query.count()
    patients=Patient.query.count()
    search=request.args.get('search_query')
    deptfilter=request.args.get('dept_filter')
    
    query = db.session.query(Doctor)

    if search:
        full_name = func.concat(Doctor.first_name, ' ', Doctor.last_name)
        query = query.filter(full_name.ilike(f'%{search}%'))



    if deptfilter:
        query = query.filter(Doctor.dept_id == deptfilter)
    all_departments = Department.query.order_by('deptname').all()
    doctors_list = query.order_by(Doctor.id,Doctor.first_name).all()

    patient_search = request.args.get('patient_search')
    patient_query = Patient.query
    if patient_search:
        patient_query = patient_query.join(User).filter(
            or_(
                Patient.first_name.ilike(f'%{patient_search}%'),
                Patient.last_name.ilike(f'%{patient_search}%'),
                User.email.ilike(f'%{patient_search}%'),
                Patient.contact_number.ilike(f'%{patient_search}%')
            )
        )
    
    patients_list = patient_query.order_by(Patient.id,Patient.first_name).all()
    


    appointmentsearch=request.args.get('appointmentsearch')
    statusfilter=request.args.get('status_filter')
    appointmentquery = db.session.query(Appointment).join(Patient).join(Doctor)
    if appointmentsearch:
        patient_full_name = func.concat(Patient.first_name, ' ', Patient.last_name)
        doctor_full_name = func.concat(Doctor.first_name, ' ', Doctor.last_name)
        appointmentquery = appointmentquery.filter(
            or_(
                patient_full_name.ilike(f'%{appointmentsearch}%'),
                doctor_full_name.ilike(f'%{appointmentsearch}%')
            ))
    if statusfilter:
        appointmentquery = appointmentquery.filter(Appointment.status == statusfilter)

    appointments = appointmentquery.order_by(Appointment.appointment_datetime.desc()).all()

    return render_template('admin_baseline.html',docs=docs,patient=patients,appointment=appointment_count ,doctors=doctors_list, 
                           departments=all_departments,patients_list=patients_list,appointments=appointments)

@app.route("/admin/edit_patient/<int:patient_id>", methods=['GET', 'POST'])
@login_required
def edit_patient(patient_id):
    if current_user.role != 'admin':
        return redirect(url_for('login'))
    
    patient = Patient.query.get_or_404(patient_id)
    form = UpdateProfileForm()
    
    if form.validate_on_submit():
        try:
            if patient.user.username != form.username.data:
                if User.query.filter_by(username=form.username.data).first():
                    flash('That username is already taken. Please choose another username.', 'danger')
                    return render_template('edit_patient.html', form=form, patient=patient)
                patient.user.username = form.username.data  # UPDATE THE USERNAME
            
            if patient.user.email != form.email.data:
                if User.query.filter_by(email=form.email.data).first():
                    flash('That email is already registered. Please choose another.', 'danger')
                    return render_template('edit_patient.html', form=form, patient=patient)
                patient.user.email = form.email.data
            
            patient.first_name = form.first_name.data
            patient.last_name = form.last_name.data
            patient.dob = form.dob.data
            patient.contact_number = form.contact_number.data
            patient.bloodgroup = form.bloodgroup.data
            patient.allergies = form.allergies.data
            patient.address = form.address.data
            
            if form.password.data:
                patient.user.set_password(form.password.data)
            
            db.session.commit()
            flash('Patient profile has been updated successfully!', 'success')
            return redirect(url_for('admin__dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating patient. Please try again.', 'danger')
            print(f"Error: {e}")
    
    elif request.method == 'GET':
        form.username.data = patient.user.username
        form.email.data = patient.user.email
        form.first_name.data = patient.first_name
        form.last_name.data = patient.last_name
        form.dob.data = patient.dob
        form.contact_number.data = patient.contact_number
        form.bloodgroup.data = patient.bloodgroup
        form.allergies.data = patient.allergies
        form.address.data = patient.address
    
    return render_template('edit_patient.html', form=form, patient=patient)
@app.route('/admin/toggle_user_status/<int:user_id>', methods=['POST'])
@login_required
def toggle_user_status(user_id):
    if current_user.role != 'admin':
        flash("Unauthorized action.", "danger")
        return redirect(url_for('login'))
    
    user_to_toggle = User.query.get_or_404(user_id)

    if user_to_toggle.id == current_user.id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for('admin__dashboard'))

    user_to_toggle.is_active = not user_to_toggle.is_active
    db.session.commit()
    
    status = "activated" if user_to_toggle.is_active else "deactivated"
    flash(f"User '{user_to_toggle.username}' has been successfully {status}.", "success")
    
    if user_to_toggle.role == 'doctor':
        return redirect(url_for('admin__dashboard', _anchor='doctors'))
    elif user_to_toggle.role == 'patient':
        return redirect(url_for('admin__dashboard', _anchor='patients'))
    
    return redirect(url_for('admin__dashboard'))



@app.route("/admin/add_doctor",methods=['GET','POST'])
@login_required
def add_doctor():
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    form=AddDoctor()
    form.department.choices = [(d.id, d.deptname) for d in Department.query.order_by('deptname').all()]
    if form.validate_on_submit():
        username=form.username.data
        email=form.email.data
        password=form.password.data
        first_name=form.first_name.data
        last_name=form.last_name.data
        quals=form.quals.data
        bio=form.bio.data
        department=form.department.data
        exists=User.query.filter((User.username == username) | (User.email == email)).first()
        if exists:
            flash("Username/ Email already exists. Try with another")
            return render_template('add_doctor.html', form=form)
        newuser=User(username=username,email=email,role='doctor')
        newuser.set_password(password)
        db.session.add(newuser)
        newdoc=Doctor(user=newuser,dept_id=department,first_name=first_name,last_name=last_name,quals=quals,bio=bio)
        db.session.add(newdoc)
        db.session.commit()

        flash(f'Dr. {first_name} {last_name} has been added successfully.', 'success')
        return redirect(url_for('admin__dashboard'))
    return render_template('add_doctor.html', form=form)

@app.route("/admin/delete_doctor/<int:doctor_id>",methods=['POST'])
@login_required
def delete_docs(doctor_id):
    if current_user.role != 'admin':
        flash("Unauthorized action.", "danger")
        return redirect(url_for('login'))

    docdelete=Doctor.query.get_or_404(doctor_id)
    usertodel=docdelete.user
    Appointment.query.filter_by(doctor_id=docdelete.id).delete()

    db.session.delete(docdelete)
    db.session.delete(usertodel)
    db.session.commit()

    flash(f'Doctor {docdelete.first_name} {docdelete.last_name} has been deleted successfully','success')
    return redirect(url_for('admin__dashboard'))

@app.route("/admin/delete_doctor/<int:doctor_id>/confirm",methods=['GET'])
@login_required
def delete_doctor_confirm(doctor_id):
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    doctor_to_delete = Doctor.query.get_or_404(doctor_id)    
    return render_template('delete_doctor_confirm.html', doctor=doctor_to_delete)

@app.route("/admin/edit_doctor/<int:doctor_id>",methods=['GET','POST'])
@login_required
def edit_doctor(doctor_id):
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    doctorupdate = Doctor.query.get_or_404(doctor_id)    
    form = EditDoctor()
    form.department.choices = [(d.id, d.deptname) for d in Department.query.order_by('deptname').all()]
    if form.validate_on_submit():
        newemail=form.email.data
        if newemail!=doctorupdate.user.email:
            exists=User.query.filter_by(email=newemail).first()
            if exists:
                flash('The given email is already registered to another user.', 'danger')
                return render_template('edit_doctor.html', form=form, doctor=doctorupdate)
        doctorupdate.user.email = form.email.data
        doctorupdate.first_name = form.first_name.data
        doctorupdate.last_name = form.last_name.data
        doctorupdate.dept_id = form.department.data
        doctorupdate.quals = form.quals.data
        doctorupdate.bio = form.bio.data
        db.session.commit()
        flash(f"Profile for Doctor {doctorupdate.first_name} {doctorupdate.last_name} has been updated successfuly",'success' )
        return redirect(url_for('admin__dashboard'))
    elif request.method=='GET':
        form.email.data = doctorupdate.user.email
        form.first_name.data = doctorupdate.first_name
        form.last_name.data = doctorupdate.last_name
        form.department.data = doctorupdate.dept_id
        form.quals.data = doctorupdate.quals
        form.bio.data = doctorupdate.bio
    return render_template('edit_doctor.html', form=form, doctor=doctorupdate)

@app.route("/admin/appointments")
@login_required
def appointmentview():
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    search=request.args.get('search_query')
    statusfilter=request.args.get('status_filter')
    query = db.session.query(Appointment).join(Patient).join(Doctor)
    if search:
        patient_full_name = func.concat(Patient.first_name, ' ', Patient.last_name)
        doctor_full_name = func.concat(Doctor.first_name, ' ', Doctor.last_name)
        query = query.filter(
            or_(
                patient_full_name.ilike(f'%{search}%'),
                doctor_full_name.ilike(f'%{search}%')
            ))
    if statusfilter:
        query = query.filter(Appointment.status == statusfilter)

    appointments = query.order_by(Appointment.appointment_datetime.desc()).all()
    
    return render_template('appointments_list.html',appointments=appointments)


@app.route("/admin/delete_patient/<int:patient_id>/confirm")
@login_required
def delete_patient_confirm(patient_id):
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
    patient = Patient.query.get_or_404(patient_id)
    return render_template('delete_patient_confirm.html', patient=patient)

@app.route("/admin/delete_patient/<int:patient_id>/execute", methods=['POST'])
@login_required
def delete_patient(patient_id):
    if current_user.role != 'admin':
        flash("Unauthorized access.", "danger")
        return redirect(url_for('login'))
        
    patientdel = Patient.query.get_or_404(patient_id)
    user_to_delete = patientdel.user

    appointments_to_delete = Appointment.query.filter_by(patient_id=patientdel.id).all()
    for appt in appointments_to_delete:
        Treatment.query.filter_by(appointment_id=appt.id).delete()
        db.session.delete(appt)

    db.session.delete(patientdel)
    db.session.delete(user_to_delete)
    db.session.commit()

    flash(f'Patient {patientdel.first_name} and all their data have been deleted.', 'success')
    return redirect(url_for('admin__dashboard'))


@app.route('/setup_test_data')
def setup_test_data():
    """Route to setup comprehensive test data with doctors, patients, and appointments"""
    try:
        with app.app_context():
            print("Starting test data setup...")

            # --- 1. CLEANUP EXISTING TEST DATA ---
            test_users = User.query.filter(
                User.username.in_(['test_admin', 'test_doctor1', 'test_doctor2', 'test_patient1', 'test_patient2', 'test_patient3'])
            ).all()
            
            for user in test_users:
                if user.role == 'doctor':
                    doctor = Doctor.query.filter_by(user_id=user.id).first()
                    if doctor:
                        # Delete availability slots
                        DoctorAvailability.query.filter_by(doctor_id=doctor.id).delete()
                        # Delete appointments and treatments
                        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
                        for appt in appointments:
                            Treatment.query.filter_by(appointment_id=appt.id).delete()
                            db.session.delete(appt)
                        db.session.delete(doctor)
                elif user.role == 'patient':
                    patient = Patient.query.filter_by(user_id=user.id).first()
                    if patient:
                        appointments = Appointment.query.filter_by(patient_id=patient.id).all()
                        for appt in appointments:
                            Treatment.query.filter_by(appointment_id=appt.id).delete()
                            db.session.delete(appt)
                        db.session.delete(patient)
                db.session.delete(user)
            
            db.session.commit()
            print("Cleaned up existing test data")

            # --- 2. CREATE DEPARTMENTS IF THEY DON'T EXIST ---
            departments_data = [
                {'name': 'Cardiology', 'desc': 'Heart and cardiovascular system specialists'},
                {'name': 'Neurology', 'desc': 'Brain and nervous system specialists'},
                {'name': 'Pediatrics', 'desc': 'Medical care for children and adolescents'},
                {'name': 'Orthopedics', 'desc': 'Bones, joints, and muscles specialists'},
                {'name': 'Emergency', 'desc': 'Emergency medical care'}
            ]

            departments = {}
            for dept_data in departments_data:
                dept = Department.query.filter_by(deptname=dept_data['name']).first()
                if not dept:
                    dept = Department(deptname=dept_data['name'], description=dept_data['desc'])
                    db.session.add(dept)
                departments[dept_data['name']] = dept
            
            db.session.commit()
            print("Departments setup completed")

            # --- 3. CREATE TEST DOCTORS ---
            doctors_data = [
                {
                    'username': 'test_doctor1',
                    'email': 'dr.smith@hospital.com',
                    'password': 'password123',
                    'first_name': 'John',
                    'last_name': 'Smith',
                    'department': 'Cardiology',
                    'quals': 'MD, Cardiology Board Certified',
                    'bio': 'Experienced cardiologist with 15 years of practice.'
                },
                {
                    'username': 'test_doctor2', 
                    'email': 'dr.wilson@hospital.com',
                    'password': 'password123',
                    'first_name': 'Sarah',
                    'last_name': 'Wilson',
                    'department': 'Neurology',
                    'quals': 'MD, PhD, Neurology Specialist',
                    'bio': 'Neurology specialist focusing on migraine treatments.'
                },
                {
                    'username': 'test_doctor3',
                    'email': 'dr.brown@hospital.com', 
                    'password': 'password123',
                    'first_name': 'Michael',
                    'last_name': 'Brown',
                    'department': 'Pediatrics',
                    'quals': 'MD, Pediatric Medicine',
                    'bio': 'Pediatrician with special interest in child development.'
                }
            ]

            doctors = {}
            for doc_data in doctors_data:
                # Check if user already exists
                existing_user = User.query.filter_by(username=doc_data['username']).first()
                if existing_user:
                    db.session.delete(existing_user)
                
                user = User(
                    username=doc_data['username'],
                    email=doc_data['email'],
                    role='doctor'
                )
                user.set_password(doc_data['password'])
                db.session.add(user)
                db.session.flush()  # Get the user ID
                
                doctor = Doctor(
                    user_id=user.id,
                    dept_id=departments[doc_data['department']].id,
                    first_name=doc_data['first_name'],
                    last_name=doc_data['last_name'],
                    quals=doc_data['quals'],
                    bio=doc_data['bio']
                )
                db.session.add(doctor)
                doctors[doc_data['username']] = doctor
            
            db.session.commit()
            print("Doctors created successfully")

            # --- 4. CREATE TEST PATIENTS ---
            patients_data = [
                {
                    'username': 'test_patient1',
                    'email': 'patient1@example.com',
                    'password': 'password123',
                    'first_name': 'Alice',
                    'last_name': 'Johnson',
                    'dob': date(1990, 5, 15),
                    'contact_number': '5555555555',
                    'bloodgroup': 'A+',
                    'allergies': 'Penicillin, Shellfish',
                    'address': '123 Main St, Cityville'
                },
                {
                    'username': 'test_patient2',
                    'email': 'patient2@example.com', 
                    'password': 'password123',
                    'first_name': 'Bob',
                    'last_name': 'Williams',
                    'dob': date(1985, 8, 22),
                    'contact_number': '5555555556',
                    'bloodgroup': 'O-',
                    'allergies': 'None',
                    'address': '456 Oak Ave, Townsville'
                },
                {
                    'username': 'test_patient3',
                    'email': 'patient3@example.com',
                    'password': 'password123', 
                    'first_name': 'Carol',
                    'last_name': 'Davis',
                    'dob': date(1978, 12, 3),
                    'contact_number': '5555555557',
                    'bloodgroup': 'B+',
                    'allergies': 'Dust mites, Pollen',
                    'address': '789 Pine Rd, Villagetown'
                }
            ]

            patients = {}
            for patient_data in patients_data:
                # Check if user already exists
                existing_user = User.query.filter_by(username=patient_data['username']).first()
                if existing_user:
                    db.session.delete(existing_user)
                
                user = User(
                    username=patient_data['username'],
                    email=patient_data['email'],
                    role='patient'
                )
                user.set_password(patient_data['password'])
                db.session.add(user)
                db.session.flush()
                
                patient = Patient(
                    user_id=user.id,
                    first_name=patient_data['first_name'],
                    last_name=patient_data['last_name'],
                    dob=patient_data['dob'],
                    contact_number=patient_data['contact_number'],
                    bloodgroup=patient_data['bloodgroup'],
                    allergies=patient_data['allergies'],
                    address=patient_data['address']
                )
                db.session.add(patient)
                patients[patient_data['username']] = patient
            
            db.session.commit()
            print("Patients created successfully")

            # --- 5. CREATE AVAILABILITY SLOTS ---
            morning_slots = [time(9, 0), time(10, 0), time(11, 0)]
            afternoon_slots = [time(14, 0), time(15, 0), time(16, 0)]
            
            # Create availability for next 7 days
            for i in range(1, 8):
                avail_date = date.today() + timedelta(days=i)
                
                for doctor in doctors.values():
                    # Add some morning slots
                    for slot_time in morning_slots[:2]:  # First 2 morning slots
                        # Check if slot already exists
                        existing_slot = DoctorAvailability.query.filter_by(
                            doctor_id=doctor.id,
                            available_date=avail_date,
                            start_time=slot_time
                        ).first()
                        if not existing_slot:
                            availability = DoctorAvailability(
                                doctor_id=doctor.id,
                                available_date=avail_date,
                                start_time=slot_time,
                                status='Available'
                            )
                            db.session.add(availability)
                    
                    # Add some afternoon slots on certain days
                    if i % 2 == 0:  # Every other day
                        for slot_time in afternoon_slots[:2]:
                            existing_slot = DoctorAvailability.query.filter_by(
                                doctor_id=doctor.id,
                                available_date=avail_date,
                                start_time=slot_time
                            ).first()
                            if not existing_slot:
                                availability = DoctorAvailability(
                                    doctor_id=doctor.id,
                                    available_date=avail_date,
                                    start_time=slot_time,
                                    status='Available'
                                )
                                db.session.add(availability)
            
            db.session.commit()
            print("Availability slots created")

            # --- 6. CREATE SAMPLE APPOINTMENTS ---
            
            # Completed appointment with treatment
            completed_datetime = datetime.combine(date.today() - timedelta(days=5), time(10, 0))
            completed_appt = Appointment(
                patient_id=patients['test_patient1'].id,
                doctor_id=doctors['test_doctor1'].id,
                appointment_datetime=completed_datetime,
                status='Completed'
            )
            db.session.add(completed_appt)
            db.session.flush()
            
            treatment = Treatment(
                appointment_id=completed_appt.id,
                diagnosis='Hypertension',
                prescription='Lisinopril 10mg daily, monitor blood pressure',
                notes='Patient advised to reduce sodium intake and exercise regularly'
            )
            db.session.add(treatment)

            # Upcoming booked appointment
            upcoming_datetime = datetime.combine(date.today() + timedelta(days=2), time(11, 0))
            booked_appt = Appointment(
                patient_id=patients['test_patient2'].id,
                doctor_id=doctors['test_doctor2'].id,
                appointment_datetime=upcoming_datetime,
                status='Booked'
            )
            db.session.add(booked_appt)

            # Another upcoming appointment
            another_datetime = datetime.combine(date.today() + timedelta(days=3), time(14, 0))
            another_appt = Appointment(
                patient_id=patients['test_patient3'].id,
                doctor_id=doctors['test_doctor3'].id,
                appointment_datetime=another_datetime,
                status='Booked'
            )
            db.session.add(another_appt)

            # Cancelled appointment
            cancelled_datetime = datetime.combine(date.today() - timedelta(days=2), time(9, 0))
            cancelled_appt = Appointment(
                patient_id=patients['test_patient1'].id,
                doctor_id=doctors['test_doctor2'].id,
                appointment_datetime=cancelled_datetime,
                status='Cancelled'
            )
            db.session.add(cancelled_appt)

            db.session.commit()
            print("Appointments created successfully")

            # --- 7. CREATE TEST ADMIN USER ---
            admin_user = User.query.filter_by(username='test_admin').first()
            if not admin_user:
                admin_user = User(
                    username='test_admin',
                    email='admin@hospital.com',
                    role='admin'
                )
                admin_user.set_password('admin123')
                db.session.add(admin_user)
                db.session.commit()
                print("Admin user created")

            print("=== TEST DATA SETUP COMPLETED SUCCESSFULLY ===")
            print("Test accounts created:")
            print("- Admin: test_admin / admin123")
            print("- Doctors: test_doctor1, test_doctor2, test_doctor3 / password123")  
            print("- Patients: test_patient1, test_patient2, test_patient3 / password123")
            print(f"- Sample appointments: Completed, Booked, and Cancelled statuses")
            print(f"- Availability slots: Next 7 days with morning/afternoon slots")

            return '''
            <h1>Test Data Setup Complete! ✅</h1>
            <h3>Test Accounts Created:</h3>
            <ul>
                <li><strong>Admin:</strong> test_admin / admin123</li>
                <li><strong>Doctors:</strong> test_doctor1, test_doctor2, test_doctor3 / password123</li>
                <li><strong>Patients:</strong> test_patient1, test_patient2, test_patient3 / password123</li>
            </ul>
            <p><strong>Features to test:</strong></p>
            <ul>
                <li>Login with different roles</li>
                <li>Book appointments (as patient)</li>
                <li>Manage availability (as doctor)</li>
                <li>View and complete consultations (as doctor)</li>
                <li>Admin dashboard functionality</li>
                <li>Patient medical history</li>
            </ul>
            <p><a href="/">Go to Homepage</a></p>
            '''

    except Exception as e:
        db.session.rollback()
        import traceback
        print(f"Error setting up test data: {str(e)}")
        print(traceback.format_exc())
        return f'''
        <h1>Error Setting Up Test Data</h1>
        <p>Error: {str(e)}</p>
        <p><a href="/">Return to Homepage</a></p>
        '''
if __name__=="__main__":
    app.run(debug=True)