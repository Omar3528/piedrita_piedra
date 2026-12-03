from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mysqldb import MySQL
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import config
from werkzeug.security import generate_password_hash
from models.entities.User import User
from models.ModelUser import ModelUser
from flask_mail import Mail, Message
from functools import wraps
from datetime import datetime
from flask import abort
from flask_weasyprint import HTML, render_pdf



CesetekApp = Flask(__name__)
CesetekApp.config.from_object(config['development'])
db = MySQL(CesetekApp)
adminUsuario = LoginManager(CesetekApp)
mail = Mail(CesetekApp)

@adminUsuario.user_loader
def agregarUsuario(id):
    return ModelUser.get_by_id(db, id)

@CesetekApp.route('/')
def home():
    return render_template('home.html')

@CesetekApp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave  = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre, correo, clave) VALUES (%s, %s, %s)", (nombre, correo, claveCifrada))
        db.connection.commit()
        regUsuario.close()
        try:
            enviar_bienvenida(nombre, correo)
        except Exception as e:
            print(f"No se pudo enviar el correo: {e}")
        return redirect(url_for('home'))
    else:
        return render_template('home.html')

@CesetekApp.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        usuario = User(0, None, request.form['correo'], request.form['clave'], None)
        usuarioAutenticado = ModelUser.signin(db, usuario)
        if usuarioAutenticado is not None:
            if usuarioAutenticado.clave:
                login_user(usuarioAutenticado)
                if usuarioAutenticado.perfil == 'A':
                    return redirect(url_for('home_admin'))
                else:
                    return redirect(url_for('home_user'))
            else:
                flash('Contraseña incorrecta')
                return redirect(url_for('home'))
        else:
            flash('Usuario inexistente')
            return redirect(url_for('home'))
    else:
        return render_template('home.html')

@CesetekApp.route('/signout', methods=['GET', 'POST'])
def signout():
    logout_user()
    return redirect(url_for('home'))

@CesetekApp.route('/home_admin', methods=['GET', 'POST'])
@login_required
def home_admin():
        if current_user.perfil == 'A':
            return render_template('admin.html')
        else:
                flash('No tiene permisos para acceder a esta página')
                return redirect(url_for('home'))
        
@CesetekApp.route('/home_user', methods=['GET', 'POST'])
@login_required
def home_user():
    selServicio = db.connection.cursor()
    selServicio.execute("SELECT * FROM servicio")
    p = selServicio.fetchall()
    selServicio.close()
    return render_template('user.html', servicios=p)

#mostrar usuarios siendo admins
@CesetekApp.route('/sUsuario', methods=['GET', 'POST'])
@login_required
def sUsuario():
    if current_user.perfil == 'A':
        selUsuario = db.connection.cursor()
        selUsuario.execute("SELECT * FROM usuario")
        u = selUsuario.fetchall()
        selUsuario.close()
        return render_template('users.html', usuarios=u)
    else:
        flash('No tiene permisos para acceder a esta página')
        return redirect(url_for('home'))

# añadir usuarios siendo admins
@CesetekApp.route('/iUsuario', methods=['GET', 'POST'])
@login_required
def iUsuario():
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        clave  = request.form['clave']
        claveCifrada = generate_password_hash(clave)
        perfil = request.form['perfil']
        regUsuario = db.connection.cursor()
        regUsuario.execute("INSERT INTO usuario (nombre, correo, clave, perfil) VALUES (%s, %s, %s, %s)", (nombre, correo, claveCifrada, perfil))
        db.connection.commit()
        regUsuario.close()
        flash('Usuario registrado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))

# editar usuarios siendo admins
@CesetekApp.route('/uUsuario/<int:id>', methods=['GET', 'POST'])
@login_required
def uUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        nombre = request.form['nombre']
        correo = request.form['correo']
        perfil = request.form['perfil']
        actUsuario = db.connection.cursor()
        actUsuario.execute("UPDATE usuario SET nombre=%s, correo=%s, perfil=%s WHERE id=%s", (nombre, correo, perfil, id))
        db.connection.commit()
        actUsuario.close()
        flash("Usuario actualizado exitosamente")
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))

# borrar usuarios siendo admins
@CesetekApp.route('/dUsuario/<int:id>', methods=['GET', 'POST'])
@login_required
def dUsuario(id):
    if request.method == 'POST' and current_user.perfil == 'A':
        delUsuario = db.connection.cursor()
        delUsuario.execute("DELETE FROM usuario WHERE id=%s", (id,))
        db.connection.commit()
        delUsuario.close()
        flash('Usuario eliminado correctamente')
        return redirect(url_for('sUsuario'))
    else:
        return redirect(url_for('home'))

#mostrar servicios siendo admins
@CesetekApp.route('/sServicio', methods=['GET', 'POST'])
@login_required
def sServicio():
    if current_user.perfil == 'A':
        selectServicio = db.connection.cursor()
        selectServicio.execute("SELECT * FROM servicio")
        s = selectServicio.fetchall()
        selectServicio.close()
        return render_template('admin.html', servicios=s)
    else:
        return redirect(url_for('home'))

# un sServicio pero para no admins
@CesetekApp.route('/catalogo')
def catalogo():
    selServicio = db.connection.cursor()
    selServicio.execute("SELECT * FROM servicio")
    s = selServicio.fetchall()
    selServicio.close()
    return render_template('servicios.html', servicios=s)

