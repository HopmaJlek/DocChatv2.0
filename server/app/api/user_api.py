from flask import Blueprint, request, jsonify
from ..services.user_service import UserService
import logging

logger = logging.getLogger(__name__)
user_bp = Blueprint('user', __name__)

@user_bp.route('', methods=['GET'])
def get_all_users():
    """Получить всех пользователей"""
    try:
        users, error = UserService.get_all_users()
        
        if error:
            return jsonify({'error': error}), 500
        
        return jsonify({'users': [user.to_dict() for user in users]}), 200
    except Exception as e:
        logger.error(f"Get all users error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Получить пользователя по ID"""
    try:
        user, error = UserService.get_user_by_id(user_id)
        
        if error:
            return jsonify({'error': error}), 404
        
        return jsonify({'user': user.to_dict()}), 200
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@user_bp.route('/<int:user_id>/profile', methods=['PUT'])
def update_user_profile(user_id):
    """Обновить профиль пользователя"""
    try:
        data = request.get_json()
        
        updated_user, error = UserService.update_user_profile(user_id, data)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({'user': updated_user.to_dict()}), 200
    except Exception as e:
        logger.error(f"Update user profile error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@user_bp.route('/online', methods=['GET'])
def get_online_users():
    """Получить список онлайн пользователей"""
    try:
        online_users = UserService.get_online_users()
        return jsonify({'online_users': online_users}), 200
    except Exception as e:
        logger.error(f"Get online users error: {str(e)}")
        return jsonify({'error': str(e)}), 500