from flask import Flask, render_template, request, redirect, url_for
from database import get_db, init_db
from datetime import datetime

app = Flask(__name__)

# ==================== ГЛАВНАЯ ====================
@app.route('/')
def index():
    db = get_db()
    bookings = db.execute('''
        SELECT б.id, б.дата_время, б.количество_гостей,
               г.фамилия || ' ' || г.имя AS гость,
               ст.номер AS столик,
               сб.название AS статус
        FROM бронирования б
        JOIN гости г ON б.id_гостя = г.id
        JOIN столики ст ON б.id_столика = ст.id
        JOIN статусы_бронирования сб ON б.id_статуса = сб.id
        ORDER BY б.дата_время DESC
    ''').fetchall()
    db.close()
    return render_template('index.html', bookings=bookings)

# ==================== ГОСТИ ====================
@app.route('/guests')
def guests():
    db = get_db()
    guests_list = db.execute('SELECT * FROM гости ORDER BY фамилия').fetchall()
    db.close()
    return render_template('guests.html', guests=guests_list)

@app.route('/guest/create', methods=['GET', 'POST'])
def guest_create():
    if request.method == 'POST':
        фамилия = request.form['фамилия']
        имя = request.form['имя']
        отчество = request.form.get('отчество', '')
        телефон = request.form['телефон']
        email = request.form.get('email', '')
        db = get_db()
        db.execute('''
            INSERT INTO гости (фамилия, имя, отчество, телефон, email)
            VALUES (?, ?, ?, ?, ?)
        ''', (фамилия, имя, отчество, телефон, email))
        db.commit()
        db.close()
        return redirect(url_for('guests'))
    return render_template('guest_create.html')

