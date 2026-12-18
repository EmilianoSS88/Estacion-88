from flask import Flask, render_template
from config import SECRET_KEY
from database import get_connection, init_db
from modules.auth import auth_bp, login_required
from modules.inventario import inventary_bp

# --- Flask app --- #
app = Flask(__name__)
app.secret_key = SECRET_KEY

init_db()

# --- Register Blueprints in flask app --- #
app.register_blueprint(auth_bp)
app.register_blueprint(inventary_bp)

# --- Index route --- #
@app.route('/')
@login_required
def dashboard():
    connection = get_connection()
    db = connection.cursor()

    avaliable_dishes_db = db.execute("SELECT DISTINCT producto FROM recetas ORDER BY producto ASC").fetchall()
    customers_db = db.execute("SELECT nombre AS Nombre, puntos AS Puntos FROM clientes ORDER BY nombre").fetchall()

    avaliable_dishes = [row['producto'] for row in avaliable_dishes_db]
    customers = [dict(row) for row in customers_db]

    connection.close()

    return render_template('dashboard.html', platillos_disponibles=avaliable_dishes, clientes=customers)

if __name__ == '__main__':
    app.run(debug=True)