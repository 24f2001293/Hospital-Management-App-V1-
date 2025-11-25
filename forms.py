from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,DateField,SubmitField,SelectField,TextAreaField
from wtforms.validators import InputRequired,Length,Email,EqualTo ,Regexp ,DataRequired,Optional
from datetime import time
class RegistrationForm(FlaskForm):
    username=StringField(validators=[InputRequired(),Length(min=5, max=25, message='Username must be in 5 to 25 characters')])
    email=StringField(validators=[InputRequired(),Email()])
    password=PasswordField(validators=[InputRequired(),Length(min=5,max=40,message='Password must be between 5 and 40 characters')])
    confirm_password=PasswordField(validators=[InputRequired(),EqualTo('password')])
    first_name=StringField(validators=[InputRequired()])
    last_name=StringField(validators=[InputRequired()])
    dob=DateField(format='%Y-%m-%d')
    contact_number=StringField(validators=[InputRequired(),Length(min=10,max=10,message='Enter a valid mobile number')])
    bloodgroup = SelectField(choices=[
        ("","Select Your Blood Group"),
        ('O+', 'O+'), ('O-', 'O-'), 
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-')
    ], validators=[InputRequired()])
    allergies=StringField(validators=[InputRequired()])
    address=TextAreaField(validators=[InputRequired()])
    submit=SubmitField()
class LoginForm(FlaskForm):
    username=StringField(validators=[InputRequired()])
    password=PasswordField(validators=[InputRequired()])
    submit=SubmitField()

class AddDoctor(FlaskForm):
    username=StringField(validators=[InputRequired(),Length(min=5, max=25, message='Username must be in 5 to 25 characters')])
    email=StringField(validators=[InputRequired(),Email()])
    password=PasswordField(validators=[InputRequired(),Length(min=5,max=40,message='Password must be between 5 and 40 characters')])
    first_name=StringField(validators=[InputRequired()])
    last_name=StringField(validators=[InputRequired()])
    quals=StringField(validators=[InputRequired()])
    bio=StringField(validators=[InputRequired()])
    department = SelectField(coerce=int, validators=[InputRequired()])
    submit = SubmitField()

class EditDoctor(FlaskForm):
    email = StringField( validators=[InputRequired(), Email()])
    first_name=StringField(validators=[InputRequired()])
    last_name=StringField(validators=[InputRequired()])
    quals=StringField(validators=[InputRequired()])
    bio=StringField(validators=[InputRequired()])
    department = SelectField(coerce=int, validators=[InputRequired()])
    submit = SubmitField()

class TreatmentForm(FlaskForm):
    diagnosis = TextAreaField( validators=[InputRequired()])
    prescription = TextAreaField(validators=[InputRequired()])
    notes = TextAreaField( validators=[]) 
    submit = SubmitField()


class UpdateProfileForm(FlaskForm):
    username=StringField(validators=[InputRequired(),Length(min=5, max=25, message='Username must be in 5 to 25 characters')])
    email=StringField(validators=[InputRequired(),Email()])
    password=PasswordField(validators=[Optional()])
    confirm_password=PasswordField(validators=[Optional(),EqualTo('password', message='Passwords must match')])
    first_name=StringField(validators=[InputRequired()])
    last_name=StringField(validators=[InputRequired()])
    dob=DateField(validators=[InputRequired()])
    contact_number = StringField(validators=[
        InputRequired(),
        Regexp(r'^\d{10}$', message='Please enter a valid 10-digit mobile number.'),
        Length(min=10,max=10,message='Enter a valid mobile number')
    ])
    bloodgroup = SelectField(choices=[
        ('O+', 'O+'), ('O-', 'O-'), 
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-')
    ], validators=[InputRequired()])
    allergies=StringField(validators=[InputRequired()])
    address=TextAreaField(validators=[InputRequired()])
    submit=SubmitField()