@app.route('/guest/<int:id>/delete')
def guest_delete(id):
    db = get_db()
    db.execute('DELETE FROM гости WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('guests'))

# ==================== СТОЛИКИ ====================
@app.route('/tables')
def tables():
    db = get_db()
    tables_list = db.execute('SELECT * FROM столики ORDER BY номер').fetchall()
    db.close()
    return render_template('tables.html', tables=tables_list)

@app.route('/table/create', methods=['GET', 'POST'])
def table_create():
    if request.method == 'POST':
        номер = request.form['номер']
        количество_мест = request.form['количество_мест']
        расположение = request.form['расположение']
        db = get_db()
        db.execute('''
            INSERT INTO столики (номер, количество_мест, расположение)
            VALUES (?, ?, ?)
        ''', (номер, количество_мест, расположение))
        db.commit()
        db.close()
        return redirect(url_for('tables'))
    return render_template('table_create.html')

@app.route('/table/<int:id>/delete')
def table_delete(id):
    db = get_db()
    db.execute('DELETE FROM столики WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('tables'))

# ==================== БРОНИРОВАНИЯ ====================
@app.route('/booking/create', methods=['GET', 'POST'])
def booking_create():
    if request.method == 'POST':
        id_гостя = request.form['id_гостя']
        id_столика = request.form['id_столика']
        дата_время = request.form['дата_время']
        количество_гостей = request.form['количество_гостей']
        комментарий = request.form.get('комментарий', '')
        db = get_db()
        db.execute('''
            INSERT INTO бронирования (дата_время, количество_гостей, id_гостя, id_столика, комментарий)
            VALUES (?, ?, ?, ?, ?)
        ''', (дата_время, количество_гостей, id_гостя, id_столика, комментарий))
        db.commit()
        db.close()
        return redirect(url_for('index'))
    
    db = get_db()
    guests = db.execute('SELECT id, фамилия, имя FROM гости').fetchall()
    tables = db.execute('SELECT id, номер, количество_мест FROM столики').fetchall()
    db.close()
    return render_template('booking_create.html', guests=guests, tables=tables)

@app.route('/booking/<int:id>/status', methods=['GET', 'POST'])
def booking_status(id):
    if request.method == 'POST':
        новый_статус = request.form['id_статуса']
        db = get_db()
        db.execute('UPDATE бронирования SET id_статуса = ? WHERE id = ?', (новый_статус, id))
        db.commit()
        db.close()
        return redirect(url_for('index'))
    
    db = get_db()
    booking = db.execute('SELECT id, дата_время FROM бронирования WHERE id = ?', (id,)).fetchone()
    statuses = db.execute('SELECT id, название FROM статусы_бронирования').fetchall()
    db.close()
    return render_template('booking_status.html', booking=booking, statuses=statuses)

@app.route('/booking/<int:id>/delete')
def booking_delete(id):
    db = get_db()
    db.execute('DELETE FROM бронирования WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('index'))

# ==================== МЕНЮ ====================
@app.route('/menu')
def menu():
    db = get_db()
    items = db.execute('SELECT * FROM позиции_меню ORDER BY категория, название').fetchall()
    db.close()
    return render_template('menu.html', items=items)

@app.route('/menu/create', methods=['GET', 'POST'])
def menu_create():
    if request.method == 'POST':
        название = request.form['название']
        цена = request.form['цена']
        категория = request.form['категория']
        db = get_db()
        db.execute('''
            INSERT INTO позиции_меню (название, цена, категория)
            VALUES (?, ?, ?)
        ''', (название, цена, категория))
        db.commit()
        db.close()
        return redirect(url_for('menu'))
    return render_template('menu_create.html')

@app.route('/menu/<int:id>/delete')
def menu_delete(id):
    db = get_db()
    db.execute('DELETE FROM позиции_меню WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('menu'))

# ==================== ЗАКАЗЫ ====================
@app.route('/orders')
def orders():
    db = get_db()
    orders_list = db.execute('''
        SELECT з.id, з.дата_время,
               г.фамилия || ' ' || г.имя AS гость,
               ст.номер AS столик,
               сз.название AS статус,
               (SELECT SUM(количество * цена_на_момент) FROM состав_заказа WHERE id_заказа = з.id) AS сумма
        FROM заказы з
        JOIN гости г ON з.id_гостя = г.id
        JOIN столики ст ON з.id_столика = ст.id
        JOIN статусы_заказов сз ON з.id_статуса = сз.id
        ORDER BY з.дата_время DESC
    ''').fetchall()
    db.close()
    return render_template('orders.html', orders=orders_list)

@app.route('/order/create', methods=['GET', 'POST'])
def order_create():
    if request.method == 'POST':
        id_гостя = request.form['id_гостя']
        id_столика = request.form['id_столика']
        комментарий = request.form.get('комментарий', '')
        db = get_db()
        cursor = db.execute('''
            INSERT INTO заказы (id_гостя, id_столика, комментарий)
            VALUES (?, ?, ?)
        ''', (id_гостя, id_столика, комментарий))
        id_заказа = cursor.lastrowid
        
        # Сохраняем позиции заказа
        позиции = request.form.getlist('позиции')
        количества = request.form.getlist('количества')
        for i in range(len(позиции)):
            if позиции[i] and количества[i]:
                db.execute('''
                    INSERT INTO состав_заказа (id_заказа, id_позиции, количество, цена_на_момент)
                    SELECT ?, ?, ?, цена FROM позиции_меню WHERE id = ?
                ''', (id_заказа, позиции[i], количества[i], позиции[i]))
        db.commit()
        db.close()
        return redirect(url_for('orders'))
    
    db = get_db()
    guests = db.execute('SELECT id, фамилия, имя FROM гости').fetchall()
    tables = db.execute('SELECT id, номер FROM столики').fetchall()
    menu_items = db.execute('SELECT id, название, цена FROM позиции_меню').fetchall()
    db.close()
    return render_template('order_create.html', guests=guests, tables=tables, menu_items=menu_items)

@app.route('/order/<int:id>')
def order_view(id):
    db = get_db()
    order = db.execute('''
        SELECT з.id, з.дата_время, з.комментарий,
               г.фамилия || ' ' || г.имя AS гость,
               ст.номер AS столик,
               сз.название AS статус,
               (SELECT SUM(количество * цена_на_момент) FROM состав_заказа WHERE id_заказа = з.id) AS сумма
        FROM заказы з
        JOIN гости г ON з.id_гостя = г.id
        JOIN столики ст ON з.id_столика = ст.id
        JOIN статусы_заказов сз ON з.id_статуса = сз.id
        WHERE з.id = ?
    ''', (id,)).fetchone()
    
    items = db.execute('''
        SELECT п.название, сз.количество, сз.цена_на_момент,
               сз.количество * сз.цена_на_момент AS сумма
        FROM состав_заказа сз
        JOIN позиции_меню п ON сз.id_позиции = п.id
        WHERE сз.id_заказа = ?
    ''', (id,)).fetchall()
    db.close()
    return render_template('order_view.html', order=order, items=items)

@app.route('/order/<int:id>/status', methods=['GET', 'POST'])
def order_status(id):
    if request.method == 'POST':
        новый_статус = request.form['id_статуса']
        db = get_db()
        db.execute('UPDATE заказы SET id_статуса = ? WHERE id = ?', (новый_статус, id))
        db.commit()
        db.close()
        return redirect(url_for('orders'))
    
    db = get_db()
    order = db.execute('SELECT id, дата_время FROM заказы WHERE id = ?', (id,)).fetchone()
    statuses = db.execute('SELECT id, название FROM статусы_заказов').fetchall()
    db.close()
    return render_template('order_status.html', order=order, statuses=statuses)

@app.route('/order/<int:id>/delete')
def order_delete(id):
    db = get_db()
    db.execute('DELETE FROM заказы WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('orders'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)