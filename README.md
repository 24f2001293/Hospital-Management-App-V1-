# Hospital-Management-App-V1-
Hospital Management App 

This repository consists the code for a Hospital Management app created using Flask and Flask-SQLAlchemy along with Jinja's rendering engine.

It has the following features
- Seperate Dashboards for Admin, Patient and Doctor
- Admin can add, update, and delete doctor profiles ;
  -  View and manage appointments
  -  Search for patient and doctors by name
- Doctor can log in to his dashboard
  - View assigned appointments 
  - Mark an appointment as Completed or Cancelled
  - Can view patient history
  
- Patient can register themselves on the portal
  - Can search for doctors by name or speciality
  - Can book, cancel appointments
  - Can view appointment history and treatment details

- Flask-Login and Flask-Security for secure Login  ; Role Based Access Control
- Multiple appointments cannot be booked at same time ; i.e race conditions cannot occur
- Styling done using BootStrap
