import sqlite3
from collections import Counter, defaultdict
from typing import List
from src.models.models import Produccion, Paro, Product, Operator

DB_FILE = 'produccion.db'

def init_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    # Tabla de Producciob
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produccion (
            id INTEGER PRIMARY KEY AUTOINCREMENT, producto TEXT, lote TEXT, maquina TEXT,
            operario TEXT, fecha TEXT, hora_inicio_turno TEXT, hora_final_turno TEXT,
            inicio_cont INTEGER, final_cont INTEGER, total_und INTEGER, und_buenas INTEGER,
            und_malas INTEGER, color TEXT, saldo_por TEXT, no_cajas INTEGER, observaciones TEXT
        )
    ''')
    # Tabla de Paros
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS paros (
            id INTEGER PRIMARY KEY AUTOINCREMENT, produccion_id INTEGER, hora_inicio TEXT,
            hora_final TEXT, cod_paro TEXT, FOREIGN KEY (produccion_id) REFERENCES produccion (id)
        )
    ''')
    # Tabla de Productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')
    # Tabla de Operadores
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            surnames TEXT NOT NULL,
            id_card TEXT NOT NULL UNIQUE,
            shift TEXT
        )
    ''')
    conn.commit()
    conn.close()

#e ProducT
def insert_product(name: str) -> int:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (name) VALUES (?)", (name,))
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return product_id

def get_all_products() -> List[Product]:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM products ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [Product(id=row[0], name=row[1]) for row in rows]

# --- Funciones de Operadores ---
def insert_operator(operator: Operator) -> int:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO operators (name, surnames, id_card, shift) VALUES (?, ?, ?, ?)",
        (operator.name, operator.surnames, operator.id_card, operator.shift)
    )
    operator_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return operator_id

def get_all_operators() -> List[Operator]:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, surnames, id_card, shift FROM operators ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [Operator(id=row[0], name=row[1], surnames=row[2], id_card=row[3], shift=row[4]) for row in rows]


# -PRODUCC
def insert_produccion(p: Produccion) -> int:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO produccion (
            producto, lote, maquina, operario, fecha, hora_inicio_turno, hora_final_turno,
            inicio_cont, final_cont, total_und, und_buenas, und_malas, color,
            saldo_por, no_cajas, observaciones
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        p.producto, p.lote, p.maquina, p.operario, p.fecha, p.hora_inicio_turno,
        p.hora_final_turno, p.inicio_cont, p.final_cont, p.total_und, p.und_buenas,
        p.und_malas, p.color, p.saldo_por, p.no_cajas, p.observaciones
    ))
    produccion_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return produccion_id

def insert_paro(paro: Paro):
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO paros (produccion_id, hora_inicio, hora_final, cod_paro)
        VALUES (?, ?, ?, ?)
    ''', (paro.produccion_id, paro.hora_inicio, paro.hora_final, paro.cod_paro))
    conn.commit()
    conn.close()
    
def get_full_production_reports() -> List[Produccion]:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()

    paros_by_produccion_id = defaultdict(list)
    cursor.execute("SELECT id, produccion_id, hora_inicio, hora_final, cod_paro FROM paros")
    all_paros_rows = cursor.fetchall()
    for row in all_paros_rows:
        paro = Paro(id=row[0], produccion_id=row[1], hora_inicio=row[2], hora_final=row[3], cod_paro=row[4])
        paros_by_produccion_id[paro.produccion_id].append(paro)

    cursor.execute("SELECT id, producto, lote, maquina, operario, fecha, hora_inicio_turno, hora_final_turno, inicio_cont, final_cont, total_und, und_buenas, und_malas, color, saldo_por, no_cajas, observaciones FROM produccion ORDER BY id DESC")
    produccion_rows = cursor.fetchall()
    conn.close()

    full_reports = []
    for row in produccion_rows:
        produccion_id = row[0]
        report = Produccion(
            id=produccion_id,
            producto=row[1], lote=row[2], maquina=row[3], operario=row[4], fecha=row[5],
            hora_inicio_turno=row[6], hora_final_turno=row[7], inicio_cont=row[8],
            final_cont=row[9], total_und=row[10], und_buenas=row[11], und_malas=row[12], color=row[13],
            saldo_por=row[14], no_cajas=row[15], observaciones=row[16],
            paros=paros_by_produccion_id[produccion_id]
        )
        full_reports.append(report)
        
    return full_reports

def get_all_production_reports() -> List[Produccion]:
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT id, fecha, producto, lote, operario, und_buenas, und_malas, total_und FROM produccion ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    reports = [Produccion(id=row[0], fecha=row[1], producto=row[2], lote=row[3], operario=row[4], und_buenas=row[5], und_malas=row[6], total_und=row[7]) for row in rows]
    return reports

def get_dashboard_stats():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(und_buenas), SUM(und_malas) FROM produccion")
    unit_stats = cursor.fetchone()
    cursor.execute("SELECT cod_paro FROM paros WHERE cod_paro IS NOT NULL AND cod_paro != ''")
    paro_codes = [row[0] for row in cursor.fetchall()]
    paro_counts = Counter(paro_codes)
    conn.close()
    
    return {
        "total_buenas": unit_stats[0] or 0,
        "total_malas": unit_stats[1] or 0,
        "paro_counts": paro_counts
    }

if __name__ == '__main__':
    init_db()
    print("Base de datos inicializada.")