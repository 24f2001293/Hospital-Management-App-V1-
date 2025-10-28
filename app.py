from flask import Flask,request, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy as sa 
from flask_login import UserMixin,LoginManager,login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from load_dotenv import load_dotenv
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


    def set_password(self,password):
        self.password_hash=generate_password_hash(password)
    def check_password(self,password):
        if self.password_hash is None:
            return False
        return check_password_hash(self.password_hash,password)

@loginmanager.user_loader
def load_user(id):
    return db.session.get(User, int(id))


@app.route("/")
def hello():
    return render_template("index.html")

@app.route("/register",methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('hello'))
    if request.method=='POST':
        uname=request.form.get('username')
        email=request.form.get('email')
        password=request.form.get('password')

        exists=User.query.filter((User.username==uname)| (User.email==email)).first()
        if exists:
            return "<H3>Username or Email already exists! Try again! " 
        newuser=User(
            username=uname,
            email=email,
            role='patient'
        )
        newuser.set_password(password)
        db.session.add(newuser)
        db.session.commit()
        login_user(newuser)
        return redirect(url_for('patient__dashboard'))
    return render_template("register.html")


@app.route("/login",methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('hello'))
    if request.method=='POST':
        uname=request.form.get('username')
        password=request.form.get('password')
        user=User.query.filter_by(username=uname).first()
        if user and user.check_password(password):
            login_user(user)
            if user.role=='admin':
                return redirect(url_for('admin__dashboard'))
            elif user.role=='doctor':
                return redirect(url_for('doctor__dashboard'))
            else:
                return redirect(url_for('patient__dashboard'))
        else:
            return "<H3>Invalid Username or Password! Please try again</H3>"
    return render_template("login.html")

@app.route("/logout")  
@login_required
def logout():
    logout_user()
    return redirect(url_for('hello'))

@app.route("/admin/dashboard")
@login_required
def admin__dashboard():
    if current_user.role!='admin':
        return "<H1> FORBIDDDEN ACCESS </H1>"
    return "<H1> THIS IS PLACEHOLDER FOR ADMIN DASHBOARD </H1> <a href='{{url_for('logout')}}'>Logout</a>"

@app.route("/doctor/dashboard")
@login_required
def doctor__dashboard():
    if current_user.role!='doctor':
        return "<H1> FORBIDDDEN ACCESS </H1>"
    return "<H1> THIS IS PLACEHOLDER FOR DOCTOR DASHBOARD </H1> <a href='{{url_for('logout')}}'>Logout</a>"

@app.route("/patient/dashboard")
@login_required
def patient__dashboard():
    if current_user.role!='patient':
        return "<H1> FORBIDDDEN ACCESS </H1>"
    return render_template("patient_dashboard.html")


@app.route("/add/<name>/<role>")
def adduser(name,role):
    newuser=User(name=name,role=role)
    db.session.add(newuser)
    db.session.commit()
    return f"<h1> Added {name} with role {role} to the DB!</h1>"

@app.route("/<id>")
def get_user(id):
    user=User.query.get(id)
    if user:
        return f"<h1>User: {user.name}</h1><p>Role: {user.role}</p>"
    else:
        return "<h1>User not found!</h1>"

if __name__=="__main__":
    app.run(debug=True)