
import os

from datetime import timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

from config import get_db_connection
from auth import auth_bp
from courses import courses_bp
from students import students_bp


# Load environment variables
load_dotenv()


# Create Flask application
app = Flask(__name__)


# Configure JWT authentication
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)


# Initialize application extensions
CORS(app)
jwt = JWTManager(app)


# Register authentication routes
app.register_blueprint(auth_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(students_bp)


# Home route
@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Student and Course Management System API is running!"
    })


# Database health-check route
@app.route("/api/health", methods=["GET"])
def database_health():

    connection = None

    try:
        connection = get_db_connection()

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        database_name = cursor.fetchone()[0]

        cursor.close()

        return jsonify({
            "status": "success",
            "message": "Database connected successfully!",
            "database": database_name
        }), 200

    except Exception as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 500

    finally:
        if connection and connection.is_connected():
            connection.close()


# Run Flask application
if __name__ == "__main__":
    app.run(debug=True)
