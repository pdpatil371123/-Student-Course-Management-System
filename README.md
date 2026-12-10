# Student and Course Management System

## 1. Project Overview

The Student and Course Management System is a Python Flask-based backend application that manages student records and their associated courses.

It provides secure login for Admin and Student users. Admins can manage courses and student records, while students can view only their own profile and course details.

## 2. Features

### Authentication and Authorization
- Admin and Student login.
- JWT-based authentication.
- Secure password hashing.
- Role-based access control.

### Course Management
- Add new courses.
- View all courses.
- Update course details.
- Delete courses.
- Prevent deletion of courses assigned to students.

### Student Management
- Register new students with course assignment.
- View all students with course details.
- Search students by name, email or ID.
- Filter students by course.
- View students belonging to a particular course.
- Update student details and course assignment.
- Delete student records.
- Automatically delete the associated login account when a student is deleted.

### Student Profile
- Students can view their own profile.
- Students cannot access or modify other students' records.

### Additional Features
- Database transactions and rollback.
- Input validation.
- Foreign key constraints.
- Database connection health check.

## 3. Technologies Used

- Python
- Flask
- MySQL
- MySQL Connector
- Flask-JWT-Extended
- Werkzeug
- Python-dotenv
- Flask-CORS
- PowerShell for API testing

## 4. Project Structure

```text
Student_Course_Management/
│
├── database/
│   ├── schema.sql
│   └── insert_sample_data.sql
│
├── templates/
├── static/
├── screenshots/
│
├── app.py
├── config.py
├── auth.py
├── courses.py
├── students.py
├── create_admin.py
│
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## 5. Database Setup

1. Open MySQL Workbench.
2. Open and execute `database/schema.sql`.
3. Open and execute `database/insert_sample_data.sql`.

The database name is:

`student_course_db`

The database contains three tables:

- `courses` – Stores course information.
- `students` – Stores student information and course associations.
- `users` – Stores login credentials and user roles.

## 6. Environment Configuration

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DB_HOST=127.0.0.1
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=student_course_db
DB_PORT=3306
JWT_SECRET_KEY=your_secret_key
```

Replace the example values with your own local database credentials and a secure JWT secret key.

**Important:** Never upload the `.env` file or share database passwords and secret keys publicly.

## 7. Installation

Open the project folder in VS Code.

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required packages:

```powershell
pip install -r requirements.txt
```

## 8. Create Admin Account

Run:

```powershell
python create_admin.py
```

Enter the Admin email and password when prompted.

The password is stored securely as a hash in the database.

## 9. Run the Application

Start the Flask server:

```powershell
python app.py
```

The application runs at:

`http://127.0.0.1:5000`

Check whether the API is running:

`http://127.0.0.1:5000/`

Check the database connection:

`http://127.0.0.1:5000/api/health`

## 10. API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Login for Admin and Student |
| GET | `/api/auth/me` | Get logged-in user details |

### Course Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/courses` | Retrieve all courses |
| POST | `/api/courses` | Add a course |
| PUT | `/api/courses/{course_id}` | Update a course |
| DELETE | `/api/courses/{course_id}` | Delete a course |

### Student Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/students` | Add a student |
| GET | `/api/students` | Retrieve all students |
| GET | `/api/students?course_id=2` | Filter students by course |
| GET | `/api/courses/{course_id}/students` | Retrieve students in a course |
| GET | `/api/students/{student_id}` | Retrieve a student by ID |
| PUT | `/api/students/{student_id}` | Update student details |
| DELETE | `/api/students/{student_id}` | Delete a student |
| GET | `/api/students/my-profile` | View logged-in student's profile |
| GET | `/api/students/search?q=Rahul` | Search students |

**Note:** Protected endpoints require a valid JWT access token in the Authorization header.

Format:

```text
Authorization: Bearer <access_token>
```

## 11. User Roles

### Admin
- Can manage courses.
- Can add, view, search, update and delete students.
- Can view student information and course details.

### Student
- Can log in securely.
- Can view their own profile and course information.
- Cannot access administrative operations.
- Cannot view, add, update or delete other students.

## 12. Testing

The application was tested using PowerShell and Flask API endpoints.

The following operations were verified:

- Admin and Student login.
- Course creation, retrieval, updating and deletion.
- Student registration with course assignment.
- Retrieval of student details with course information.
- Student search and course filtering.
- Student profile retrieval.
- Student record updating and deletion.
- Invalid access restrictions for Student users.
- Database connection and API health check.

## 13. Security and Data Integrity

- Passwords are stored using secure password hashing.
- JWT tokens are used for authentication.
- Role-based authorization protects administrative endpoints.
- Parameterized SQL queries help prevent SQL injection.
- Foreign keys maintain relationships between students and courses.
- Database transactions and rollback help maintain data consistency.
- Course deletion is restricted when students are assigned to that course.

## 14. Conclusion

The Student and Course Management System provides a secure and organized way to manage student and course information. It uses Flask for backend development and MySQL for database management, with JWT authentication and role-based access control to protect student records.