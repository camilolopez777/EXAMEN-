from datetime import date
from flask import render_template, redirect, request, session, flash
from flask_app import app
from flask_app.models.task import Task
from flask_app.models.user import User

def logged_in():
    return 'user_id' in session

@app.route('/dashboard')
def dashboard():
    if not logged_in():
        return redirect('/')

    user = User.get_by_id({'id': session['user_id']})
    all_tasks = Task.get_all_by_user({'user_id': session['user_id']})

    pending = []
    completed = []
    for one_task in all_tasks:
        if one_task.completed_at == None:
            pending.append(one_task)
        else:
            completed.append(one_task)

    return render_template('dashboard.html', user=user, tasks=pending, completed=completed)

@app.route('/nueva', methods=['GET'])
def new_task():
    if not logged_in():
        return redirect('/')
    return render_template('new_task.html')

@app.route('/nueva', methods=['POST'])
def create_task():
    if not logged_in():
        return redirect('/')
    errors = Task.validate_task(request.form)
    if errors:
        for e in errors:
            flash(e, 'task')
        return redirect('/nueva')

    data = {
        'title': request.form['title'],
        'description': request.form['description'],
        'due_date': request.form['due_date'],
        'user_id': session['user_id']
    }
    Task.save(data)
    return redirect('/dashboard')

@app.route('/ver/<int:id>')
def view_task(id):
    if not logged_in():
        return redirect('/')
    task = Task.get_one({'id': id})
    if not task or task.user_id != session['user_id']:
        return redirect('/dashboard')
    return render_template('view_task.html', task=task)

@app.route('/editar/<int:id>', methods=['GET'])
def edit_task(id):
    if not logged_in():
        return redirect('/')
    task = Task.get_one({'id': id})
    if not task or task.user_id != session['user_id']:
        return redirect('/dashboard')
    return render_template('edit_task.html', task=task)

@app.route('/editar/<int:id>', methods=['POST'])
def update_task(id):
    if not logged_in():
        return redirect('/')
    errors = Task.validate_task(request.form)
    if errors:
        for e in errors:
            flash(e, 'task')
        return redirect(f'/editar/{id}')

    data = {
        'id': id,
        'title': request.form['title'],
        'description': request.form['description'],
        'due_date': request.form['due_date'],
        'user_id': session['user_id']
    }
    Task.update(data)
    return redirect('/dashboard')

@app.route('/borrar/<int:id>', methods=['POST'])
def delete_task(id):
    if not logged_in():
        return redirect('/')
    Task.delete({'id': id, 'user_id': session['user_id']})
    return redirect('/dashboard')

@app.route('/completar/<int:id>', methods=['POST'])
def complete_task(id):
    if not logged_in():
        return redirect('/')
    Task.mark_completed({'id': id, 'user_id': session['user_id'], 'completed_at': date.today()})
    return redirect('/dashboard')