from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from marshmallow import Schema, fields, ValidationError, validate
from app.models import db, User, UserPreferences
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('auth', __name__)

class RegisterSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8))
    username = fields.Str(required=False)

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)

@bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    schema = RegisterSchema()
    
    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Check if user already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    # Check username if provided
    if data.get('username') and User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    
    # Create new user
    user = User(
        email=data['email'],
        username=data.get('username')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # Create default preferences
    preferences = UserPreferences(user_id=user.id)
    db.session.add(preferences)
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'token': access_token,
        'user': user.to_dict()
    }), 201

@bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    schema = LoginSchema()
    
    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Find user by email
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403
    
    # Update last login
    user.last_login_at = datetime.utcnow()
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=str(user.id))
    
    return jsonify({
        'token': access_token,
        'user': user.to_dict()
    }), 200

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user info"""
    user_id = int(get_jwt_identity())
    user = User.query.get_or_404(user_id)
    
    return jsonify({
        'user': user.to_dict()
    }), 200

@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (placeholder for JWT blacklist in future)"""
    # In a production app, you'd implement JWT blacklisting here
    return jsonify({'message': 'Logged out successfully'}), 200


class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    token = fields.Str(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8))


@bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """
    Request a password reset.
    Generates a reset token and logs it (in dev) or sends email (in prod).
    Always returns success to prevent email enumeration.
    """
    schema = ForgotPasswordSchema()

    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400

    user = User.query.filter_by(email=data['email']).first()

    # Always return success to prevent email enumeration attacks
    # But only generate token if user exists
    if user:
        token = user.generate_reset_token(expires_hours=1)
        db.session.commit()

        # In development, log the reset link
        # In production, this would send an email
        reset_url = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={token}"
        logger.info(f"Password reset requested for {data['email']}")
        logger.info(f"Reset URL: {reset_url}")

        # For development: also return the token in response if in testing mode
        if current_app.config.get('TESTING'):
            return jsonify({
                'message': 'If an account with that email exists, a reset link has been sent.',
                'debug_token': token  # Only in testing mode
            }), 200

    return jsonify({
        'message': 'If an account with that email exists, a reset link has been sent.'
    }), 200


@bp.route('/reset-password', methods=['POST'])
def reset_password():
    """
    Reset password using the reset token.
    Validates token and updates password.
    """
    schema = ResetPasswordSchema()

    try:
        data = schema.load(request.json)
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400

    # Find user with this reset token
    user = User.query.filter_by(reset_token=data['token']).first()

    if not user:
        return jsonify({'error': 'Invalid or expired reset token'}), 400

    if not user.verify_reset_token(data['token']):
        return jsonify({'error': 'Invalid or expired reset token'}), 400

    # Update password and clear reset token
    user.set_password(data['password'])
    user.clear_reset_token()
    db.session.commit()

    logger.info(f"Password reset successful for user {user.email}")

    return jsonify({
        'message': 'Password has been reset successfully. You can now log in.'
    }), 200


@bp.route('/validate-reset-token', methods=['POST'])
def validate_reset_token():
    """
    Validate a password reset token without using it.
    Used by frontend to check if token is valid before showing reset form.
    """
    token = request.json.get('token')

    if not token:
        return jsonify({'error': 'Token is required'}), 400

    user = User.query.filter_by(reset_token=token).first()

    if not user or not user.verify_reset_token(token):
        return jsonify({
            'valid': False,
            'error': 'Invalid or expired reset token'
        }), 400

    return jsonify({
        'valid': True,
        'email': user.email  # Show email so user knows which account
    }), 200