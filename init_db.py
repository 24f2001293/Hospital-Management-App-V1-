from app import app,db,User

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

if __name__=="__main__":
    admin_create()
