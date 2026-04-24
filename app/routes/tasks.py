from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from flask import Blueprint
from app import db
from app.models import Task, User

tasks = Blueprint('tasks', __name__)

@tasks.route('/tasks')
@login_required
def list():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    
    query = Task.query
    if not current_user.is_admin():
        query = query.filter_by(user_id=current_user.id)
    
    if search:
        query = query.filter(
            Task.title.contains(search) | Task.description.contains(search)
        )
    
    if status:
        query = query.filter_by(status=status)
    
    if priority:
        query = query.filter_by(priority=priority)
    
    tasks_paginated = query.order_by(Task.created_at.desc()).paginate(
        page=page, per_page=per_page
    )
    
    return render_template('tasks/list.html', 
                          tasks=tasks_paginated,
                          search=search,
                          status=status,
                          priority=priority)

@tasks.route('/tasks/<int:task_id>')
@login_required
def detail(task_id):
    task = Task.query.get_or_404(task_id)
    
    if not current_user.is_admin() and task.user_id != current_user.id:
        flash('您没有权限查看此任务', 'danger')
        return redirect(url_for('tasks.list'))
    
    return render_template('tasks/detail.html', task=task)

@tasks.route('/tasks/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        priority = request.form.get('priority', 'medium')
        status = request.form.get('status', 'pending')
        deadline_str = request.form.get('deadline')
        
        deadline = None
        if deadline_str:
            try:
                deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误', 'danger')
                return redirect(url_for('tasks.create'))
        
        task = Task(
            title=title,
            description=description,
            priority=priority,
            status=status,
            deadline=deadline,
            user_id=current_user.id
        )
        
        db.session.add(task)
        db.session.commit()
        
        flash('任务创建成功', 'success')
        return redirect(url_for('tasks.detail', task_id=task.id))
    
    return render_template('tasks/form.html', task=None)

@tasks.route('/tasks/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    task = Task.query.get_or_404(task_id)
    
    if not current_user.is_admin() and task.user_id != current_user.id:
        flash('您没有权限编辑此任务', 'danger')
        return redirect(url_for('tasks.list'))
    
    if request.method == 'POST':
        task.title = request.form.get('title')
        task.description = request.form.get('description')
        task.priority = request.form.get('priority', 'medium')
        task.status = request.form.get('status', 'pending')
        
        deadline_str = request.form.get('deadline')
        if deadline_str:
            try:
                task.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
            except ValueError:
                flash('日期格式错误', 'danger')
                return redirect(url_for('tasks.edit', task_id=task.id))
        else:
            task.deadline = None
        
        db.session.commit()
        
        flash('任务更新成功', 'success')
        return redirect(url_for('tasks.detail', task_id=task.id))
    
    return render_template('tasks/form.html', task=task)

@tasks.route('/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    task = Task.query.get_or_404(task_id)
    
    if not current_user.is_admin() and task.user_id != current_user.id:
        flash('您没有权限删除此任务', 'danger')
        return redirect(url_for('tasks.list'))
    
    db.session.delete(task)
    db.session.commit()
    
    flash('任务删除成功', 'success')
    return redirect(url_for('tasks.list'))

@tasks.route('/tasks/<int:task_id>/status/<new_status>')
@login_required
def update_status(task_id, new_status):
    task = Task.query.get_or_404(task_id)
    
    if not current_user.is_admin() and task.user_id != current_user.id:
        flash('您没有权限修改此任务', 'danger')
        return redirect(url_for('tasks.list'))
    
    if new_status in ['pending', 'in_progress', 'completed']:
        task.status = new_status
        db.session.commit()
        flash('任务状态已更新', 'success')
    else:
        flash('无效的状态', 'danger')
    
    return redirect(request.referrer or url_for('tasks.list'))
