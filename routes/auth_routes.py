from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database.db import db
from database.models import User
from utils.helpers import parse_payload


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/signup")
@auth_bp.post("/auth/signup")
def signup():
    """Create a new user record for demo login and role-based flows."""

    payload = parse_payload(request, required_fields=["full_name", "email", "password", "role"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    existing_user = User.query.filter_by(email=payload["data"]["email"]).first()
    if existing_user:
        return jsonify({"success": False, "message": "Email is already registered."}), 409

    user = User(
        full_name=payload["data"]["full_name"],
        email=payload["data"]["email"],
        password=generate_password_hash(payload["data"]["password"]),
        role=payload["data"]["role"],
        phone=payload["data"].get("phone", ""),
        preferred_language=payload["data"].get("preferred_language", "en-IN"),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"success": True, "user": user.to_dict()}), 201


@auth_bp.post("/login")
@auth_bp.post("/auth/login")
def login():
    """Authenticate a user and return lightweight profile information."""

    payload = parse_payload(request, required_fields=["email", "password"])
    if payload["errors"]:
        return jsonify({"success": False, "errors": payload["errors"]}), 400

    user = User.query.filter_by(email=payload["data"]["email"]).first()

    if not user or not check_password_hash(user.password, payload["data"]["password"]):
        return jsonify({"success": False, "message": "Invalid credentials."}), 401

    return jsonify({"success": True, "user": user.to_dict()})
