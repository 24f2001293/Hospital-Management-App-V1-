from app import app,db,User,Department,Doctor

def admin_create():
    with app.app_context():
        print("Dropping Previous Residue")
        db.drop_all()
        print("Creating new tablesss")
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
            departments = [('Cardiology','The Department which specializes in the diagnosis and treatment of heart and cardiovascular conditions' ), 
                           ('Neurology','The Department which specializes in the diagnosis and treatment of nervous system issues disorders of the nervous system, including the brain, spinal cord, and nerves'), 
                           ('Oncology','The Department which specializes in the diagnosis, treatment, and prevention of cancer and tumors '), 
                           ('Pediatrics','The Department which provides medical care for infants, children, and adolescents'), 
                            ('Orthopedics', 'The Department which focuses on injuries and diseases of the musculoskeletal system (bones, joints, muscles).'),
                            ('Emergency', 'The Department which provides immediate treatment for acute illnesses and trauma injuries 24/7.'),
                            ('Radiology', 'The Department which uses medical imaging technologies (X-ray, CT, MRI) to diagnose and treat diseases.'),
                            ('Nephrology', 'The Department which specializes in kidney care and the treatment of kidney diseases.'),
                            ('Gynecology', 'The Department which focuses on the health of the female reproductive system.')
]
            deptmap = {} 

            for dept_name,desc in departments:
                newdept = Department(deptname=dept_name,description=desc)
                db.session.add(newdept)
                deptmap[dept_name]=newdept
            db.session.commit()
            print("Departments created.")
        else:
            print("Departments already exist.")
        doclist=[
            ('dr_house', 'house@blizzardhealth.com', 'doctor123', 'Gregory', 'House', 'MD, Nephrologist',
            'Expert nephrologist known for solving complex diagnostic puzzles.', 'Nephrology'),

            ('dr_wilson', 'wilson@blizzardhealth.com', 'doctor123', 'James', 'Wilson', 'MD, Oncologist',
            'Compassionate oncologist with 20 years of experience in cancer treatment.', 'Oncology'),

            ('dr_cuddy', 'cuddy@blizzardhealth.com', 'doctor123', 'Lisa', 'Cuddy', 'MD, Gynecology',
            'Specialist in gynecology with strong leadership and hospital administration skills.', 'Gynecology'),

            ('dr_foreman', 'foreman@blizzardhealth.com', 'doctor123', 'Eric', 'Foreman', 'MD, Neurology',
            'Calm, logical neurologist with strong clinical diagnostic skills.', 'Neurology'),

            ('dr_chase', 'chase@blizzardhealth.com', 'doctor123', 'Robert', 'Chase', 'MD, Emergency Medicine',
            'Critical care specialist with surgical experience in emergency cases.', 'Emergency'),

            ('dr_cameron', 'cameron@blizzardhealth.com', 'doctor123', 'Allison', 'Cameron', 'MD, Pediatrics',
            'Pediatric specialist with strong grounding in immunology.', 'Pediatrics'),

            ('dr_grey', 'grey@blizzardhealth.com', 'doctor123', 'Meredith', 'Grey', 'MD, FACS',
            'General surgeon with extensive experience in trauma and emergency care.', 'Emergency')
        ]
        for username, email, password, first, last, qual, bio, dept_name in doclist:
            user = User(username=username, email=email, role='doctor')
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            deptt=deptmap.get(dept_name)
            if deptt:
                new_doc = Doctor(
                    user_id=user.id,
                    dept_id=deptt.id,
                    first_name=first,
                    last_name=last,
                    quals=qual,
                    bio=bio
                )
                db.session.add(new_doc)
                print(f"Added Dr. {first} {last} to {dept_name}")
            else:
                print(f"Error: Could not find department {dept_name} for Dr. {last}")
        db.session.commit()



if __name__=="__main__":
    admin_create()
