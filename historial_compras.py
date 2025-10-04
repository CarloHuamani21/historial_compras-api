import os
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# --- Configuración de la Base de Datos ---
# Railway proporciona la URL de conexión a través de esta variable de entorno.
db_url = os.environ.get("DATABASE_URL")

# SQLAlchemy necesita que se especifique un driver para MySQL. Usaremos PyMySQL.
# Reemplazamos el prefijo "mysql://" por "mysql+pymysql://"
if db_url and db_url.startswith("mysql://"):
    db_url = db_url.replace("mysql://", "mysql+pymysql://", 1)

# Si no hay DATABASE_URL (para pruebas locales), usa una base de datos SQLite.
app.config['SQLALCHEMY_DATABASE_URI'] = db_url or 'sqlite:///compras.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Modelo de la Base de Datos ---
class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(120), nullable=False)
    unit_name = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "product_name": self.product_name,
            "unit_name": self.unit_name,
            "quantity": self.quantity,
            "timestamp": self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        }

# --- Rutas de la API ---
@app.route('/compras', methods=['GET'])
def get_purchase_history():
    """
    Devuelve la lista completa del historial de compras desde la base de datos.
    """
    purchases = Purchase.query.order_by(Purchase.timestamp.desc()).all()
    return jsonify([p.to_dict() for p in purchases])

@app.route('/compras', methods=['POST'])
def add_purchase():
    """
    Añade un nuevo registro de compra a la base de datos.
    """
    data = request.get_json()
    if not data or not all(k in data for k in ['product_name', 'unit_name', 'quantity']):
        return jsonify({"error": "Datos incompletos"}), 400

    new_purchase = Purchase(
        product_name=data['product_name'],
        unit_name=data['unit_name'],
        quantity=data['quantity']
    )
    
    db.session.add(new_purchase)
    db.session.commit()
    
    return jsonify({"message": "Compra registrada con éxito", "purchase": new_purchase.to_dict()}), 201

# --- Inicialización ---
# Esto crea las tablas de la base de datos si no existen al iniciar la app.
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5001))
    app.run(host='0.0.0.0', port=port, debug=True)