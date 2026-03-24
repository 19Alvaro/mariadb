import mariadb
import datetime
import os
from dotenv import load_dotenv

# 1. CARGAR CONFIGURACIÓN SEGURA
load_dotenv()

class BaseDatos:
    """Clase Padre: Maneja la conexión al motor MariaDB"""
    def __init__(self):
        self.config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASS"),
            "port": int(os.getenv("DB_PORT", 3306)),
            "database": os.getenv("DB_NAME")
        }

    def conectar(self):
        try:
            return mariadb.connect(**self.config)
        except mariadb.Error as e:
            print(f"❌ Error conectando a MariaDB: {e}")
            return None

class Recibo(BaseDatos):
    """Clase Hija: Hereda la conexión y gestiona la venta"""
    def __init__(self, cliente, productos):
        super().__init__()  # Constructor del padre
        self.cliente = cliente
        self.productos = productos  # Lista de dicts: [{'nombre': 'x', 'precio': 0.0}]
        self.fecha_full = datetime.datetime.now()
        self.folio = self.fecha_full.strftime("%Y%m%d%H%M%S")
        self.total = sum(p['precio'] for p in productos) # Suma automática

    def guardar_y_generar(self):
        # 1. Guardar en MariaDB (La persistencia)
        conn = self.conectar()
        if conn:
            cur = conn.cursor()
            try:
                # Insertamos la cabecera de la venta
                cur.execute(
                    "INSERT INTO ventas (folio, cliente, total, fecha) VALUES (%s, %s, %s, %s)",
                    (self.folio, self.cliente, self.total, self.fecha_full)
                )
                conn.commit()
                print(f"✅ Venta {self.folio} guardada en DB.")
            except mariadb.Error as e:
                print(f"❌ Error al insertar: {e}")
            finally:
                conn.close()

        # 2. Generar el archivo TXT (El reporte para el cliente)
        nombre_archivo = f"Recibo_{self.folio}.txt"
        with open(nombre_archivo, "w") as f:
            f.write("==========================================\n")
            f.write("         SISTEMA DE VENTAS PRO            \n")
            f.write(f"Folio: {self.folio}\n")
            f.write(f"Fecha: {self.fecha_full.strftime('%d/%m/%Y %H:%M')}\n")
            f.write(f"Cliente: {self.cliente}\n")
            f.write("------------------------------------------\n")
            for p in self.productos:
                f.write(f"{p['nombre']:<25} ${p['precio']:>10.2f}\n")
            f.write("------------------------------------------\n")
            f.write(f"TOTAL A PAGAR:            ${self.total:>10.2f}\n")
            f.write("==========================================\n")
            f.write("   Gracias por su preferencia, patrón.    \n")
        
        return nombre_archivo

# --- FLUJO DE EJECUCIÓN (LO QUE HACE EL CLIC) ---
if __name__ == "__main__":
    print("--- Iniciando Registro de Venta ---")
    
    # Ejemplo de datos que entrarían por la interfaz
    articulos = [
        {"nombre": "Aceite de Motor", "precio": 150.00},
        {"nombre": "Filtro de Aire", "precio": 85.50},
        {"nombre": "Bujía Premium", "precio": 45.00}
    ]
    
    # Creamos el objeto de la venta
    nueva_venta = Recibo("Cliente de Mostrador", articulos)
    
    # Ejecutamos la magia
    ticket = nueva_venta.guardar_y_generar()
    
    print(f"🚀 Proceso terminado. Recibo generado: {ticket}")
