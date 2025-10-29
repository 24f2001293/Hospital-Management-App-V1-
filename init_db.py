from app import app,db,User,Department

def admin_create():
    with app.app_context():
        db.create_all()
        print("Database created successfully")
        if not User.query.filter_by(username='admin').first():
            admin=User(
                username='admin',
                email='admin@blizzardhealth.org',
                role='admin'
            )
            print("Setting up admin details~~~~")
            admin.set_password("SaitamaKun")
            db.session.add(admin)
            db.session.commit()
            print("Admin added successfully")
        else:
            print("Admin already exists in the DB")
        if not Department.query.first():
            print("Creating non existing depts")
            departments = ['Cardiology', 'Neurology', 'Oncology', 'Pediatrics', 'Orthopedics','Emergency','Radiology','Nephrology','Gynecology']
            for dept_name in departments:
                newdept = Department(deptname=dept_name)
                db.session.add(newdept)
            db.session.commit()
            print("Departments created.")
        else:
            print("Departments already exist.")

if __name__=="__main__":
    admin_create()
