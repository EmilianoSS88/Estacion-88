import os
import csv
from config import BASE_DIR
from database import get_connection, init_db

def clean_value(value: str | None, default: float = 0.0) -> float:
    """Clean a value and return it only in float without any other char"""

    # Return the default value if the argument value is empty
    if value is None:
        return default

    value = str(value)
    
    # Clean the value of the extra chars
    value = value.replace(' ', '').replace('$', '').replace(',', '').replace('%','')

    try:
        value = float(value)
    except ValueError:
        return default
    
    return value

def migrate_all():
    """Migrate the .csv files to the database SQLite3"""

    # Charge the tables for the database
    init_db()

    # Keep the connection and cursor open
    connection = get_connection()
    db = connection.cursor()

    # Declare the path of .csv files
    inventary = os.path.join(BASE_DIR, 'inventario.csv')
    recipes = os.path.join(BASE_DIR, 'recetas.csv')
    subscriptions = os.path.join(BASE_DIR, 'suscripciones.csv')
    sells = os.path.join(BASE_DIR, 'ventas.csv')
    box = os.path.join(BASE_DIR, 'caja.csv')
    bills = os.path.join(BASE_DIR, 'gastos.csv')

    # --- Migrate inventary.csv --- #
    if os.path.exists(inventary):

        with open(inventary, mode='r', encoding='utf-8-sig') as inventary_file:

            inventary_read = csv.DictReader(inventary_file)

            for product in inventary_read:

                # Clean spaces on product name 
                product_name = product['Producto'].strip()

                if not product_name:
                    continue

                db.execute("""INSERT OR IGNORE INTO productos 
                          (producto, precio, contenido, medida, cantidad, presentacion, minimo)
                          VALUES (?, ?, ?, ?, ?, ?, ?)""", (product_name, clean_value(product['Precio']), clean_value(product['Contenido']), product['Medida'].strip(), clean_value(product['Cantidad']), product['Presentación'].strip(), clean_value(product['Minimo']))
                )

    # --- Migrate recipes.csv --- #
    # Validate if recetas is empty by counting the rows
    if os.path.exists(recipes) and db.execute('SELECT COUNT(*) FROM recetas').fetchone()[0] == 0:

        with open(recipes, mode='r', encoding='utf-8-sig') as recipes_file:

            recipes_read = csv.DictReader(recipes_file)

            for recipe in recipes_read:

                recipe_name = recipe['Platillo'].strip()

                if not recipe_name:
                    continue

                db.execute("""INSERT INTO recetas 
                          (producto, insumo, cantidad_utilizar, margen) 
                          VALUES (?, ?, ?, ?)""", (recipe_name, recipe['Insumo'].strip(), clean_value(recipe['Cantidad a utilizar']), clean_value(recipe['Margen'], 40.0))
                          )
    # --- Migrate subscriptions.csv --- #
    if os.path.exists(subscriptions):

        with open(subscriptions, mode='r', encoding='utf-8-sig') as subscriptions_file:

            subscriptions_read = csv.DictReader(subscriptions_file)

            for subscription in subscriptions_read:

                subscriber = subscription['Cliente'].strip()

                if not subscriber:
                    continue

                db.execute("""INSERT OR IGNORE INTO clientes 
                          (nombre, plan, fecha_inicio, fecha_fin, estado, telefono, cumpleanos, puntos) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", (subscriber, subscription['Plan'].strip(), subscription['Fecha_Inicio'].strip(), subscription['Fecha_Fin'].strip(), subscription['Estado'].strip(), subscription['Telefono'].strip(), subscription['Cumpleanos'].strip(), clean_value(subscription['Puntos']))
                          )
    
    # --- Migrate sells.csv --- #
    # Validate if ventas is empty by counting the rows
    if os.path.exists(sells) and db.execute('SELECT COUNT(*) FROM ventas').fetchone()[0] == 0:

        with open(sells, mode='r', encoding='utf-8-sig') as sells_file:

            # Was used the .reader and the index because the columns wasn't have name
            sells_read = csv.reader(sells_file)

            for sell in sells_read:

                if len(sell) < 6:
                    continue

                product_sold = sell[0].strip()

                if not product_sold:
                    continue

                db.execute("""INSERT INTO ventas (producto, fecha, monto, cliente, metodo_pago, num_recibo)
                           VALUES (?, ?, ?, ?, ?, ?)""", (product_sold, sell[1].strip(), clean_value(sell[2]), sell[3].strip(), sell[4].strip(), sell[5].strip())
                           )

    # --- Migrate box.csv --- #
    if os.path.exists(box):

        with open(box, mode='r', encoding='utf-8-sig') as box_file:

            box_read = csv.DictReader(box_file)

            for daily_box in box_read:

                fecha = daily_box['Fecha'].strip()

                if not fecha:
                    continue

                db.execute("""INSERT OR IGNORE INTO caja (fecha, fondo_inicial, fondo_final_real, diferencia, estado)
                           VALUES (?, ?, ?, ?, ?)""", (fecha, clean_value(daily_box['Fondo_Inicial']), clean_value(daily_box['Fondo_Final_Real']), clean_value(daily_box['Diferencia']), daily_box['Estado'].strip())
                           )
    
    # --- Migrate bills.csv --- #
    # Validate if gastos is empty by counting the rows
    if os.path.exists(bills) and db.execute("""SELECT COUNT(*) FROM gastos""").fetchone()[0] == 0:

        with open(bills, mode='r', encoding='utf-8-sig') as bills_file:

            bills_read = csv.DictReader(bills_file)

            for bill in bills_read:

                fecha = bill['Fecha'].strip()

                if not fecha:
                    continue

                db.execute("""INSERT INTO gastos (fecha, concepto, monto)
                           VALUES (?, ?, ?)""", (fecha, bill['Concepto'].strip(), clean_value(bill['Monto']))
                           )

    connection.commit()
    connection.close()
if __name__ == '__main__':
    migrate_all()