# guardar servicios
@CesetekApp.route('/aServicio', methods=['GET', 'POST'])
@login_required
def aServicio():
    if request.method == 'POST' and current_user.perfil == 'A':
        id_usuario = request.form['id_usuario']
        id_pedido = request.form['id_pedido']
        tipo = request.form['tipo']
        especificaciones = request.form['especificaciones']
        estatus = request.form['estatus']
        imagen = request.form['imagen']

        regServicio = db.connection.cursor()
        regServicio.execute(
            "INSERT INTO servicio (id_usuario, id_pedido, tipo, especificaciones, estatus, imagen) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (id_usuario, id_pedido, tipo, especificaciones, estatus, imagen)
        )
        db.connection.commit()
        regServicio.close()

        flash('Servicio registrado correctamente')
        return redirect(url_for('sServicio'))
    else:
        flash('El servicio no se ha registrado')
        return redirect(url_for('home'))

# editar servicios
@CesetekApp.route('/uServicio/<int:id>', methods=['POST'])
@login_required
def uServicio(id):
    if current_user.perfil != 'A':
        return redirect(url_for('home'))
    cur = db.connection.cursor()
    cur.execute("UPDATE servicio SET id_usuario=%s, id_pedido=%s, tipo=%s, "
                "especificaciones=%s, estatus=%s, imagen=%s WHERE id_servicio=%s",
                (request.form['id_usuario'], request.form['id_pedido'], request.form['tipo'],
                 request.form['especificaciones'], request.form['estatus'],
                 request.form['imagen'], id))
    db.connection.commit()
    cur.close()
    flash('Servicio actualizado')
    return redirect(url_for('sServicio'))

# eliminar servicios
@CesetekApp.route('/dServicio/<int:id>', methods=['POST'])
@login_required
def dServicio(id):
    if current_user.perfil != 'A':
        return redirect(url_for('home'))
    cur = db.connection.cursor()
    cur.execute("DELETE FROM servicio WHERE id_servicio=%s", (id,))
    db.connection.commit()
    cur.close()
    flash('Servicio eliminado')
    return redirect(url_for('sServicio'))

#----enviar correo
def enviar_bienvenida(nombre, correo):
    if not CesetekApp.config.get('MAIL_USERNAME') or not CesetekApp.config.get('MAIL_PASSWORD'):
        return
    msg = Message('¡Bienvenido a Cesetek!', recipients=[correo])
    msg.body = f"Hola {nombre}, gracias por registrarte en Cesetek."
    msg.html = f"""
        <h2>¡Hola {nombre}!</h2>
        <p>Gracias por registrarte en <b>Cesetek</b>.</p>
        <p>Seguridad, tecnología y estilo, todo en un solo proveedor.</p>
    """
    mail.send(msg)

#-----el weasyprint
def solo_admin(f):
    @wraps(f)
    @login_required
    def envoltura(*args, **kwargs):
        if current_user.perfil != 'A':
            abort(403)
        return f(*args, **kwargs)
    return envoltura

#---- datos generales como el diseño del pdf eso
def datos_reporte(titulo, sql, columnas, ruta_pdf):
    cur = db.connection.cursor()
    cur.execute(sql)
    registros = cur.fetchall()
    cur.close()
    return {
        'proyecto': 'Cesetek',
        'titulo': titulo,
        'fecha': datetime.now().strftime('%d/%m/%Y %H:%M'),
        'columnas': columnas,
        'registros': registros,
        'total': len(registros),
        'ruta_pdf': ruta_pdf,
    }


def datos_usuarios():
    return datos_reporte(
        'Reporte de usuarios',
        "SELECT id, nombre, correo, perfil FROM usuario ORDER BY nombre",
        ['ID', 'Nombre', 'Correo', 'Perfil'],
        'reporte_usuarios_pdf')

def datos_servicios():
    return datos_reporte(
        'Reporte de servicios',
        """SELECT s.id_servicio,
                  COALESCE(u.nombre, 'Usuario eliminado'),
                  s.id_pedido, s.tipo, s.especificaciones, s.estatus
           FROM servicio s
           LEFT JOIN usuario u ON u.id = s.id_usuario
           ORDER BY s.id_servicio""",
        ['ID', 'Usuario', 'Pedido', 'Tipo', 'Especificaciones', 'Estatus'],
        'reporte_servicios_pdf')

#---- descargar reportes 
def responder_pdf(datos, prefijo):
    html = render_template('reporte.html', pdf=True, **datos)
    nombre = f"{prefijo}_{datetime.now():%Y%m%d_%H%M}.pdf"
    descargar = request.args.get('descargar')
    return render_pdf(HTML(string=html), download_filename=nombre if descargar else None)

# ---- reporte de los usaurios 
@CesetekApp.route('/reporte/usuarios')
@solo_admin
def reporte_usuarios():
    return render_template('reporte.html', pdf=False, **datos_usuarios())

#---- reporte de los usuarios pero en pdf, el otro se web
@CesetekApp.route('/reporte/usuarios/pdf')
@solo_admin
def reporte_usuarios_pdf():
    return responder_pdf(datos_usuarios(), 'reporte_usuarios')

# ---- reporte de lkos servicios
@CesetekApp.route('/reporte/servicios')
@solo_admin
def reporte_servicios():
    return render_template('reporte.html', pdf=False, **datos_servicios())

#---- igual que lo de usuarios 
@CesetekApp.route('/reporte/servicios/pdf')
@solo_admin
def reporte_servicios_pdf():
    return responder_pdf(datos_servicios(), 'reporte_servicios')

if __name__ == '__main__':
    CesetekApp.run(debug=True, port=6768)