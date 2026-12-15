from flask import Blueprint, render_template, request, redirect, url_for, session
from config import ADMIN_USER, ADMIN_PASSWORD
from functools import wraps

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""

    if request.method == 'POST':

        user = request.form.get('usuario')
        password = request.form.get('password')

        if user == ADMIN_USER and password == ADMIN_PASSWORD and ADMIN_USER and ADMIN_PASSWORD:
            # Save the current user session
            session['user'] = user
            return redirect('/')

        else:
            return render_template('login.html', error='Usuario o contraseña incorrectos ❌')

    # When tha page is charged in GET method
    else:
        return render_template('login.html', error=None)

def login_required(f):
    # Keep the actual name of the original function (f)
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if 'user' not in session:
            return redirect(url_for('auth.login'))

        return f(*args, **kwargs)

    return decorated_function

@auth_bp.route('/logout')
def logout():
    """Clear session and redirect to login"""

    # Eliminate the user of the current session
    session.pop('user', None)
    return redirect(url_for('auth.login'))