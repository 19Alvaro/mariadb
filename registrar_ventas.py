import mariadb
import sys

try:
     conn = mariadb.connect(
         user="alonso",
         password="elojalu",
         host="localhost",
         database="ingresos"
     )
     cur = conn.cursor() 
except mariadb.Error as e:
     print(f"Error conectado a MariaDB: {e}")
     sys.exit(1)

print("----Registro de ventas Mensuales----")
s1 = float(input("ventas Semana 1: "))
s2 = float(input("vemtas Semana 2: "))
s3 = float(input("ventas Semana 3: "))
s4 = float(input("ventas Semana 4: "))

total = s1 + s2 + s3 + s4

try:

     cur.execute(
        "INSERT INTO ventas (semana1, semana2, semana3, semana4, monto_total) VALUES (?, ?, ?, ?, ?)",
        (s1, s2, s3, s4, total)
     )
     conn.commit()
     print(f"\n Guardado con exito! total del mes: ${total}")
except mariadb.Error as e:
     print(f" X error al guardar: {e}")

conn.close()
