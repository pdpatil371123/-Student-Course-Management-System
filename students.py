
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from werkzeug.security import generate_password_hash
from mysql.connector import IntegrityError

from config import get_db_connection


# Create student blueprint
students_bp = Blueprint("students", __name__)


# Check whether the logged-in user is an Admin
def is_admin():

    return get_jwt().get("role") == "admin"


# API 1: Add a new student
@students_bp.route("/api/students", methods=["POST"])
@jwt_required()
def add_student():

    # Only Admin can add students
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "message": "Request data is required."
        }), 400

    student_name = data.get("student_name")
    email = data.get("email")
    phone = data.get("phone")
    course_id = data.get("course_id")
    password = data.get("password")

    # Validate required fields
    if not all([
        isinstance(student_name, str) and student_name.strip(),
        isinstance(email, str) and email.strip(),
        isinstance(password, str) and password
    ]) or course_id is None:
        return jsonify({
            "message": "Student name, email, course ID and password are required."
        }), 400

    student_name = student_name.strip()
    email = email.strip()
    
    if not isinstance(course_id, int) or isinstance(course_id, bool) or course_id <= 0:
        return jsonify({
            "message": "Please provide a valid course ID."
        }), 400

    if len(password) < 8:
        return jsonify({
            "message": "Password must contain at least 8 characters."
        }), 400

    if phone is not None and not isinstance(phone, str):
        return jsonify({
            "message": "Phone number must be text."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Check whether the selected course exists
        cursor.execute(
            "SELECT course_id FROM courses WHERE course_id = %s",
            (course_id,)
        )

        course = cursor.fetchone()

        if not course:
            return jsonify({
                "message": "Selected course does not exist."
            }), 404

        # Add student to the students table
        student_query = """
            INSERT INTO students (
                student_name,
                email,
                phone,
                course_id
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            student_query,
            (student_name, email, phone, course_id)
        )

        student_id = cursor.lastrowid

        # Create a secure password hash
        password_hash = generate_password_hash(password)

        # Automatically create the student's login account
        user_query = """
            INSERT INTO users (
                email,
                password_hash,
                role,
                student_id
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            user_query,
            (email, password_hash, "student", student_id)
        )

        # Save both records together
        connection.commit()

        return jsonify({
            "message": "Student added successfully.",
            "student_id": student_id,
            "email": email,
            "course_id": course_id
        }), 201

    except IntegrityError:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "This student email is already registered."
        }), 409

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to add student."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()



