from models import db, Libro, Prestamo
from sqlalchemy import func
from datetime import date

def obtener_datos():
    total = Libro.query.count()

    categorias = db.session.query(
        Libro.categoria,
        func.count(Libro.id)
    ).group_by(Libro.categoria).all()

    labels = [c[0] for c in categorias]
    valores = [c[1] for c in categorias]

    return total, labels, valores


def analisis_inteligente():
    hoy = date.today()

    # 📊 LIBRO MÁS PRESTADO
    top = db.session.query(
        Prestamo.libro_id,
        func.count(Prestamo.id).label('total')
    ).filter(func.month(Prestamo.fecha) == hoy.month)\
     .group_by(Prestamo.libro_id)\
     .order_by(func.count(Prestamo.id).desc())\
     .first()

    libro_top = "Sin datos"

    if top:
        libro = Libro.query.get(top.libro_id)
        libro_top = f"{libro.titulo} con {top.total} préstamos"

    # 📊 CATEGORÍA MÁS POPULAR
    cat = db.session.query(
        Libro.categoria,
        func.count(Libro.id)
    ).group_by(Libro.categoria)\
     .order_by(func.count(Libro.id).desc())\
     .first()

    total_libros = Libro.query.count()

    porcentaje = 0
    categoria_texto = "Sin datos"

    if cat:
        porcentaje = round((cat[1] / total_libros) * 100, 2)
        categoria_texto = f"{cat[0]} con {porcentaje}%"

    # 🔮 PREDICCIÓN SIMPLE
    prediccion = "Sin datos"

    if top and top.total > 3:
        libro = Libro.query.get(top.libro_id)
        prediccion = f"{libro.titulo} podría no estar disponible pronto"

    return libro_top, categoria_texto, prediccion