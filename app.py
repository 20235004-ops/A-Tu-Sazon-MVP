import hashlib
import sqlite3
from datetime import datetime
from pymongo import MongoClient

# ==========================================================
# 1. CONEXIÓN REAL A TU MONGODB ATLAS EN LA NUBE
# ==========================================================
MONGO_URI = "mongodb+srv://20235004_db_user:ntjGNZ2cwS9cJjQO@cluster0.h9bqtwf.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
MONGO_DB = "a_tu_sazon"

def conectar_mongo():
    client = MongoClient(MONGO_URI)
    return client[MONGO_DB]["recetas"]

# ==========================================================
# 2. BASE DE DATOS RELACIONAL LIGERA (SQLITE EN TU LAPTOP)
#    Replica exactamente tus 7 tablas de Oracle (0 MB extra)
# ==========================================================
DB_SQL = "a_tu_sazon_relacional.db"

def conectar_sql():
    conn = sqlite3.connect(DB_SQL)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def hash_clave(clave):
    return hashlib.sha256(clave.encode()).hexdigest()

def inicializar_sistema():
    print("⏳ Conectando con MongoDB Atlas y preparando tablas relacionales...")
    conn = conectar_sql()
    cur = conn.cursor()

    # Creación de las 7 tablas alineadas al Modelo Relacional
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS ROL (
            id_rol INTEGER PRIMARY KEY,
            nombre TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS NIVEL (
            id_nivel INTEGER PRIMARY KEY,
            nombre TEXT UNIQUE NOT NULL,
            min_recetas INTEGER NOT NULL,
            min_seguidores INTEGER NOT NULL,
            min_likes INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS USUARIO (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            id_rol INTEGER NOT NULL REFERENCES ROL(id_rol),
            id_nivel INTEGER NULL REFERENCES NIVEL(id_nivel),
            correo_gmail TEXT UNIQUE NOT NULL,
            clave_hash TEXT NOT NULL,
            nombre_usuario TEXT UNIQUE NOT NULL,
            fecha_registro TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS RECETA_PUBLICADA (
            id_receta INTEGER PRIMARY KEY,
            id_usuario INTEGER NOT NULL REFERENCES USUARIO(id_usuario),
            mongo_id TEXT UNIQUE NOT NULL,
            fecha_publicacion TEXT NOT NULL,
            estado TEXT DEFAULT 'ACTIVA' NOT NULL CHECK (estado IN ('ACTIVA', 'ELIMINADA'))
        );
        CREATE TABLE IF NOT EXISTS COMENTARIO (
            id_receta INTEGER REFERENCES RECETA_PUBLICADA(id_receta),
            nro_comentario INTEGER,
            id_usuario INTEGER NOT NULL REFERENCES USUARIO(id_usuario),
            contenido TEXT NOT NULL,
            fecha_comentario TEXT NOT NULL,
            PRIMARY KEY (id_receta, nro_comentario)
        );
        CREATE TABLE IF NOT EXISTS LIKE_RECETA (
            id_usuario INTEGER REFERENCES USUARIO(id_usuario),
            id_receta INTEGER REFERENCES RECETA_PUBLICADA(id_receta),
            fecha_like TEXT NOT NULL,
            PRIMARY KEY (id_usuario, id_receta)
        );
        CREATE TABLE IF NOT EXISTS SEGUIMIENTO (
            id_seguidor INTEGER REFERENCES USUARIO(id_usuario),
            id_seguido INTEGER REFERENCES USUARIO(id_usuario),
            fecha_seguimiento TEXT NOT NULL,
            PRIMARY KEY (id_seguidor, id_seguido),
            CHECK (id_seguidor <> id_seguido)
        );
    """)

    # Catálogos de Rol y Nivel
    cur.execute("INSERT OR IGNORE INTO ROL VALUES (1, 'Espectador')")
    cur.execute("INSERT OR IGNORE INTO ROL VALUES (2, 'Cocinero')")
    cur.execute("INSERT OR IGNORE INTO NIVEL VALUES (1, 'Novato', 1, 0, 0)")
    cur.execute("INSERT OR IGNORE INTO NIVEL VALUES (2, 'Experto', 5, 10, 25)")
    cur.execute("INSERT OR IGNORE INTO NIVEL VALUES (3, 'Maestro', 10, 25, 75)")

    # Usuario Chef Demo inicial
    cur.execute("""
        INSERT OR IGNORE INTO USUARIO (id_usuario, id_rol, id_nivel, correo_gmail, clave_hash, nombre_usuario, fecha_registro)
        VALUES (1, 2, 2, 'chef.lima@gmail.com', ?, 'ChefGastón', ?)
    """, [hash_clave("1234"), datetime.now().strftime("%Y-%m-%d")])

    # Carga inicial automática en MongoDB Atlas si está vacío
    coleccion = conectar_mongo()
    if coleccion.count_documents({}) == 0:
        recetas_iniciales = [
            {
                "receta_id": 1001,
                "titulo": "Lomo saltado tradicional con papas fritas",
                "categoria": "Plato de fondo",
                "porciones": 4,
                "foto_url": "https://atusazon.pe/img/lomo_tradicional.jpg",
                "ingredientes": [
                    {"nombre": "Lomo fino de res", "cantidad": 600, "unidad": "gramos"},
                    {"nombre": "Cebolla roja", "cantidad": 2, "unidad": "unidades"},
                    {"nombre": "Tomate", "cantidad": 2, "unidad": "unidades"},
                    {"nombre": "Sillao", "cantidad": 3, "unidad": "cucharadas"}
                ],
                "pasos": [
                    {"orden": 1, "descripcion": "Cortar la carne en tiras gruesas y salpimentar."},
                    {"orden": 2, "descripcion": "Saltear a fuego alto con cebolla, tomate y sillao."}
                ]
            },
            {
                "receta_id": 1002,
                "titulo": "Lomo saltado jugoso con puré de papa",
                "categoria": "Plato de fondo",
                "porciones": 3,
                "foto_url": "https://atusazon.pe/img/lomo_pure.jpg",
                "ingredientes": [
                    {"nombre": "Bife angosto", "cantidad": 500, "unidad": "gramos"},
                    {"nombre": "Papa amarilla para puré", "cantidad": 500, "unidad": "gramos"},
                    {"nombre": "Caldo de carne", "cantidad": 100, "unidad": "mililitros"}
                ],
                "pasos": [
                    {"orden": 1, "descripcion": "Preparar puré cremoso con papa amarilla."},
                    {"orden": 2, "descripcion": "Saltear la carne y añadir caldo para mayor jugo."}
                ]
            },
            {
                "receta_id": 1003,
                "titulo": "Ají de gallina casero de la abuela",
                "categoria": "Plato de fondo",
                "porciones": 6,
                "foto_url": "https://atusazon.pe/img/aji_gallina.jpg",
                "ingredientes": [
                    {"nombre": "Pechuga de pollo", "cantidad": 700, "unidad": "gramos"},
                    {"nombre": "Pasta de ají amarillo", "cantidad": 1, "unidad": "taza"},
                    {"nombre": "Leche evaporada", "cantidad": 250, "unidad": "mililitros"}
                ],
                "pasos": [
                    {"orden": 1, "descripcion": "Sofreír ají amarillo con cebolla y ajo."},
                    {"orden": 2, "descripcion": "Mezclar con pan licuado, pollo deshilachado y leche."}
                ]
            }
        ]
        res = coleccion.insert_many(recetas_iniciales)
        for doc, oid in zip(recetas_iniciales, res.inserted_ids):
            cur.execute("""
                INSERT OR IGNORE INTO RECETA_PUBLICADA (id_receta, id_usuario, mongo_id, fecha_publicacion, estado)
                VALUES (?, 1, ?, ?, 'ACTIVA')
            """, [doc["receta_id"], str(oid), datetime.now().strftime("%Y-%m-%d")])

    conn.commit()
    conn.close()
    print("✅ ¡Conexión exitosa con MongoDB Atlas y Base Relacional!")

# ==========================================================
# 3. LÓGICA DE NEGOCIO Y GAMIFICACIÓN (EQUIVALENTE A PL/SQL)
# ==========================================================
def recalcular_rol_y_nivel(id_usuario):
    conn = conectar_sql()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM RECETA_PUBLICADA WHERE id_usuario = ? AND estado = 'ACTIVA'", [id_usuario])
    recetas = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM SEGUIMIENTO WHERE id_seguido = ?", [id_usuario])
    seguidores = cur.fetchone()[0]
    cur.execute("""
        SELECT COUNT(*) FROM LIKE_RECETA l
        JOIN RECETA_PUBLICADA r ON l.id_receta = r.id_receta
        WHERE r.id_usuario = ?
    """, [id_usuario])
    likes = cur.fetchone()[0]

    if recetas >= 1:
        # Regla RN-08: Al publicar primera receta cambia automáticamente a Cocinero
        nuevo_rol = 2
        if recetas >= 10 and seguidores >= 25 and likes >= 75:
            nuevo_nivel = 3 # Maestro
        elif recetas >= 5 and seguidores >= 10 and likes >= 25:
            nuevo_nivel = 2 # Experto
        else:
            nuevo_nivel = 1 # Novato
        cur.execute("UPDATE USUARIO SET id_rol = ?, id_nivel = ? WHERE id_usuario = ?", [nuevo_rol, nuevo_nivel, id_usuario])
        conn.commit()
    conn.close()

# ==========================================================
# 4. FUNCIONALIDADES DEL FLUJO PRINCIPAL (MVP)
# ==========================================================
def registrar_usuario():
    print("\n--- REGISTRO DE USUARIO (RF-01) ---")
    correo = input("Correo (@gmail.com): ").strip()
    if not correo.lower().endswith("@gmail.com"):
        print("❌ Error (RN-02): Solo se permiten correos @gmail.com.")
        return
    nombre = input("Nombre de usuario: ").strip()
    clave = input("Contraseña: ").strip()

    conn = conectar_sql()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO USUARIO (id_rol, id_nivel, correo_gmail, clave_hash, nombre_usuario, fecha_registro)
            VALUES (1, NULL, ?, ?, ?, ?)
        """, [correo, hash_clave(clave), nombre, datetime.now().strftime("%Y-%m-%d")])
        conn.commit()
        print(f"✅ ¡Usuario '{nombre}' creado! Rol inicial: Espectador (RN-01).")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

def iniciar_sesion():
    print("\n--- INICIAR SESIÓN (RF-02) ---")
    correo = input("Correo (@gmail.com): ").strip()
    clave = input("Contraseña: ").strip()

    conn = conectar_sql()
    cur = conn.cursor()
    cur.execute("""
        SELECT u.id_usuario, u.nombre_usuario, r.nombre, IFNULL(n.nombre, 'Sin nivel')
        FROM USUARIO u
        JOIN ROL r ON u.id_rol = r.id_rol
        LEFT JOIN NIVEL n ON u.id_nivel = n.id_nivel
        WHERE LOWER(u.correo_gmail) = LOWER(?) AND u.clave_hash = ?
    """, [correo, hash_clave(clave)])
    user = cur.fetchone()
    conn.close()

    if user:
        print(f"\n👋 ¡Hola {user[1]}! | Rol: {user[2]} | Nivel: {user[3]}")
        return {"id": user[0], "nombre": user[1], "rol": user[2], "nivel": user[3]}
    else:
        print("❌ Credenciales incorrectas.")
        return None

def buscar_recetas():
    print("\n--- BUSCAR RECETAS EN MONGODB ATLAS (RF-03 / RF-05) ---")
    palabra = input("Palabra del plato (ej. Lomo, Ají): ").strip()
    coleccion = conectar_mongo()
    resultados = list(coleccion.find({"titulo": {"$regex": palabra, "$options": "i"}}))

    if not resultados:
        print("No se encontraron recetas.")
        return

    conn = conectar_sql()
    cur = conn.cursor()
    for r in resultados:
        cur.execute("""
            SELECT u.nombre_usuario,
                   (SELECT COUNT(*) FROM LIKE_RECETA l WHERE l.id_receta = rp.id_receta)
            FROM RECETA_PUBLICADA rp
            JOIN USUARIO u ON rp.id_usuario = u.id_usuario
            WHERE rp.id_receta = ? AND rp.estado = 'ACTIVA'
        """, [r.get("receta_id")])
        info = cur.fetchone()
        autor = info[0] if info else "Chef"
        likes = info[1] if info else 0

        print(f"\n🍲 ID [{r.get('receta_id')}] {r['titulo']} ({r['categoria']} - {r['porciones']} porciones)")
        print(f"   👤 Autor: {autor} | ❤️ Likes: {likes}")
        print("   🥕 Ingredientes:")
        for ing in r.get("ingredientes", []):
            print(f"      • {ing['nombre']}: {ing['cantidad']} {ing['unidad']}")
        print("   👩‍🍳 Pasos:")
        for p in r.get("pasos", []):
            print(f"      {p['orden']}. {p['descripcion']}")
    conn.close()

def publicar_receta(usuario):
    print("\n--- PUBLICAR RECETA HÍBRIDA: MONGODB + SQL (RF-09 / RF-11) ---")
    titulo = input("Título de tu receta: ").strip()
    categoria = input("Categoría (Entrada / Plato de fondo / Postre): ").strip()
    porciones = int(input("Porciones: "))

    ingredientes = []
    print("Agrega ingredientes (escribe 'fin' en nombre para terminar):")
    while True:
        nom = input("  Ingrediente: ").strip()
        if nom.lower() == "fin": break
        cant = float(input("  Cantidad: "))
        uni = input("  Unidad (gramos/unidades/tazas/cucharadas): ").strip()
        ingredientes.append({"nombre": nom, "cantidad": cant, "unidad": uni})

    pasos = []
    print("Agrega pasos (escribe 'fin' para terminar):")
    orden = 1
    while True:
        desc = input(f"  Paso {orden}: ").strip()
        if desc.lower() == "fin": break
        pasos.append({"orden": orden, "descripcion": desc})
        orden += 1

    conn = conectar_sql()
    cur = conn.cursor()
    cur.execute("SELECT IFNULL(MAX(id_receta), 1000) + 1 FROM RECETA_PUBLICADA")
    nuevo_id = cur.fetchone()[0]

    # 1. Guardar documento en MongoDB Atlas
    coleccion = conectar_mongo()
    doc = {
        "receta_id": nuevo_id,
        "titulo": titulo,
        "categoria": categoria,
        "porciones": porciones,
        "foto_url": f"https://atusazon.pe/img/receta_{nuevo_id}.jpg",
        "ingredientes": ingredientes,
        "pasos": pasos
    }
    res_mongo = coleccion.insert_one(doc)
    mongo_id_str = str(res_mongo.inserted_id)

    # 2. Guardar referencia en tabla relacional
    cur.execute("""
        INSERT INTO RECETA_PUBLICADA (id_receta, id_usuario, mongo_id, fecha_publicacion, estado)
        VALUES (?, ?, ?, ?, 'ACTIVA')
    """, [nuevo_id, usuario["id"], mongo_id_str, datetime.now().strftime("%Y-%m-%d")])
    conn.commit()
    conn.close()

    # 3. Disparar cambio de rol automático (Espectador -> Cocinero)
    recalcular_rol_y_nivel(usuario["id"])

    conn = conectar_sql()
    cur = conn.cursor()
    cur.execute("""
        SELECT r.nombre, IFNULL(n.nombre, 'Sin nivel')
        FROM USUARIO u JOIN ROL r ON u.id_rol = r.id_rol
        LEFT JOIN NIVEL n ON u.id_nivel = n.id_nivel
        WHERE u.id_usuario = ?
    """, [usuario["id"]])
    estado = cur.fetchone()
    usuario["rol"], usuario["nivel"] = estado[0], estado[1]
    conn.close()

    print(f"\n🎉 ¡Receta guardada en MongoDB Atlas (ID: {mongo_id_str}) y SQL!")
    print(f"⭐ Cambio automático -> Rol: {usuario['rol']} | Nivel: {usuario['nivel']}")

def interactuar_receta(usuario):
    print("\n--- INTERACTUAR (RF-06 / RF-07) ---")
    id_receta = int(input("ID de la receta: "))
    print("1. Dar Like ❤️ | 2. Comentar 💬")
    op = input("Opción: ")
    conn = conectar_sql()
    cur = conn.cursor()
    try:
        if op == "1":
            cur.execute("INSERT INTO LIKE_RECETA VALUES (?, ?, ?)", [usuario["id"], id_receta, datetime.now().strftime("%Y-%m-%d")])
            conn.commit()
            print("❤️ ¡Like registrado!")
        elif op == "2":
            texto = input("Comentario: ")
            cur.execute("SELECT IFNULL(MAX(nro_comentario), 0) + 1 FROM COMENTARIO WHERE id_receta = ?", [id_receta])
            nro = cur.fetchone()[0]
            cur.execute("INSERT INTO COMENTARIO VALUES (?, ?, ?, ?, ?)", [id_receta, nro, usuario["id"], texto, datetime.now().strftime("%Y-%m-%d")])
            conn.commit()
            print("💬 ¡Comentario publicado!")
    except Exception as e:
        print(f"⚠️ Aviso: {e}")
    finally:
        conn.close()

# ==========================================================
# 5. MENÚ DE DEMOSTRACIÓN EN VIVO
# ==========================================================
if __name__ == "__main__":
    inicializar_sistema()
    usuario_actual = None
    while True:
        print("\n=========================================")
        print("      🍲 A TU SAZÓN - MVP HÍBRIDO")
        print("=========================================")
        if usuario_actual:
            print(f"Usuario: {usuario_actual['nombre']} | Rol: {usuario_actual['rol']} | Nivel: {usuario_actual['nivel']}")
            print("1. Buscar recetas (MongoDB + SQL)")
            print("2. Publicar receta nueva (Cambia rol a Cocinero)")
            print("3. Dar Like o Comentar receta")
            print("4. Cerrar sesión")
            print("0. Salir")
            op = input("Elige una opción: ")
            if op == "1": buscar_recetas()
            elif op == "2": publicar_receta(usuario_actual)
            elif op == "3": interactuar_receta(usuario_actual)
            elif op == "4": usuario_actual = None
            elif op == "0": break
        else:
            print("1. Registrarse con @gmail.com")
            print("2. Iniciar sesión (Demo: chef.lima@gmail.com / 1234)")
            print("3. Buscar recetas sin iniciar sesión")
            print("0. Salir")
            op = input("Elige una opción: ")
            if op == "1": registrar_usuario()
            elif op == "2": usuario_actual = iniciar_sesion()
            elif op == "3": buscar_recetas()
            elif op == "0": break