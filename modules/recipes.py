from modules.auth import login_required
from database import get_connection
from utils.helpers import calculate_sale_price
from flask import Blueprint, render_template, request, redirect, url_for

recipes_bp = Blueprint('recetas', __name__)

@recipes_bp.route('/recetas')
@login_required
def recipes():
    """Bring in one consult all the rows of receipes in database"""

    connection = get_connection()
    db = connection.cursor()

    recipes = db.execute("""SELECT recetas.producto, recetas.insumo, recetas.cantidad_utilizar, recetas.margen, productos.precio, productos.contenido, productos.medida
                        FROM recetas LEFT JOIN productos ON LOWER(TRIM(recetas.insumo)) = LOWER(TRIM(productos.producto)) ORDER BY recetas.producto""").fetchall()

    recipes_dict = {}
    for row in recipes:

        dish = row['producto']
        
        if dish not in recipes_dict:

            recipes_dict[dish] = {'insumos': [], 'costo_total':0.0, 'margen':row['margen']}

        price = row['precio']
        content = row['contenido']
        required_quantity = row['cantidad_utilizar']

        if price is not None and content is not None and content > 0:

            ingredient_cost = (price / content) * required_quantity

        else:

            ingredient_cost = 0.0

        recipes_dict[dish]['insumos'].append({'Insumo':row['insumo'], 'Cantidad':required_quantity, 'Medida': row['medida'] or '', 'Costo_str':f"${ingredient_cost:.2f}"})
        recipes_dict[dish]['costo_total'] += ingredient_cost

    print(recipes_dict.values)
    return "OK"