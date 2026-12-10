
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from werkzeug.security import check_password_hash

from config import get_db_connection


# Create authentication blueprint
auth_bp = Blueprint("auth", __name__)


# API: Login for Admin and Student
@auth_bp.route("/api/auth/login", methods=["POST"])
def login():

    data = request.get_json()

    # Check whether email and password are provided
    if not data or not data.get("email") or not data.get("password"):
        return jsonify({
            "message": "Email and password are required."
        }), 400

    email = data["email"].strip()
    password = data["password"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Find the user using email
        query = """
            SELECT user_id, email, password_hash, role, student_id
            FROM users
            WHERE email = %s
        """

        cursor.execute(query, (email,))
        user = cursor.fetchone()

        # Check whether the user exists
        if not user:
            return jsonify({
                "message": "Invalid email or password."
            }), 401

        # Verify the entered password
        if not check_password_hash(user["password_hash"], password):
            return jsonify({
                "message": "Invalid email or password."
            }), 401

        # Create JWT access token
        access_token = create_access_token(
            identity=str(user["user_id"]),
            additional_claims={
                "role": user["role"],
                "student_id": user["student_id"]
            }
        )

        return jsonify({
            "message": "Login successful.",
            "access_token": access_token,
            "role": user["role"],
            "user_id": user["user_id"]
        }), 200

    except Exception as error:
        return jsonify({
            "message": "Login failed.",
            "error": str(error)
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# API: Get details of the logged-in user
@auth_bp.route("/api/auth/me", methods=["GET"])
@jwt_required()
def get_logged_in_user():

    user_id = get_jwt_identity()
    claims = get_jwt()

    return jsonify({
        "message": "User details retrieved successfully.",
        "user_id": user_id,
        "role": claims["role"],
        "student_id": claims["student_id"]
    }), 200
