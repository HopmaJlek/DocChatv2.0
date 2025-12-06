import sys
import os

# Добавляем путь к приложению
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app import create_app, db
from app.models.user import User
from app.models.department import Department

def init_database():
    """Инициализация базы данных"""
    app = create_app()
    
    with app.app_context():
        # Создаем таблицы
        db.create_all()
        print("Таблицы базы данных созданы")
        
        # Создаем тестовые данные (опционально)
        if not Department.query.first():
            # Создаем отделы
            dept1 = Department(name="IT отдел")
            dept2 = Department(name="Бухгалтерия")
            dept3 = Department(name="Отдел кадров")
            
            db.session.add(dept1)
            db.session.add(dept2)
            db.session.add(dept3)
            db.session.commit()
            print("Созданы тестовые отделы")
        
        if not User.query.first():
            # Создаем тестового администратора
            admin = User(
                username="admin",
                full_name="Администратор Системы",
                email="admin@company.com",
                role="admin"
            )
            admin.set_password("admin123")
            
            # Назначаем отдел
            it_dept = Department.query.filter_by(name="IT отдел").first()
            if it_dept:
                admin.department = it_dept
            
            db.session.add(admin)
            db.session.commit()
            print("Создан тестовый пользователь admin/admin123")

if __name__ == "__main__":
    init_database()