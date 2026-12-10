
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt

from mysql.connector import IntegrityError

from config import get_db_connection


# Create course blueprint
courses_bp = Blueprint("courses", __name__)


# Check whether the logged-in user is an Admin
def is_admin():

    user_role = get_jwt().get("role")

    return user_role == "admin"


# API 1: Get all courses
@courses_bp.route("/api/courses", methods=["GET"])
@jwt_required()
def get_all_courses():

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
                course_id,
                course_name,
                course_code,
                course_duration
            FROM courses
            ORDER BY course_id
        """

        cursor.execute(query)
        courses = cursor.fetchall()

        return jsonify({
            "message": "Courses retrieved successfully.",
            "courses": courses
        }), 200

    except Exception:
        return jsonify({
            "message": "Unable to retrieve courses."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 2: Add a new course
@courses_bp.route("/api/courses", methods=["POST"])
@jwt_required()
def add_course():

    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request data is required."
        }), 400

    course_name = data.get("course_name", "").strip()
    course_code = data.get("course_code", "").strip()
    course_duration = data.get("course_duration", "").strip()

    if not course_name or not course_code or not course_duration:
        return jsonify({
            "message": "Course name, code and duration are required."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO courses (
                course_name,
                course_code,
                course_duration
            )
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            query,
            (course_name, course_code, course_duration)
        )

        connection.commit()

        new_course_id = cursor.lastrowid

        return jsonify({
            "message": "Course added successfully.",
            "course_id": new_course_id
        }), 201

    except IntegrityError:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Course code already exists."
        }), 409

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to add course."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 3: Update an existing course
@courses_bp.route("/api/courses/<int:course_id>", methods=["PUT"])
@jwt_required()
def update_course(course_id):

    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request data is required."
        }), 400

    course_name = data.get("course_name", "").strip()
    course_code = data.get("course_code", "").strip()
    course_duration = data.get("course_duration", "").strip()

    if not course_name or not course_code or not course_duration:
        return jsonify({
            "message": "Course name, code and duration are required."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            UPDATE courses
            SET
                course_name = %s,
                course_code = %s,
                course_duration = %s
            WHERE course_id = %s
        """

        cursor.execute(
            query,
            (course_name, course_code, course_duration, course_id)
        )

        if cursor.rowcount == 0:
            connection.rollback()

            return jsonify({
                "message": "Course not found."
            }), 404

        connection.commit()

        return jsonify({
            "message": "Course updated successfully."
        }), 200

    except IntegrityError:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Course code already exists."
        }), 409

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to update course."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API 4: Delete a course
@courses_bp.route("/api/courses/<int:course_id>", methods=["DELETE"])
@jwt_required()
def delete_course(course_id):

    if not is_admin():
        return jsonify({
            "message": "Access denied. Admin permission required."
        }), 403

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            DELETE FROM courses
            WHERE course_id = %s
        """

        cursor.execute(query, (course_id,))

        if cursor.rowcount == 0:
            connection.rollback()

            return jsonify({
                "message": "Course not found."
            }), 404

        connection.commit()

        return jsonify({
            "message": "Course deleted successfully."
        }), 200

    except IntegrityError:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Cannot delete this course because students are assigned to it."
        }), 409

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Unable to delete course."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
