import re
from flask_app.config.mysqlconnection import connectToMySQL

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

class User:
    db = 'organitask'

    def __init__(self, data):
        self.id = data['id']
        self.first_name = data['first_name']
        self.last_name = data['last_name']
        self.email = data['email']
        self.password = data['password']

    @classmethod
    def save(cls, data):
        query = """INSERT INTO users (first_name, last_name, email, password)
                   VALUES (%(first_name)s, %(last_name)s, %(email)s, %(password)s);"""
        return connectToMySQL(cls.db).query_db(query, data)

    @classmethod
    def get_by_email(cls, data):
        query = "SELECT * FROM users WHERE email = %(email)s;"
        results = connectToMySQL(cls.db).query_db(query, data)
        if not results:
            return False
        return cls(results[0])

    @classmethod
    def get_by_id(cls, data):
        query = "SELECT * FROM users WHERE id = %(id)s;"
        results = connectToMySQL(cls.db).query_db(query, data)
        return cls(results[0])

    @staticmethod
    def validate_registration(data):
        errors = []
        if len(data['first_name']) < 2:
            errors.append("Nombre debe tener al menos 2 caracteres")
        if len(data['last_name']) < 2:
            errors.append("Apellido debe tener al menos 2 caracteres")
        if not EMAIL_REGEX.match(data['email']):
            errors.append("Email inválido")
        elif User.get_by_email(data):
            errors.append("Este email ya está registrado")
        if len(data['password']) < 8:
            errors.append("Contraseña debe tener al menos 8 caracteres")
        if data['password'] != data['confirm_password']:
            errors.append("Las contraseñas no coinciden")
        return errors

    @staticmethod
    def validate_login(data):
        errors = []
        user = User.get_by_email(data)
        if not user:
            errors.append("Email no registrado")
        return errors, user