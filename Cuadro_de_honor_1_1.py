
from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "clave_secreta"

# Inicializar base de datos
def init_db():
    with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE,
                        password TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS friend_requests (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender_id INTEGER,
                        receiver_id INTEGER)""")
        c.execute("""CREATE TABLE IF NOT EXISTS friends (
                        user_id INTEGER,
                        friend_id INTEGER)""")
        conn.commit()


@app.route("/regis")
def home():
    return render_template("register.html", title="Registro")

@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]
    try:
        with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
    except sqlite3.IntegrityError:
        return "Usuario ya existe"
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
            user = c.fetchone()
        if user:
            session["user_id"] = user[0]
            return redirect("/profile")
        else:
            return "Usuario o contraseña incorrectos"
    return render_template("login.html", title="Login")

@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session["user_id"]
    with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
        c = conn.cursor()
        c.execute("SELECT id, username FROM users WHERE id=?", (user_id,))
        user = c.fetchone()
        # solicitudes recibidas
        c.execute("""SELECT u.id, u.username FROM users u 
                     JOIN friend_requests fr ON u.id=fr.sender_id 
                     WHERE fr.receiver_id=?""", (user_id,))
        requests = c.fetchall()
        # amigos confirmados
        c.execute("""SELECT u.username FROM users u 
                     JOIN friends f ON u.id=f.friend_id 
                     WHERE f.user_id=?""", (user_id,))
        friends = c.fetchall()
    return render_template("profile.html", title="Perfil",
                           user={"id": user[0], "username": user[1]},
                           requests=requests, friends=friends)

@app.route("/add_friend", methods=["POST"])
def add_friend():
    friend_username = request.form["friend_username"]
    user_id = session["user_id"]
    with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username=?", (friend_username,))
        friend = c.fetchone()
        if friend:
            # Evitar duplicar solicitudes
            c.execute("SELECT * FROM friend_requests WHERE sender_id=? AND receiver_id=?", (user_id, friend[0]))
            if not c.fetchone():
                c.execute("INSERT INTO friend_requests (sender_id, receiver_id) VALUES (?, ?)", (user_id, friend[0]))
                conn.commit()
    return redirect("/profile")

@app.route("/confirm_friend", methods=["POST"])
def confirm_friend():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session["user_id"]
    friend_id = request.form.get("friend_id")
    if not friend_id:
        return "Error: no se recibió el ID del amigo"
    friend_id = int(friend_id)

    with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
        c = conn.cursor()
        # Verificar que el amigo existe
        c.execute("SELECT id FROM users WHERE id=?", (friend_id,))
        if not c.fetchone():
            return "Error: el amigo no existe"

        # Verificar que la solicitud existe
        c.execute("SELECT * FROM friend_requests WHERE sender_id=? AND receiver_id=?", (friend_id, user_id))
        if not c.fetchone():
            return "Error: no hay solicitud pendiente de este usuario"

        # Insertar amistad en ambas direcciones
        c.execute("INSERT INTO friends (user_id, friend_id) VALUES (?, ?)", (user_id, friend_id))
        c.execute("INSERT INTO friends (user_id, friend_id) VALUES (?, ?)", (friend_id, user_id))

        # Eliminar solicitud
        c.execute("DELETE FROM friend_requests WHERE sender_id=? AND receiver_id=?", (friend_id, user_id))
        conn.commit()
    return redirect("/profile")

@app.route("/reject_friend", methods=["POST"])
def reject_friend():
    if "user_id" not in session:
        return redirect("/login")
    user_id = session["user_id"]
    friend_id = request.form.get("friend_id")
    if not friend_id:
        return "Error: no se recibió el ID del amigo"
    friend_id = int(friend_id)

    with sqlite3.connect("usuarios.db", check_same_thread=False) as conn:
        c = conn.cursor()
        c.execute("DELETE FROM friend_requests WHERE sender_id=? AND receiver_id=?", (friend_id, user_id))
        conn.commit()
    return redirect("/profile")
# -------------------- portada --------------------
@app.route("/")
def portada():
    return render_template("portada.html")


# -------------------- menu --------------------
@app.route("/menu")
def menu():
    return render_template("menu.html")


# -------------------- publicaciones --------------------
@app.route("/publicaciones")
def publicaciones():
    return render_template("publicaciones.html")


# -------------------- Juego --------------------

@app.route("/juegooooo")
def juego():
    return render_template("juegooooo.html")

# -------------------- MENÚ PRINCIPAL --------------------

@app.route("/reto")
def reto():
    return render_template("reto.html")

# -------------------- MENÚ PRINCIPAL DE CUADRO DE HONOR--------------------

@app.route("/cuadro")
def inicio():
    return render_template("index.html")


# -------------------- PRIMER SEMESTRE --------------------

@app.route("/primer")
def primer_semestre():

    alumnos = [
    {"nombre": "JEIDI LIZET ESCOBAR ARIAS", "calificacion": "10.0", "grupo": "101"},
    {"nombre": "GEOVANNI HERNANDEZ TZOMPANZI", "calificacion": "10.0", "grupo": "102"},
    {"nombre": "ANA PAOLA GODINEZ SALGADO", "calificacion": "9.9", "grupo": "101"},
    {"nombre": "ANDREA DIAZ VELAZQUEZ", "calificacion": "9.9", "grupo": "101"},
    {"nombre": "ARELY FLORES ESTRADA", "calificacion": "9.9", "grupo": "101"},
    {"nombre": "BRENDA GONZALEZ FELIPE", "calificacion": "9.9", "grupo": "101"},
    {"nombre": "FATIMA CAMILA GALICIA GARCIA", "calificacion": "9.9", "grupo": "101"},
    {"nombre": "ANGELES HERNANDEZ REYES", "calificacion": "9.9", "grupo": "102"},
    {"nombre": "FERNANDA GARDUÑO SALGADO", "calificacion": "9.9", "grupo": "102"},
    {"nombre": "JUAN ANTONIO MUNGUIA FELIX", "calificacion": "9.9", "grupo": "102"},
    {"nombre": "ANALY LIMA JACINTO", "calificacion": "9.9", "grupo": "104"},
    {"nombre": "CARLA FERNANDA CELESTINO MORA", "calificacion": "9.9", "grupo": "104"},
    {"nombre": "VICTORIA CASTILLO GARCÍA", "calificacion": "9.9", "grupo": "104"},
    {"nombre": "MARIA MERCEDES SALGADO BERNAL", "calificacion": "9.7", "grupo": "101"},
    {"nombre": "NATALY PAOLA PEÑA MARÍN", "calificacion": "9.7", "grupo": "101"},
    {"nombre": "OSCAR DANIEL SEGUNDO AUSENCIO", "calificacion": "9.7", "grupo": "101"},
    {"nombre": "SANTIAGO JESUS SALGADO MARTINEZ", "calificacion": "9.7", "grupo": "101"},
    {"nombre": "YARITZEL MARTINEZ COLIN", "calificacion": "9.7", "grupo": "102"},
    {"nombre": "DANNA PAOLA GARDUÑO MONDRAGON", "calificacion": "9.7", "grupo": "103"},
    {"nombre": "FERNANDA ISABELLA JUAN MARIN", "calificacion": "9.7", "grupo": "103"},
    {"nombre": "NEREY IVANA RANGEL DOMINGUEZ", "calificacion": "9.7", "grupo": "103"},
    {"nombre": "GRETEL RANGEL DOMINGUEZ", "calificacion": "9.7", "grupo": "104"},
    {"nombre": "LEYDI YARETZI GARDUÑO BARRIOS", "calificacion": "9.7", "grupo": "104"},
    {"nombre": "REGINA GARDUÑO GONZALEZ", "calificacion": "9.7", "grupo": "101"},
    {"nombre": "VANESSA GALICIA CONRADO", "calificacion": "9.6", "grupo": "102"},
    {"nombre": "XOCHITL AMERICA RANGEL ALAMILLA", "calificacion": "9.6", "grupo": "102"},
    {"nombre": "ASHER ISAAC JAIMES ORTIZ", "calificacion": "9.6", "grupo": "103"},
    {"nombre": "IRAIS SAMARY CARMONA PICHARDO", "calificacion": "9.6", "grupo": "103"},
    {"nombre": "JUAN LUIS TENORIO HERNANDEZ", "calificacion": "9.6", "grupo": "103"},
    {"nombre": "MAGDALENA CRUZ SALGADO", "calificacion": "9.6", "grupo": "103"},
    {"nombre": "KARLA IVETH ALEJO ASCENCIO", "calificacion": "9.6", "grupo": "104"},
    {"nombre": "KARLA ITZEL MARTINEZ MILLAN", "calificacion": "9.6", "grupo": "105"},
    {"nombre": "LUIS FERNANDO VELAZQUEZ QUINTERO", "calificacion": "9.6", "grupo": "105"},
    {"nombre": "BEATDRRIZ NIETO MARTINEZ", "calificacion": "9.6", "grupo": "101"},
    {"nombre": "JOHANA ILIAN ARIAS DIAZ", "calificacion": "9.4", "grupo": "101"},
    {"nombre": "YOSAJANDI YERALDIN RODRIGUEZ MARTINEZ", "calificacion": "9.4", "grupo": "101"},
    {"nombre": "DANNA PAOLA GARCIA GARCIA", "calificacion": "9.4", "grupo": "102"},
    {"nombre": "DILAN CALEB SOLIS MIGUEL", "calificacion": "9.4", "grupo": "102"},
    {"nombre": "DILAN YAXER RANGER MARIN", "calificacion": "9.4", "grupo": "102"},
    {"nombre": "HUMBERTO ESCOBAR ALVAREZ", "calificacion": "9.4", "grupo": "102"},
    {"nombre": "YURIDIA VILCHIS REYES", "calificacion": "9.4", "grupo": "102"},
    {"nombre": "ADRIANA VARGAS TORRES", "calificacion": "9.4", "grupo": "103"},
    {"nombre": "JAIME VENTEÑO LOPEZ", "calificacion": "9.4", "grupo": "103"},
    {"nombre": "DANIELA VELAZQUEZ FRANCISCO", "calificacion": "9.4", "grupo": "104"},
    {"nombre": "OFELIA GUADALUPE SUAREZ MEJIA", "calificacion": "9.4", "grupo": "104"},
    {"nombre": "OZIEL EMMANUEL VALLEJO GONZALEZ", "calificacion": "9.4", "grupo": "104"},
    {"nombre": "XIMENA NAVA VALDEZ", "calificacion": "9.4", "grupo": "104"},
    {"nombre": "MARIA DEL CARMEN REYNA CAMACHO", "calificacion": "9.3", "grupo": "101"},
    {"nombre": "SANTIAGO YAEL NARCIZO ESCOBAR", "calificacion": "9.3", "grupo": "101"},
    {"nombre": "HIROMI YARETZI DAVALOS MERCADO", "calificacion": "9.3", "grupo": "102"},
    {"nombre": "IKER JESUS SALGADO MARTINEZ", "calificacion": "9.3", "grupo": "102"},
    {"nombre": "VALERIA GISELLE PEDRO CARMONA", "calificacion": "9.3", "grupo": "102"},
    {"nombre": "FERNANDO CASTRO CRISANTOS", "calificacion": "9.3", "grupo": "103"},
    {"nombre": "JADE ABRIL MUNGUIA GARDUÑO", "calificacion": "9.3", "grupo": "103"},
    {"nombre": "CAMILA MORENO RANGEL", "calificacion": "9.3", "grupo": "104"},
    {"nombre": "MONSERRATH SANCHEZ ALEJO", "calificacion": "9.3", "grupo": "104"},
    {"nombre": "ALFONSO RUZ TENORIO", "calificacion": "9.3", "grupo": "105"},
    {"nombre": "ABRAHAM MENDOZA CASTILLEJOS", "calificacion": "9.1", "grupo": "101"},
    {"nombre": "IRIS GUADALUPE HERNANDEZ VENTEÑO", "calificacion": "9.1", "grupo": "101"},
    {"nombre": "LUIS FERNANDO HERIBERTO ALGODON", "calificacion": "9.1", "grupo": "101"},
    {"nombre": "JIMENA CAMACHO CARBAJAL", "calificacion": "9.1", "grupo": "102"},
    {"nombre": "LICXIN YURICELY PALACIOS LOPEZ", "calificacion": "9.1", "grupo": "102"},
    {"nombre": "LUIS FERNANDO SANCHEZ FLORENCIO", "calificacion": "9.1", "grupo": "102"},
    {"nombre": "ARNOL ALDAIR ESPARZA CAMACHO", "calificacion": "9.1", "grupo": "103"},
    {"nombre": "BRAYAN ALONSO LAGORRETA LOPEZ", "calificacion": "9.1", "grupo": "103"},
    {"nombre": "PAOLA CRUZ MONDRAGON", "calificacion": "9.1", "grupo": "103"},
    {"nombre": "ELENA MONSERRAT MEDINA MARTINEZ", "calificacion": "9.1", "grupo": ""},
    {"nombre": "JADE CRISPIN SEGUNDO", "calificacion": "9.1", "grupo": ""},
    {"nombre": "JUAN DIEGO ESTRADA ZAMORA", "calificacion": "9.1", "grupo": ""},
    {"nombre": "YAIREL ITURBIDE SALVADOR", "calificacion": "9.1", "grupo": ""},
    {"nombre": "DANA MARLEN GARCIA GARCIA", "calificacion": "9.1", "grupo": ""},
    {"nombre": "ITZEL ALVAREZ MARTINEZ", "calificacion": "9.1", "grupo": ""},
    {"nombre": "PAULINA OROZCO VARGAS", "calificacion": "9.1", "grupo": ""},
    {"nombre": "VANESSA INES CONTRERAS", "calificacion": "9.1", "grupo": ""}
]


    return render_template("primer.html", alumnos=alumnos)


# -------------------- TERCER SEMESTRE --------------------

@app.route("/tercer")
def tercer_semestre():

    alumnos = [
    {"nombre": "ANDRÉ LIZÁRRAGA MORALES", "calificacion": 10.0, "grupo": 301},
    {"nombre": "BRENDA DOMÍNGUEZ MEDINA", "calificacion": 10.0, "grupo": 301},
    {"nombre": "EVELIN FELIPE FRANCISCO", "calificacion": 10.0, "grupo": 301},
    {"nombre": "LUIS HAZEL FABIÁN MEDINA", "calificacion": 10.0, "grupo": 301},
    {"nombre": "YULISSA CARVAJAL MARTÍNEZ", "calificacion": 10.0, "grupo": 301},
    {"nombre": "ZULEYMA ESTRELLA NIETO MEDINA", "calificacion": 10.0, "grupo": 301},
    {"nombre": "ANDREA ROXXXANA CARMONA DE LOS SANTOS", "calificacion": 10.0, "grupo": 302},
    {"nombre": "DANNA PAOLA VELÁZQUEZ INIESTA", "calificacion": 10.0, "grupo": 302},
    {"nombre": "DANNY ALEXA PAULINO GARCÍA", "calificacion": 10.0, "grupo": 302},
    {"nombre": "LIA RENATA ÁLVAREZ GONZÁLEZ", "calificacion": 10.0, "grupo": 302},
    {"nombre": "LLUVIA ESMERALDA GÓMEZ ARRIAGA", "calificacion": 10.0, "grupo": 302},
    {"nombre": "LUCERO VILCHIS VILLARREAL", "calificacion": 10.0, "grupo": 302},
    {"nombre": "RUBÍ GUADALUPE JUAN JUÁREZ", "calificacion": 10.0, "grupo": 302},
    {"nombre": "SARAH DANIELA PEÑA MARÍN", "calificacion": 10.0, "grupo": 302},
    {"nombre": "ULISES CONTRERAS GARCÍA", "calificacion": 10.0, "grupo": 302},
    {"nombre": "VÍCTOR IVÁN LARA PADUA", "calificacion": 10.0, "grupo": 302},
    {"nombre": "FRIDA PAOLA BARRIOS SALGADO", "calificacion": 10.0, "grupo": 303},
    {"nombre": "MARIALE OROZCO BARRIOS", "calificacion": 10.0, "grupo": 303},
    {"nombre": "YURITZI NAYATZI SUÁREZ GARCÍA", "calificacion": 10.0, "grupo": 304},
    {"nombre": "ARMANDO FLORES ESTRADA", "calificacion": 9.9, "grupo": 301},
    {"nombre": "ELISA VICTORIA MARTÍNEZ MARTÍNEZ", "calificacion": 9.9, "grupo": 301},
    {"nombre": "JUAN MANUEL ÁLVAREZ MARÍN", "calificacion": 9.9, "grupo": 301},
    {"nombre": "MEXTLI XIMENA CARBAJAL SALGADO", "calificacion": 9.9, "grupo": 301},
    {"nombre": "VANESSA MARTÍNEZ ALMAZÁN", "calificacion": 9.9, "grupo": 301},
    {"nombre": "ADRIANA MATEO SEGUNDO", "calificacion": 9.9, "grupo": 302},
    {"nombre": "CAROLINA GARCÍA GONZÁLEZ", "calificacion": 9.9, "grupo": 302},
    {"nombre": "FERNANDA MARTÍNEZ MORENO", "calificacion": 9.9, "grupo": 302},
    {"nombre": "MARIANA SÁNCHEZ SÁNCHEZ", "calificacion": 9.9, "grupo": 302},
    {"nombre": "TANIA TENORIO SEVERIANO", "calificacion": 9.9, "grupo": 302},
    {"nombre": "LUZ ANNALI REYES BRÍGIDO", "calificacion": 9.9, "grupo": 303},
    {"nombre": "MARÍA NAYELI REYES MERCADO", "calificacion": 9.9, "grupo": 303},
    {"nombre": "MIGUEL GUTIÉRREZ BARRIOS", "calificacion": 9.9, "grupo": 303},
    {"nombre": "ANA KAREN ÁLVAREZ CRUZ", "calificacion": 9.9, "grupo": 304},

    {"nombre": "CARLOS ADRIÁN BERNARDO GARCÍA", "calificacion": 9.7, "grupo": 301},
    {"nombre": "CINTHIA DOMÍNGUEZ DÍAZ", "calificacion": 9.7, "grupo": 301},
    {"nombre": "ALAN JESÚS ESCOBAR ALMAZÁN", "calificacion": 9.7, "grupo": 302},
    {"nombre": "ALEYDIS YAMILA VILCHIS GÓMEZ", "calificacion": 9.7, "grupo": 302},
    {"nombre": "EDSON ULISES ARCHUNDIA GARCÍA", "calificacion": 9.7, "grupo": 302},
    {"nombre": "IAN YAEL FRANCO GASPAR", "calificacion": 9.7, "grupo": 302},
    {"nombre": "JAQUELINE GIL SALGADO", "calificacion": 9.7, "grupo": 302},
    {"nombre": "JOCELIN SÁNCHEZ MATÍAS", "calificacion": 9.7, "grupo": 302},
    {"nombre": "KENIA TENORIO SEVERIANO", "calificacion": 9.7, "grupo": 302},
    {"nombre": "MAGALY ÁLVAREZ VELÁZQUEZ", "calificacion": 9.7, "grupo": 302},
    {"nombre": "MARÍA GUADALUPE CONTRERAS REYES", "calificacion": 9.7, "grupo": 302},
    {"nombre": "MARÍA JOSÉ GÓMORA RUIZ", "calificacion": 9.7, "grupo": 302},
    {"nombre": "EMILY YISEL HERRERA ACOLTZI", "calificacion": 9.7, "grupo": 303},
    {"nombre": "NATALI LÓPEZ CARMONA", "calificacion": 9.7, "grupo": 303},
    {"nombre": "FERNANDA CAMACHO OROZCO", "calificacion": 9.7, "grupo": 304},
    {"nombre": "MARISELA GARCÍA PÉREZ", "calificacion": 9.7, "grupo": 304},

    {"nombre": "GABRIEL VELÁZQUEZ CASTRO", "calificacion": 9.6, "grupo": 301},
    {"nombre": "MARÍA FERNANDA MARTÍNEZ DELGADO", "calificacion": 9.6, "grupo": 301},
    {"nombre": "MICHELLE ZOÉ ARRIAGA GARCÍA", "calificacion": 9.6, "grupo": 301},
    {"nombre": "VALERIA CAROLINA VELÁZQUEZ COLÍN", "calificacion": 9.6, "grupo": 301},
    {"nombre": "YAMILETH DE JESÚS DOMÍNGUEZ", "calificacion": 9.6, "grupo": 301},
    {"nombre": "ARELI JULIETH MUNGUÍA ALANÍS", "calificacion": 9.6, "grupo": 302},
    {"nombre": "BRENDA URIBE ENRÍQUEZ", "calificacion": 9.6, "grupo": 302},
    {"nombre": "MARENI MARTÍNEZ MARTÍNEZ", "calificacion": 9.6, "grupo": 302},
    {"nombre": "MARÍA DE JESÚS PIÑA DOMÍNGUEZ", "calificacion": 9.6, "grupo": 302},
    {"nombre": "SARAÍ SÁNCHEZ VELÁZQUEZ", "calificacion": 9.6, "grupo": 303},
    {"nombre": "SARAÍ AHASTARI CRUZ QUINTANA", "calificacion": 9.6, "grupo": 303},
    {"nombre": "ANDREA VENTEÑO ÁLVAREZ", "calificacion": 9.6, "grupo": 304},
    {"nombre": "FRANCO JORDI ESCOBAR ESQUIVEL", "calificacion": 9.6, "grupo": 304},
    {"nombre": "JACQUELINE VELÁZQUEZ GARCÍA", "calificacion": 9.6, "grupo": 304},

    {"nombre": "ALI MARTÍNEZ CARMONA", "calificacion": 9.4, "grupo": 301},
    {"nombre": "ANA KAREN MARTÍNEZ ALEJO", "calificacion": 9.4, "grupo": 301},
    {"nombre": "BELÉN ESMERALDA AMBROSIO PABLO", "calificacion": 9.4, "grupo": 301},
    {"nombre": "CRISTOPHER LIRA MÉRIDA", "calificacion": 9.4, "grupo": 301},
    {"nombre": "PRISCILA ZARAGOZA MONDRAGÓN", "calificacion": 9.4, "grupo": 301},
    {"nombre": "ANA LADY MARTÍNEZ MARTÍNEZ", "calificacion": 9.4, "grupo": 302},
    {"nombre": "KARLA FERNANDA SÁNCHEZ SÁNCHEZ", "calificacion": 9.4, "grupo": 302},
    {"nombre": "MISHELLE OLMOS TENORIO", "calificacion": 9.4, "grupo": 302},
    {"nombre": "YITZEL MELISSA MARTÍNEZ ALMAZÁN", "calificacion": 9.4, "grupo": 302},
    {"nombre": "GERALDINE GARCÍA MARTÍNEZ", "calificacion": 9.4, "grupo": 302},
    {"nombre": "XEANIY KISELLE ARRIAGA SANTOS", "calificacion": 9.4, "grupo": 303},
    {"nombre": "JONATHAN MANUEL ESQUIVEL MARTÍNEZ", "calificacion": 9.4, "grupo": 304},

    {"nombre": "GUADALUPE URBINA GARDUÑO", "calificacion": 9.3, "grupo": 301},
    {"nombre": "JESÚS BALDOMERO CARBAJAL PADILLA", "calificacion": 9.3, "grupo": 301},
    {"nombre": "KARLA FERNANDA JAIME VARGAS", "calificacion": 9.3, "grupo": 301},
    {"nombre": "MARÍA GUADALUPE VARGAS GÓMEZ", "calificacion": 9.3, "grupo": 301},
    {"nombre": "ARELI LÓPEZ CABALLERO", "calificacion": 9.3, "grupo": 301},
    {"nombre": "CARMEN AURORA FLORES GONZÁLEZ", "calificacion": 9.3, "grupo": 302},
    {"nombre": "GABRIEL VÁZQUEZ GONZÁLEZ", "calificacion": 9.3, "grupo": 302},
    {"nombre": "JONATHAN ROSAS FRANCISCO", "calificacion": 9.3, "grupo": 302},
    {"nombre": "VLADIMIR ANICETO RANGEL", "calificacion": 9.3, "grupo": 302},
    {"nombre": "HAY DE GUADALUPE MORENO LÓPEZ", "calificacion": 9.3, "grupo": 303},
    {"nombre": "ÍNGRID ANALI HERNÁNDEZ CORONA", "calificacion": 9.3, "grupo": 303},
    {"nombre": "ITZEL SAMANTHA MARTÍNEZ JUAN", "calificacion": 9.3, "grupo": 303},
    {"nombre": "JESÚS BENJAMÍN CASTILLO GIL", "calificacion": 9.3, "grupo": 303},
    {"nombre": "JOCELIN YATZIRI REBOLLO GARDUÑO", "calificacion": 9.3, "grupo": 303},
    
    {"nombre": "MARTIN TENORIO SALGADO", "calificacion": 9.3, "grupo": 303},
    {"nombre": "ALAN YAIR VILCHIS EPIFANIO", "calificacion": 9.3, "grupo": 304},
    {"nombre": "KAREN ALEJANDRA CRISTINO RICO", "calificacion": 9.3, "grupo": 304},
    {"nombre": "ALAN DAVID MARTÍNEZ VILLAFAÑA", "calificacion": 9.1, "grupo": 301},
    {"nombre": "BLANCA ESTELA MONTES DE OCA PARAMO", "calificacion": 9.1, "grupo": 301},
    {"nombre": "DIANA GARCÍA GONZÁLEZ", "calificacion": 9.1, "grupo": 301},
    {"nombre": "MAITE CAMACHO LÓPEZ", "calificacion": 9.1, "grupo": 301},
    {"nombre": "ALEXANDER REMIGIO BALTAZAR", "calificacion": 9.1, "grupo": 302},
    {"nombre": "MIRANDA LÓPEZ OBANDO", "calificacion": 9.1, "grupo": 305},
    {"nombre": "ABRIL XIMENA ENRÍQUEZ GARCÍA", "calificacion": 9.1, "grupo": 304},
    {"nombre": "JAZMIN MARTINEZ ALANÍS", "calificacion": 9.0, "grupo": 304},
    {"nombre": "ANGEL DAVID FLORENCIO CARBAJAL", "calificacion": 9.0, "grupo": 304},
    {"nombre": "SANDI JIMENA GARCÍA SAMANO", "calificacion": 9.0, "grupo": 304},
    {"nombre": "JONATAN JESÚS VELAZQUEZ MORENO", "calificacion": 9.0, "grupo": 303},
    {"nombre": "EZEQUIEL GAMACHO REYNA", "calificacion": 9.0, "grupo": 304},
    {"nombre": "GABRIELA DOMINGUEZ ALVAREZ", "calificacion": 9.0, "grupo": 304}
]


    return render_template("tercer.html", alumnos=alumnos)


# -------------------- QUINTO SEMESTRE --------------------

@app.route("/quinto")
def quinto_semestre():

    alumnos = [
    {"nombre": "ALISON FABIÁN DÍAZ", "calificacion": 10.0, "grupo": 502},
    {"nombre": "IVÁN GONZÁLEZ INÉS", "calificacion": 10.0, "grupo": 502},
    {"nombre": "MARÍA GUADALUPE ENRÍQUEZ DOMÍNGUEZ", "calificacion": 10.0, "grupo": 502},
    {"nombre": "BRIGID OSORIO OSORIO", "calificacion": 9.9, "grupo": 501},
    {"nombre": "JIMENA SOFÍA VILLEGAS VELÁZQUEZ", "calificacion": 9.9, "grupo": 501},
    {"nombre": "MARCO ANTONIO OLMOS SANTOS", "calificacion": 9.9, "grupo": 501},
    {"nombre": "XOCHITLH QUETZAL CARBAJAL SALGADO", "calificacion": 9.9, "grupo": 501},
    {"nombre": "ARELLY SARAÍ CHALA CARBAJAL", "calificacion": 9.9, "grupo": 502},
    {"nombre": "CAMILA CARBAJAL LÓPEZ", "calificacion": 9.9, "grupo": 502},
    {"nombre": "JENNIFER GONZÁLEZ NAVA", "calificacion": 9.9, "grupo": 502},

    {"nombre": "JESÚS ALEXANDER PASCUAL LÓPEZ", "calificacion": 9.7, "grupo": 502},
    {"nombre": "MARIANA CARBAJAL BERNAL", "calificacion": 9.7, "grupo": 501},
    {"nombre": "PRISCILA NARCISO", "calificacion": 9.7, "grupo": 501},
    {"nombre": "ARIADNA ESTÉVEZ SEVERIANO", "calificacion": 9.7, "grupo": 501},
    {"nombre": "AXEL ABI SALGADO ZEPEDA", "calificacion": 9.7, "grupo": 502},
    {"nombre": "DULCE ANETH SALGADO VILCHIS", "calificacion": 9.7, "grupo": 502},
    {"nombre": "ERICK SALGADO MODESTO", "calificacion": 9.7, "grupo": 502},
    {"nombre": "KARLA PALACIOS MARTÍNEZ", "calificacion": 9.7, "grupo": 502},
    {"nombre": "MADAHY PALACIOS LÓPEZ", "calificacion": 9.7, "grupo": 502},
    {"nombre": "MICHELLE ÁLVAREZ ZEPEDA", "calificacion": 9.7, "grupo": 502},
    {"nombre": "PAMELA CASARES VALDEZ", "calificacion": 9.7, "grupo": 502},
    {"nombre": "ÁNGELES MARTÍNEZ VÁZQUEZ", "calificacion": 9.7, "grupo": 503},
    {"nombre": "MARIAN REYES GARCÍA", "calificacion": 9.7, "grupo": 503},
    {"nombre": "OSCAR JESÚS CARBAJAL VÁZQUEZ", "calificacion": 9.7, "grupo": 503},
    {"nombre": "YAHEL LENO ANDRACA", "calificacion": 9.7, "grupo": 504},
    {"nombre": "JACQUELINE DÍAZ VARGAS", "calificacion": 9.6, "grupo": 501},
    {"nombre": "GABRIELA VELARDE REYES", "calificacion": 9.6, "grupo": 502},
    {"nombre": "INGRID ANGELICA JIMENA SÁNCHEZ", "calificacion": 9.6, "grupo": 502},
    {"nombre": "JULIO ALEXANDER VALDEZ VEGA", "calificacion": 9.6, "grupo": 502},
    {"nombre": "LUIS FERNANDO MARTÍNEZ GÁLVEZ", "calificacion": 9.6, "grupo": 502},
    {"nombre": "NORMA GARCÍA VILLAFAÑA", "calificacion": 9.6, "grupo": 502},
    {"nombre": "JOSÉ ALFREDO CARBAJAL ÁLVAREZ", "calificacion": 9.6, "grupo": 502},
    {"nombre": "ROSA EVELYN HERRERA GONZÁLEZ", "calificacion": 9.6, "grupo": 504},
    {"nombre": "ELIZABETH DÍAZ ACOLTZI", "calificacion": 9.6, "grupo": 504},
    {"nombre": "FÁTIMA SALGADO VELÁZQUEZ", "calificacion": 9.4, "grupo": 501},
    {"nombre": "PERLA MARTÍNEZ SALGADO", "calificacion": 9.4, "grupo": 501},
    {"nombre": "VANESSA LIZETH VELÁZQUEZ MARTÍNEZ", "calificacion": 9.4, "grupo": 501},
    {"nombre": "ÁNGEL DAVID SEGUNDO JIMÉNEZ", "calificacion": 9.4, "grupo": 501},
    {"nombre": "ARIANA MARÍN AUSENCIO", "calificacion": 9.4, "grupo": 502},
    {"nombre": "KAREN GODÍNEZ GONZÁLEZ", "calificacion": 9.4, "grupo": 502},
    {"nombre": "LIZBETH TENORIO SALGADO", "calificacion": 9.4, "grupo": 502},
    {"nombre": "JIMENA GARDUÑO SEVERIANO", "calificacion": 9.4, "grupo": 503},
    {"nombre": "JOSSELIN GARDUÑO CRUZ", "calificacion": 9.4, "grupo": 503},
    {"nombre": "MARÍA JOSÉ CARMONA GONZÁLEZ", "calificacion": 9.4, "grupo": 503},
    {"nombre": "YAIR REBOLLO ESQUIVEL", "calificacion": 9.4, "grupo": 504},
    {"nombre": "ASTRIT ITZEL IDELEFONSO GARDUÑO", "calificacion": 9.4, "grupo": 504},
    {"nombre": "IVET DÍAZ GÓMEZ", "calificacion": 9.4, "grupo": 504},
    {"nombre": "MIN SALGADO", "calificacion": 9.4, "grupo": 504},

    {"nombre": "ANALY MERCADO BENÍTEZ", "calificacion": 9.3, "grupo": 501},
    {"nombre": "ERICK EDUARDO LÓPEZ MARTÍNEZ", "calificacion": 9.3, "grupo": 501},
    {"nombre": "KIMBERLY HIROMY ÁLVAREZ VELÁZQUEZ", "calificacion": 9.3, "grupo": 501},
    {"nombre": "NAHOMY JANNEY MORALES LÓPEZ", "calificacion": 9.3, "grupo": 501},
    {"nombre": "REYNA VELÁZQUEZ VELÁZQUEZ", "calificacion": 9.3, "grupo": 501},
    {"nombre": "ALEJANDRA RICO VELÁZQUEZ", "calificacion": 9.3, "grupo": 502},
    {"nombre": "ELIZABETH VELÁZQUEZ VELÁZQUEZ", "calificacion": 9.3, "grupo": 502},
    {"nombre": "HUGO DANIEL DOMÍNGUEZ VÁZQUEZ", "calificacion": 9.3, "grupo": 502},
    {"nombre": "FILIBERTO VILLAFAÑA BARRIOS", "calificacion": 9.3, "grupo": 503},
    {"nombre": "JOSÉ ALBERTO TRUJILLO RAMÍREZ", "calificacion": 9.3, "grupo": 503},
    {"nombre": "REY DAVID GONZÁLEZ ÁVILA", "calificacion": 9.3, "grupo": 503},
    {"nombre": "XOCHITL CITLALI REBOLLO ÁNGELES", "calificacion": 9.3, "grupo": 503},
    {"nombre": "OCTAVIO QUINTERO ZEPEDA", "calificacion": 9.3, "grupo": 504},
    {"nombre": "YAQUELIN GONZÁLEZ GONZÁLEZ", "calificacion": 9.3, "grupo": 504},
    {"nombre": "BENJAMÍN MONDRAGÓN CARBAJAL", "calificacion": 9.1, "grupo": 501},
    {"nombre": "CAROL MARTÍNEZ MARTÍNEZ", "calificacion": 9.1, "grupo": 501},
    {"nombre": "YAIR RANGEL SOLIS", "calificacion": 9.1, "grupo": 501},
    {"nombre": "AILED CALLO REMIGIO", "calificacion": 9.1, "grupo": 502},
    {"nombre": "DULCE FLOR DE MARÍA ALANÍS CARBAJAL", "calificacion": 9.1, "grupo": 502},
    {"nombre": "ERNESTO ALONSO SÁNCHEZ MUNGÍA", "calificacion": 9.1, "grupo": 502},
    {"nombre": "JUAN MIGUEL DOMÍNGUEZ DÍAZ", "calificacion": 9.1, "grupo": 502},
    {"nombre": "MICHEL RAFAEL GONZÁLEZ", "calificacion": 9.1, "grupo": 502},
    {"nombre": "BERENICE OROZCO LÓPEZ", "calificacion": 9.1, "grupo": 503},
    {"nombre": "JOSÉ MARÍA SALGADO VARGAS", "calificacion": 9.1, "grupo": 503},
    {"nombre": "KARLA ESMERALDA CARMONA PIÑA", "calificacion": 9.1, "grupo": 503},
    {"nombre": "MARÍA DOLORES BENTEÑO TENORIO", "calificacion": 9.1, "grupo": 504},
    {"nombre": "ADOLFO ÁNGEL MARTÍNEZ CARBAJAL", "calificacion": 9.1, "grupo": 504},
    {"nombre": "ISMAEL SALGADO OROZCO", "calificacion": 9.1, "grupo": 504},
    {"nombre": "STEPHANIE ESMERALDA ARIAS RAMÍREZ", "calificacion": 9.1, "grupo": 504},
    {"nombre": "FREDY DELGADO REYES", "calificacion": 9.0, "grupo": 501},
    {"nombre": "MONTSE MONTSERRAT GARCÍA DIONICIO", "calificacion": 9.0, "grupo": 501},
    {"nombre": "RODRIGO ARIAS CARMONA", "calificacion": 9.0, "grupo": 504},
    {"nombre": "MARÍA FERNANDA MUÑOZ GARDUÑO", "calificacion": 9.0, "grupo": 503},
    {"nombre": "DANIEL GONZÁLEZ VELÁZQUEZ", "calificacion": 9.0, "grupo": 504},
    {"nombre": "INGRID COLIN MONTORO", "calificacion": 9.0, "grupo": 504}
]


    return render_template("quinto.html", alumnos=alumnos)


GRUPO_101_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_102_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_103_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_104_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_105_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_201_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_202_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_203_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_204_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_205_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_301_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_302_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_303_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_304_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_305_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_401_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_402_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_403_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_404_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_405_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_501_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_502_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_503_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_504_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_505_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_601_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_602_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_603_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_604_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]

GRUPO_605_NOMBRES = [
    "A1", "A2", "A3", "A4", "A5","A6", "A7", "A8", "A9", "A10","A11", "A12", "A13", "A14", "A15","A16", "A17", "A18", "A19", "A20","A21", "A22", "A23", "A24", "A25","A26", "A27", "A28", "A29", "A30","A31", "A32", "A33", "A34", "A35","A36", "A37", "A38", "A39", "A40","A41", "A42", "A43", "A44", "A45"
]


GRUPOS = {
    "Grupo 101": GRUPO_101_NOMBRES,
    "Grupo 102": GRUPO_102_NOMBRES,
    "Grupo 103": GRUPO_103_NOMBRES,
    "Grupo 104": GRUPO_104_NOMBRES,
    "Grupo 105": GRUPO_105_NOMBRES,
    "Grupo 201": GRUPO_201_NOMBRES,
    "Grupo 202": GRUPO_202_NOMBRES,
    "Grupo 203": GRUPO_203_NOMBRES,
    "Grupo 204": GRUPO_204_NOMBRES,
    "Grupo 205": GRUPO_205_NOMBRES,
    "Grupo 301": GRUPO_301_NOMBRES,
    "Grupo 302": GRUPO_302_NOMBRES,
    "Grupo 303": GRUPO_303_NOMBRES,
    "Grupo 304": GRUPO_304_NOMBRES,
    "Grupo 305": GRUPO_305_NOMBRES,
    "Grupo 401": GRUPO_401_NOMBRES,
    "Grupo 402": GRUPO_402_NOMBRES,
    "Grupo 403": GRUPO_403_NOMBRES,
    "Grupo 404": GRUPO_404_NOMBRES,
    "Grupo 405": GRUPO_405_NOMBRES,
    "Grupo 501": GRUPO_501_NOMBRES,
    "Grupo 502": GRUPO_502_NOMBRES,
    "Grupo 503": GRUPO_503_NOMBRES,
    "Grupo 504": GRUPO_504_NOMBRES,
    "Grupo 505": GRUPO_505_NOMBRES,
    "Grupo 601": GRUPO_601_NOMBRES,
    "Grupo 602": GRUPO_602_NOMBRES,
    "Grupo 603": GRUPO_603_NOMBRES,
    "Grupo 604": GRUPO_604_NOMBRES,
    "Grupo 605": GRUPO_605_NOMBRES,
}

# Con este diccionario hacemos que por defecto la tabla se nos muestre con la opcion de falto seleccionada en todos los nombres de la lista.
ASISTENCIA = {
    grupo: {alumno: "falto" for alumno in alumnos}
    for grupo, alumnos in GRUPOS.items()
}


#Con este app.route se mestra el menu principal
@app.route("/asis")
def menu_principal():
    return render_template("asis.html", grupos=GRUPOS.keys())

#Con este la tabla de asistencia
@app.route("/asistencia/<nombre_grupo>", methods=["GET", "POST"])
def lista_asistencia(nombre_grupo):
    if nombre_grupo not in GRUPOS:
        return redirect(url_for("menu_principal"))

    if request.method == "POST":
        datos_formulario = request.form
        
        for alumno in GRUPOS[nombre_grupo]:
            campo_radio = f"estado_{alumno}"
            estado = datos_formulario.get(campo_radio, "falto") 
            
            ASISTENCIA[nombre_grupo][alumno] = estado
            
        print(f"Asistencia actualizada para {nombre_grupo}")
        
        return redirect(url_for("lista_asistencia", nombre_grupo=nombre_grupo))

    alumnos_con_estado = [
        (alumno, ASISTENCIA[nombre_grupo][alumno])
        for alumno in GRUPOS[nombre_grupo]
    ]
    
    return render_template("asistencia.html", 
                           nombre_grupo=nombre_grupo, 
                           alumnos=alumnos_con_estado)



# -------------------- EJECUCIÓN --------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=False)  # ⚠️ debug=False para evitar procesos duplicados

