from datetime import date
from flask_app.config.mysqlconnection import connectToMySQL

class Task:
    db = 'organitask'

    def __init__(self, data):
        self.id = data['id']
        self.title = data['title']
        self.description = data['description']
        self.due_date = data['due_date']
        self.completed_at = data['completed_at']
        self.user_id = data['user_id']

    @classmethod
    def save(cls, data):
        query = """INSERT INTO tasks (title, description, due_date, user_id)
                   VALUES (%(title)s, %(description)s, %(due_date)s, %(user_id)s);"""
        return connectToMySQL(cls.db).query_db(query, data)

    @classmethod
    def get_all_by_user(cls, data):
        query = "SELECT * FROM tasks WHERE user_id = %(user_id)s ORDER BY due_date ASC;"
        results = connectToMySQL(cls.db).query_db(query, data)
        all_tasks = []
        for row in results:
            all_tasks.append(cls(row))
        return all_tasks

    @classmethod
    def get_one(cls, data):
        query = "SELECT * FROM tasks WHERE id = %(id)s;"
        results = connectToMySQL(cls.db).query_db(query, data)
        if not results:
            return False
        return cls(results[0])

    @classmethod
    def update(cls, data):
        query = """UPDATE tasks SET title=%(title)s, description=%(description)s, due_date=%(due_date)s
                   WHERE id = %(id)s AND user_id = %(user_id)s;"""
        return connectToMySQL(cls.db).query_db(query, data)

    @classmethod
    def delete(cls, data):
        query = "DELETE FROM tasks WHERE id = %(id)s AND user_id = %(user_id)s;"
        return connectToMySQL(cls.db).query_db(query, data)

    @classmethod
    def mark_completed(cls, data):
        query = """UPDATE tasks SET completed_at = %(completed_at)s
                   WHERE id = %(id)s AND user_id = %(user_id)s;"""
        return connectToMySQL(cls.db).query_db(query, data)

    @staticmethod
    def validate_task(data):
        errors = []

        if not data['title'].strip():
            errors.append("El nombre de la tarea no puede estar vacío")

        if not data['description'].strip():
            errors.append("La descripción no puede estar vacía")

        if not data['due_date']:
            errors.append("La fecha de entrega no puede estar vacía")
        else:
            partes_fecha = data['due_date'].split('-')
            anio = int(partes_fecha[0])
            mes = int(partes_fecha[1])
            dia = int(partes_fecha[2])
            fecha_ingresada = date(anio, mes, dia)

            if fecha_ingresada < date.today():
                errors.append("La fecha no puede estar en el pasado")

        return errors