# API 2: Get all students with course details
@students_bp.route("/api/students", methods=["GET"])
@jwt_required()
def get_all_students():

    # Only Admin can view all students
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                students.student_id,
                students.student_name,
                students.email,
                students.phone,
                courses.course_id,
                courses.course_name,
                courses.course_code,
                courses.course_duration
            FROM students
            INNER JOIN courses
                ON students.course_id = courses.course_id
        """

        # Check whether a course filter is provided
        course_id = request.args.get("course_id", type=int)

        if course_id is not None:
            query += " WHERE courses.course_id = %s"

        query += " ORDER BY students.student_id"

        if course_id is not None:
            cursor.execute(query, (course_id,))
        else:
            cursor.execute(query)

        students = cursor.fetchall()

        return jsonify({
            "message": "Students retrieved successfully.",
            "total_students": len(students),
            "students": students
        }), 200

    except Exception as error:
        print("Error retrieving students:", error)

        return jsonify({
            "message": "Unable to retrieve students."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 3: Get students belonging to a particular course
@students_bp.route("/api/courses/<int:course_id>/students", methods=["GET"])
@jwt_required()
def get_students_by_course(course_id):

    # Only Admin can view students by course
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                students.student_id,
                students.student_name,
                students.email,
                students.phone,
                courses.course_id,
                courses.course_name,
                courses.course_code
            FROM students
            INNER JOIN courses
                ON students.course_id = courses.course_id
            WHERE courses.course_id = %s
            ORDER BY students.student_id
        """

        cursor.execute(query, (course_id,))
        students = cursor.fetchall()

        return jsonify({
            "message": "Students retrieved successfully.",
            "course_id": course_id,
            "total_students": len(students),
            "students": students
        }), 200

    except Exception:
        return jsonify({
            "message": "Unable to retrieve students."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 4: Get details of an individual student
@students_bp.route("/api/students/<int:student_id>", methods=["GET"])
@jwt_required()
def get_student_by_id(student_id):

    user_role = get_jwt().get("role")
    logged_in_student_id = get_jwt().get("student_id")

    # Students can view only their own details
    if user_role == "student" and logged_in_student_id != student_id:
        return jsonify({
            "message": "Access denied. You can view only your own details."
        }), 403

    # Only Admin and Student roles are allowed
    if user_role not in ["admin", "student"]:
        return jsonify({
            "message": "Access denied."
        }), 403

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                students.student_id,
                students.student_name,
                students.email,
                students.phone,
                courses.course_id,
                courses.course_name,
                courses.course_code,
                courses.course_duration
            FROM students
            INNER JOIN courses
                ON students.course_id = courses.course_id
            WHERE students.student_id = %s
        """

        cursor.execute(query, (student_id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({
                "message": "Student not found."
            }), 404

        return jsonify({
            "message": "Student details retrieved successfully.",
            "student": student
        }), 200

    except Exception:
        return jsonify({
            "message": "Unable to retrieve student details."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 5: Update student details
@students_bp.route("/api/students/<int:student_id>", methods=["PUT"])
@jwt_required()
def update_student(student_id):

    # Only Admin can update student details
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "message": "Request data is required."
        }), 400

    student_name = data.get("student_name")
    email = data.get("email")
    phone = data.get("phone")
    course_id = data.get("course_id")

    # Validate required fields
    if not isinstance(student_name, str) or not student_name.strip():
        return jsonify({
            "message": "Valid student name is required."
        }), 400

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "message": "Valid email is required."
        }), 400

    if not isinstance(course_id, int) or isinstance(course_id, bool) or course_id <= 0:
        return jsonify({
            "message": "Please provide a valid course ID."
        }), 400

    if phone is not None and not isinstance(phone, str):
        return jsonify({
            "message": "Phone number must be text."
        }), 400

    student_name = student_name.strip()
    email = email.strip()

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Check whether the student exists
        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = %s",
            (student_id,)
        )

        if not cursor.fetchone():
            return jsonify({
                "message": "Student not found."
            }), 404

        # Check whether the selected course exists
        cursor.execute(
            "SELECT course_id FROM courses WHERE course_id = %s",
            (course_id,)
        )

        if not cursor.fetchone():
            return jsonify({
                "message": "Selected course does not exist."
            }), 404

        # Update student details
        student_query = """
            UPDATE students
            SET
                student_name = %s,
                email = %s,
                phone = %s,
                course_id = %s
            WHERE student_id = %s
        """

        cursor.execute(
            student_query,
            (student_name, email, phone, course_id, student_id)
        )

        # Update the email in the student's login account
        user_query = """
            UPDATE users
            SET email = %s
            WHERE student_id = %s
        """

        cursor.execute(user_query, (email, student_id))

        # Save both updates together
        connection.commit()

        return jsonify({
            "message": "Student details updated successfully.",
            "student_id": student_id,
            "email": email,
            "course_id": course_id
        }), 200

    except IntegrityError:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "This email is already registered."
        }), 409

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to update student details."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 6: Delete a student
@students_bp.route("/api/students/<int:student_id>", methods=["DELETE"])
@jwt_required()
def delete_student(student_id):

    # Only Admin can delete students
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Delete the student record
        query = """
            DELETE FROM students
            WHERE student_id = %s
        """

        cursor.execute(query, (student_id,))

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Student not found."
            }), 404

        # The associated user account is deleted automatically
        connection.commit()

        return jsonify({
            "message": "Student deleted successfully.",
            "student_id": student_id
        }), 200

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to delete student."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 7: Get profile of the logged-in student
@students_bp.route("/api/students/my-profile", methods=["GET"])
@jwt_required()
def get_my_profile():

    claims = get_jwt()

    # Only Students can access this API
    if claims.get("role") != "student":
        return jsonify({
            "message": "This API is available only to students."
        }), 403

    student_id = claims.get("student_id")

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                students.student_id,
                students.student_name,
                students.email,
                students.phone,
                courses.course_id,
                courses.course_name,
                courses.course_code,
                courses.course_duration
            FROM students
            INNER JOIN courses
                ON students.course_id = courses.course_id
            WHERE students.student_id = %s
        """

        cursor.execute(query, (student_id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({
                "message": "Student profile not found."
            }), 404

        return jsonify({
            "message": "Your profile retrieved successfully.",
            "student": student
        }), 200

    except Exception:
        return jsonify({
            "message": "Unable to retrieve your profile."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 8: Search students by name, email or ID
@students_bp.route("/api/students/search", methods=["GET"])
@jwt_required()
def search_students():

    # Only Admin can search all students
    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    search_value = request.args.get("q", "").strip()

    if not search_value:
        return jsonify({
            "message": "Please provide a search value."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        search_pattern = f"%{search_value}%"

        query = """
            SELECT
                students.student_id,
                students.student_name,
                students.email,
                students.phone,
                courses.course_name,
                courses.course_code
            FROM students
            INNER JOIN courses
                ON students.course_id = courses.course_id
            WHERE
                students.student_name LIKE %s
                OR students.email LIKE %s
                OR CAST(students.student_id AS CHAR) LIKE %s
            ORDER BY students.student_id
        """

        cursor.execute(
            query,
            (search_pattern, search_pattern, search_pattern)
        )

        students = cursor.fetchall()

        return jsonify({
            "message": "Search completed successfully.",
            "total_results": len(students),
            "students": students
        }), 200

    except Exception:
        return jsonify({
            "message": "Unable to search students."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
