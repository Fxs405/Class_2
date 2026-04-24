from flask import redirect, url_for
from flask_login import current_user
from flask import Blueprint

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('tasks.list'))
    return redirect(url_for('auth.login'))
    