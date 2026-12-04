from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'jonas_motors_secret_key'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'jonas_motors_brothers_db'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM vista_catalogo_autos")
    catalogo = cursor.fetchall()

    cursor.execute("SELECT * FROM vista_reporte_ventas ORDER BY id_venta DESC")
    ventas = cursor.fetchall()

    cursor.execute("SELECT id_cliente, CONCAT(nombre, ' ', apellido) AS nombre_completo FROM clientes")
    clientes = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('index.html', catalogo=catalogo, ventas=ventas, clientes=clientes)


@app.route('/vender', methods=['POST'])
def registrar_venta():
    id_cliente = int(request.form['id_cliente'])
    id_modelo = int(request.form['id_modelo'])
    cantidad = int(request.form['cantidad'])

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT stock FROM modelos_autos WHERE id_modelo = %s", (id_modelo,))
    auto = cursor.fetchone()

    if auto and auto['stock'] >= cantidad and cantidad > 0:
        cursor.callproc('registrar_venta_auto', [id_cliente, id_modelo, cantidad])
        conn.commit()
        flash('Venta registrada correctamente y stock actualizado.', 'success')
    else:
        flash('Error: Stock insuficiente o cantidad inválida.', 'danger')

    cursor.close()
    conn.close()
    return redirect(url_for('index'))


@app.route('/agregar_cliente', methods=['POST'])
def agregar_cliente():
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    telefono = request.form['telefono']

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clientes (nombre, apellido, telefono) VALUES (%s, %s, %s)",
        (nombre, apellido, telefono)
    )
    conn.commit()
    cursor.close()
    conn.close()
    flash('Cliente registrado con éxito.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)