import sqlite3

conexion = sqlite3.connect("db.sqlite3")
cursor = conexion.cursor()

try:
    cursor.execute("BEGIN")

    cursor.execute("""
        UPDATE django_migrations
        SET name = '0002_resena'
        WHERE id = 20;
    """)

    cursor.execute("""
        UPDATE django_migrations
        SET name = '0003_rename_resena_resena'
        WHERE id = 21;
    """)

    conexion.commit()

    print("Nombres de migraciones corregidos.")

except Exception as e:
    conexion.rollback()
    print("Error:", e)

finally:
    conexion.close()