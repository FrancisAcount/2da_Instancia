from models import Libro
from sqlalchemy import func

def responder(p):
    p = p.lower()

    if "disponibles" in p:
        libros = Libro.query.filter_by(disponible=True).all()
        return "📚 Disponibles: " + ", ".join([l.titulo for l in libros])

    if "programacion" in p:
        libros = Libro.query.filter_by(categoria="programacion").all()
        return "💻 Programación: " + ", ".join([l.titulo for l in libros])

    if "cuantos" in p:
        return f"📊 Hay {Libro.query.count()} libros registrados"

    if "categoria" in p:
        cat = Libro.query.with_entities(
            Libro.categoria,
            func.count(Libro.id)
        ).group_by(Libro.categoria).order_by(func.count(Libro.id).desc()).first()

        return f"🔥 Categoría más popular: {cat[0]}"

    if "recomienda" in p:
        libro = Libro.query.order_by(func.rand()).first()
        return f"🤖 Te recomiendo: {libro.titulo}"

    return "🤖 Pregunta sobre libros, categorías o disponibilidad"