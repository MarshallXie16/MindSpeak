"""
Tests for authentication endpoints
"""
import pytest
from app.models import User


class TestRegistration:
    """Test user registration"""

    def test_register_success(self, client, db_session):
        """Test successful user registration"""
        response = client.post('/api/auth/register', json={
            'email': 'newuser@example.com',
            'password': 'password123',
            'username': 'newuser'
        })

        assert response.status_code == 201
        assert 'token' in response.json
        assert 'user' in response.json
        assert response.json['user']['email'] == 'newuser@example.com'
        assert response.json['user']['username'] == 'newuser'

        # Verify user created in database
        user = User.query.filter_by(email='newuser@example.com').first()
        assert user is not None
        assert user.username == 'newuser'

    def test_register_duplicate_email(self, client, test_user):
        """Test registration with existing email"""
        response = client.post('/api/auth/register', json={
            'email': 'test@example.com',  # Already exists
            'password': 'password123',
            'username': 'different'
        })

        assert response.status_code == 409
        assert 'error' in response.json

    def test_register_invalid_email(self, client):
        """Test registration with invalid email"""
        response = client.post('/api/auth/register', json={
            'email': 'not-an-email',
            'password': 'password123'
        })

        assert response.status_code == 400

    def test_register_short_password(self, client):
        """Test registration with password too short"""
        response = client.post('/api/auth/register', json={
            'email': 'test@example.com',
            'password': 'short'
        })

        assert response.status_code == 400


class TestLogin:
    """Test user login"""

    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'password123'
        })

        assert response.status_code == 200
        assert 'token' in response.json
        assert 'user' in response.json
        assert response.json['user']['email'] == 'test@example.com'

    def test_login_wrong_password(self, client, test_user):
        """Test login with wrong password"""
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'wrongpassword'
        })

        assert response.status_code == 401
        assert 'error' in response.json

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent email"""
        response = client.post('/api/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'password123'
        })

        assert response.status_code == 401


class TestAuthenticatedEndpoints:
    """Test JWT-protected endpoints"""

    def test_get_current_user(self, client, test_user, auth_headers):
        """Test getting current user info"""
        response = client.get('/api/auth/me', headers=auth_headers)

        assert response.status_code == 200
        assert 'user' in response.json
        assert response.json['user']['email'] == 'test@example.com'

    def test_get_current_user_no_token(self, client):
        """Test accessing protected endpoint without token"""
        response = client.get('/api/auth/me')

        assert response.status_code == 401

    def test_get_current_user_invalid_token(self, client):
        """Test accessing protected endpoint with invalid token"""
        headers = {
            'Authorization': 'Bearer invalid-token-here'
        }
        response = client.get('/api/auth/me', headers=headers)

        assert response.status_code in [401, 422]  # 422 for malformed JWT


class TestPasswordReset:
    """Test password reset flow"""

    def test_forgot_password_existing_user(self, client, test_user):
        """Test forgot password with existing user"""
        response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })

        assert response.status_code == 200
        assert 'message' in response.json
        # In testing mode, we get the token back
        assert 'debug_token' in response.json

        # Verify token was set on user
        user = User.query.filter_by(email='test@example.com').first()
        assert user.reset_token is not None
        assert user.reset_token_expires is not None

    def test_forgot_password_nonexistent_user(self, client, db_session):
        """Test forgot password with non-existent user (should still return success)"""
        response = client.post('/api/auth/forgot-password', json={
            'email': 'nonexistent@example.com'
        })

        # Should return success to prevent email enumeration
        assert response.status_code == 200
        assert 'message' in response.json
        # No debug_token for non-existent users
        assert 'debug_token' not in response.json

    def test_forgot_password_invalid_email(self, client):
        """Test forgot password with invalid email format"""
        response = client.post('/api/auth/forgot-password', json={
            'email': 'not-an-email'
        })

        assert response.status_code == 400

    def test_reset_password_success(self, client, test_user, db_session):
        """Test successful password reset"""
        # First, request a reset token
        forgot_response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })
        token = forgot_response.json['debug_token']

        # Now reset the password
        response = client.post('/api/auth/reset-password', json={
            'token': token,
            'password': 'newpassword123'
        })

        assert response.status_code == 200
        assert 'message' in response.json

        # Verify token was cleared
        user = User.query.filter_by(email='test@example.com').first()
        assert user.reset_token is None
        assert user.reset_token_expires is None

        # Verify new password works
        login_response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'newpassword123'
        })
        assert login_response.status_code == 200

    def test_reset_password_invalid_token(self, client, db_session):
        """Test password reset with invalid token"""
        response = client.post('/api/auth/reset-password', json={
            'token': 'invalid-token',
            'password': 'newpassword123'
        })

        assert response.status_code == 400
        assert 'error' in response.json

    def test_reset_password_short_password(self, client, db_session, test_user):
        """Test password reset with password too short"""
        # Get a valid token first
        forgot_response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })
        assert 'debug_token' in forgot_response.json, f"Expected debug_token in response: {forgot_response.json}"
        token = forgot_response.json['debug_token']

        # Try to reset with short password - should fail validation
        response = client.post('/api/auth/reset-password', json={
            'token': token,
            'password': 'short'
        })

        # Marshmallow schema validates password >= 8 chars
        assert response.status_code == 400

    def test_reset_password_token_used_once(self, client, test_user, db_session):
        """Test that reset token can only be used once"""
        # Get a reset token
        forgot_response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })
        token = forgot_response.json['debug_token']

        # Use the token
        first_reset = client.post('/api/auth/reset-password', json={
            'token': token,
            'password': 'newpassword123'
        })
        assert first_reset.status_code == 200

        # Try to use the same token again
        second_reset = client.post('/api/auth/reset-password', json={
            'token': token,
            'password': 'anotherpassword123'
        })
        assert second_reset.status_code == 400

    def test_validate_reset_token_valid(self, client, test_user, db_session):
        """Test validating a valid reset token"""
        # Get a reset token
        forgot_response = client.post('/api/auth/forgot-password', json={
            'email': 'test@example.com'
        })
        token = forgot_response.json['debug_token']

        # Validate the token
        response = client.post('/api/auth/validate-reset-token', json={
            'token': token
        })

        assert response.status_code == 200
        assert response.json['valid'] is True
        assert response.json['email'] == 'test@example.com'

    def test_validate_reset_token_invalid(self, client, db_session):
        """Test validating an invalid reset token"""
        response = client.post('/api/auth/validate-reset-token', json={
            'token': 'invalid-token'
        })

        assert response.status_code == 400
        assert response.json['valid'] is False
