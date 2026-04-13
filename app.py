from flask import Flask, render_template, request, redirect, session
from models import db, Usuario, Libro
from config import Config
from dashboard import obtener_datos
from chatbot import responder
from werkzeug.security import check_password_hash
from dashboard import obtener_datos, analisis_inteligente
from models import Prestamo
# ✅ CREAR APP
app = Flask(__name__)
app.config.from_object(Config)

# ✅ BD
db.init_app(app)

# 🔐 LOGIN
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        password = request.form['password']

        usuario = Usuario.query.filter_by(username=user).first()

        if usuario and check_password_hash(usuario.password, password):
            session['user'] = user
            return redirect('/dashboard')

    return render_template('login.html')

# 📊 DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    total, categorias, valores = obtener_datos()
    libro_top, categoria_top, prediccion = analisis_inteligente()

    return render_template(
        'dashboard.html',
        total=total,
        categorias=categorias,
        valores=valores,
        libro_top=libro_top,
        categoria_top=categoria_top,
        prediccion=prediccion
    )
# 📚 LIBROS
@app.route('/libros')
def libros():
    if 'user' not in session:
        return redirect('/')

    lista = Libro.query.all()
    return render_template('libros.html', libros=lista)

# CREAR
@app.route('/crear', methods=['POST'])
def crear():
    titulo = request.form['titulo']
    categoria = request.form['categoria']

    nuevo = Libro(titulo=titulo, categoria=categoria)
    db.session.add(nuevo)
    db.session.commit()

    return redirect('/libros')

# ELIMINAR
@app.route('/eliminar/<int:id>')
def eliminar(id):
    libro = Libro.query.get(id)
    db.session.delete(libro)
    db.session.commit()

    return redirect('/libros')

# 🔍 BUSCAR
@app.route('/buscar', methods=['GET', 'POST'])
def buscar():
    if 'user' not in session:
        return redirect('/')

    resultados = []

    if request.method == 'POST':
        texto = request.form['texto']
        resultados = Libro.query.filter(
            Libro.titulo.like(f"%{texto}%")
        ).all()

    return render_template('buscar.html', resultados=resultados)

# 🤖 CHATBOT (GROK SIMULADO)
@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():
    if 'user' not in session:
        return redirect('/')

    respuesta = ""

    if request.method == 'POST':
        pregunta = request.form['pregunta']
        respuesta = responder(pregunta)

    return render_template('chatbot.html', respuesta=respuesta)

# TEST
@app.route('/test')
def test():
    return "Funciona"
#prestamos
@app.route('/prestamos')
def prestamos():
    if 'user' not in session:
        return redirect('/')

    libros = Libro.query.all()
    usuarios = Usuario.query.all()
    prestamos = Prestamo.query.all()

    return render_template(
        'prestamos.html',
        libros=libros,
        usuarios=usuarios,
        prestamos=prestamos
    )
# ✅ SOLO UNO Y AL FINAL
if __name__ == "__main__":
    app.run(debug=True)

# registro de prestamo
@app.route('/guardar_prestamo', methods=['POST'])
def guardar_prestamo():
    libro_id = request.form['libro']
    usuario_id = request.form['usuario']

    nuevo = Prestamo(libro_id=libro_id, usuario_id=usuario_id)

    # 🔥 CAMBIAR DISPONIBILIDAD
    libro = Libro.query.get(libro_id)
    libro.disponible = False

    db.session.add(nuevo)
    db.session.commit()

    # ✅ MENSAJE
    libros = Libro.query.all()
    usuarios = Usuario.query.all()

    return render_template(
        'prestamos.html',
        libros=libros,
        usuarios=usuarios,
        mensaje="✅ Préstamo registrado correctamente"
    )
    libro_id = request.form['libro']
    usuario_id = request.form['usuario']

    nuevo = Prestamo(libro_id=libro_id, usuario_id=usuario_id)

    # opcional: marcar como no disponible
    libro = Libro.query.get(libro_id)
    libro.disponible = False

    db.session.add(nuevo)
    db.session.commit()

    return redirect('/prestamos')
#devolucion
@app.route('/devolver/<int:id>')
def devolver(id):
    prestamo = Prestamo.query.get(id)

    libro = Libro.query.get(prestamo.libro_id)
    libro.disponible = True

    db.session.delete(prestamo)
    db.session.commit()

    return redirect('/prestamos')