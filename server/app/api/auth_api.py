from flask import Blueprint, request, jsonify
from ..services.auth_service import AuthService
import logging

logger = logging.getLogger(__name__)
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Регистрация пользователя"""
    data = request.get_json()
    
    required_fields = ['username', 'password']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Отсутствует поле: {field}'}), 400
    
    user, error = AuthService.register_user(
        username=data['username'],
        password=data['password'],
        full_name=data.get('full_name'),
        email=data.get('email'),
        role=data.get('role', 'user'),
        department_name=data.get('department')
    )
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'Пользователь зарегистрирован',
        'user_id': user.id
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    """Аутентификация пользователя"""
    data = request.get_json()
    
    if 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Необходимы username и password'}), 400
    
    result, error = AuthService.authenticate_user(data['username'], data['password'])
    
    if error:
        return jsonify({'error': error}), 401
    
    return jsonify(result), 200