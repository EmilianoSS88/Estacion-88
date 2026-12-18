from flask import Blueprint, render_template, request, redirect, url_for
from modules.auth import login_required
from database import get_connection
from migrate_csv_to_sql import clean_value

inventary_bp = Blueprint('inventario', __name__)

# --- Inventary route --- #
@inventary_bp.route('/inventario')
@login_required
def inventary():

    search = request.args.get('busqueda', '')

    # Connection with database (sqlite3)
    connection = get_connection()
    db = connection.cursor()

    full_inventory = db.execute("""SELECT producto AS Producto, precio AS Precio, contenido AS Contenido, medida AS Medida, cantidad AS Cantidad, presentacion AS "Presentación", minimo AS Minimo
                    FROM productos ORDER BY Producto""").fetchall()

    if search:

        inventory = db.execute("""SELECT producto AS Producto, precio AS Precio, contenido AS Contenido, medida AS Medida, cantidad AS Cantidad, presentacion AS "Presentación",  minimo AS Minimo
                               FROM productos WHERE producto LIKE ? ORDER BY producto""", (f"%{search}%",)).fetchall()

    else:

        inventory = full_inventory

    connection.close()
    return render_template('inventario.html', inventario=inventory, inventario_completo=full_inventory, total_productos=len(inventory), palabra_buscada=search)

# --- New Supply route --- #
@inventary_bp.route('/nuevo_insumo', methods=['GET', 'POST'])
@login_required
def new_supply():

    if request.method == 'POST':

        product = request.form.get('producto', '')
        unit = request.form.get('medida', '')
        package = request.form.get('presentacion', '')
        price = request.form.get('precio', '')
        content = request.form.get('contenido', '')
        quantity = request.form.get('cantidad', '')
        minimum = request.form.get('minimo', '')

        # Convert to required format
        try:

            product = product.strip()
            unit = unit.strip()
            package = package.strip()
            price = float(price)
            content = float(content)
            quantity = float(quantity)
            minimum = float(minimum)

        except ValueError:

            return redirect(url_for('inventario.new_supply'))

        # Values are empty
        if not product or price < 0 or content <= 0 or quantity < 0 or minimum < 0:

            return redirect(url_for('inventario.new_supply'))

        connection = get_connection()
        db = connection.cursor()

        db.execute("""INSERT OR IGNORE INTO productos (producto, precio, contenido, medida, cantidad, presentacion, minimo) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)""", (product, price, content, unit, quantity, package, minimum))

        connection.commit()
        connection.close()

        return redirect(url_for('inventario.inventary'))

    # Method GET
    else:

        connection = get_connection()
        db = connection.cursor()

        product = db.execute("""SELECT producto AS Producto FROM productos ORDER BY producto""").fetchall()

        connection.close()

        return render_template('nuevo_insumo.html', inventario=product)

# --- Update inventary stock --- #
@inventary_bp.route('/editar_stock', methods=['POST'])
@login_required
def update_stock():

    original_product = request.form.get('producto_original', '')
    new_name = request.form.get('nuevo_nombre', '')
    new_content = request.form.get('nuevo_contenido', '')
    new_unit = request.form.get('nueva_medida', '')
    new_package = request.form.get('nueva_presentacion', '')
    new_price = request.form.get('nuevo_precio', '')
    new_quantity = request.form.get('nueva_cantidad', '')
    new_minimum = request.form.get('nuevo_minimo', '')

    try:

        original_product = original_product.strip()
        new_name = new_name.strip()
        new_content = float(new_content)
        new_unit = new_unit.strip()
        new_package = new_package.strip()
        new_price = clean_value(new_price)
        new_quantity = float(new_quantity)
        new_minimum = float(new_minimum)

    except ValueError:

        return redirect(url_for('inventario.inventary'))

    if not original_product or not new_name or new_content <= 0 or new_price < 0 or new_quantity < 0 or new_minimum < 0:

        return redirect(url_for('inventario.inventary'))

    connection = get_connection()
    db = connection.cursor()

    db.execute("""UPDATE productos SET producto = ?, precio = ?, contenido = ?, medida = ?, cantidad = ?, presentacion = ?, minimo = ? WHERE producto = ?""", 
              (new_name, new_price, new_content, new_unit, new_quantity, new_package, new_minimum, original_product))

    if new_name != original_product:

        db.execute("""UPDATE recetas SET insumo = ? WHERE insumo = ?""", (new_name, original_product))

    connection.commit()
    connection.close()

    return redirect(url_for('inventario.inventary'))

# --- Delete stock --- #
@inventary_bp.route('/eliminar_insumo', methods=['POST'])
@login_required
def eliminate_stock():

    eliminate_stock = (request.form.get('producto_eliminar', '')).strip()

    if not eliminate_stock:

        return redirect(url_for('inventario.inventary'))

    connection = get_connection()
    db = connection.cursor()

    db.execute("""DELETE FROM productos WHERE producto = ?""", (eliminate_stock,))

    connection.commit()
    connection.close()

    return redirect(url_for('inventario.inventary'))