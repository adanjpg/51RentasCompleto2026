from flask import Flask, render_template, request, redirect, url_for, make_response, session, abort, jsonify

from weasyprint import HTML
import sqlite3
import os
import locale
from db_manager import *
from datetime import timedelta

#mejora para crifrar password
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash, check_password_hash




app = Flask(__name__)
#el elemento secret_key que requieren las sesiones. se supone que esta clave debe ser robusta, existe una clase
#en python para generar claves
app.secret_key = 'supersecretkey'

#seccion app.config, para que las sesiones se cierren por inactividad
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=10)  # Expira tras 30 minutos

#data ************************************************************************************
#Db_path = "D:\\DEVELOP\PYTHON\\Flask\Rewind\\6xCrudSQLiteOthers\\app\\example.db"

#esta ruta no funciona para el sql de este modulo
#DB_path = os.path.join(os.getcwd(), 'rentas.db')


DB_path = os.path.join(os.path.dirname(__file__), 'rentas.db')


#inicializa los elementos del db_manager (CODIGO SEGMENTADO)
init_db()  # Inicializa la administracion de base de datos





#********************************************************************************************
#MIDDLE
#********************************************************************************************
# Middleware para verificar si el usuario está autenticado
# # Decorador para verificar si el usuario está autenticado
def login_required(f):
    def wrapper(*args, **kwargs):
        #utiliza los valores de sesion para verificar
        if 'alias' not in session:
            return redirect(url_for('login'))  # Redirige a la página de inicio de sesión
        return f(*args, **kwargs)  # Llama a la función decorada
    wrapper.__name__ = f.__name__
    return wrapper



# Decorador para restringir el acceso a roles específicos
#decorar para recibir uno o varios elementos
def role_required(*roles):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if session.get('rol') not in roles:  # Verifica si el rol del usuario está en los roles permitidos
                #abort(403)  # Acceso denegado
                return render_template('error.html', message="No tiene los permisos necesarios para esa tarea")
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator






#ROUTING INDEX PRINCIPAL
#******************************************************************************************************
# Home page to list users , es la ruta predeterminada
# @app.route('/', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         username = request.form['username']
#         password = request.form['password']

#         alias=get_alias(username,password)
#         rol=get_rol(username,password)

        
#         if alias:
#             session['alias'] = alias[0]
#             session['rol'] = rol[0]
#             return redirect(url_for('welcome'))
#         else:
#             return render_template('error.html', message="Usuario o contraseña incorrectos")
#     return render_template('login.html')



@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Recuperar el hash de la BD
        conn = sqlite3.connect(DB_path)
        cursor = conn.cursor()
        cursor.execute("SELECT contraseña, alias, rol FROM usuarios WHERE usuario=?", (username,))
        row = cursor.fetchone()
        conn.close()

        if row:
            contraseña_hash, alias, rol = row
            # Validar la contraseña ingresada contra el hash
            if check_password_hash(contraseña_hash, password):
                session['alias'] = alias
                session['rol'] = rol
                return redirect(url_for('welcome'))

#         # Si no coincide o no existe
        return render_template('error.html', message="Usuario o contraseña incorrectos")

    return render_template('login.html')



@app.route('/welcome')
@login_required
def welcome():
    wrentas = get_rentas_actuales()
    #no reconocia el locale en el contenedor, se tuvo que incluir la configuracion en el propio Dockerfile
    #
    locale.setlocale(locale.LC_ALL, 'es_MX.UTF-8')
     # Calcular el total de renta[3]
    total_renta = sum(renta[3] for renta in wrentas)
    total_renta=locale.currency(total_renta, grouping=True)
    return render_template('index.html',rentas=wrentas, total_renta=total_renta)


#API que retorna data. en formato JSON texto plano
#********************************************************************
@app.route('/api/rentasdelmes', methods=['GET'])
def get_rentasdelmes():
    wrentas = get_rentas_actuales()
    
    # Formatear los resultados en JSON
    columnas = ['idrenta','nombre','fecha','monto','notas']
    datos = [dict(zip(columnas, fila)) for fila in wrentas]
    
    return jsonify(datos)



#API que retorna jsonify el grafico
#********************************************************************
@app.route('/api/data_chart', methods=['GET'])
def get_data_chart():
    wrentas = get_rentas_actuales()
    
    # Formatear los resultados en JSON
    data = {
        'labels' : [row[1] for row in wrentas],
        'monto' : [row[3] for row in wrentas]
    }
    return jsonify(data)




@app.route('/grafico', methods=['GET'])
def grafico():   
    return render_template('grafico.html')




#API que retorna jsonify el PDF
#********************************************************************
@app.route('/reporte', methods=['GET'])
@login_required
def get_report_route():
    
    rep=get_rentas_actuales()
    #locale.setlocale(locale.LC_ALL, 'es_MX.UTF-8')
    locale.setlocale(locale.LC_ALL, 'es_MX.utf8')

    #import locale por error en el contenedor
    #locale.setlocale(locale.LC_ALL, 'es_MX.utf8')

    #acumula el monto
    total_renta = sum(renta[3] for renta in rep)

    total_renta=locale.currency(total_renta, grouping=True)

    # Renderizar plantilla HTML con los datos
    rendered_html = render_template('reporte.html', datos=rep, total_renta=total_renta)

    # Convertir HTML a PDF
    pdf = HTML(string=rendered_html).write_pdf()

    # Enviar el PDF como respuesta HTTP
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte.pdf'

    return response
    #return render_template('reporte.html', datos=rep)




#las etiquetas no usan POST, unicamente GET. los botones SI y eso ayuda a la seguridad
@app.route('/logout')
def logout():
    # Elimina al usuario de la sesión
    session.pop('alias', None)
    # Redirige al inicio de sesión
    return redirect(url_for('login'))







#RENTAS***********************************************************************************************
#ROUTING
#para ser usado en otra view
@app.route('/rentas')
@login_required
@role_required('user','admin')
def rentas():
    rentas = get_rentas()
    #llena select arrendatarios
    arrendatarios=get_arrendatarios_lista()
    #llena select locales
    locales=get_locales_lista()
    #renderiza
    return render_template('rentas.html', rentas=rentas, locales=locales, arrendatarios=arrendatarios)



# Add user via POST request
@app.route('/add_rentas', methods=['POST'])
@login_required
@role_required('user','admin')
def add_rentas_route():
    fecha = request.form['fecha']
    monto = request.form['monto']
    idarr=request.form['idarrendatario']
    idloc=request.form['idlocal']
    notas=request.form['notas']
    #qui si llama a la funcion pasando los parametros
    
    add_rentas(fecha,monto,idarr,idloc,notas)
    return redirect(url_for('rentas'))



# Update user via POST request
@app.route('/update_rentas/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('user','admin')
def update_rentas_route(id):
    if request.method == 'POST':
       fecha = request.form['fecha']
       monto = request.form['monto']
       idarr=request.form['idarrendatario']
       idloc=request.form['idlocal']
       notas=request.form['notas']
       update_rentas(id, fecha,monto,idarr,idloc,notas)
       return redirect(url_for('rentas'))

    # Pre-fill form with current user data
    #llena select arrendatarios
    arrendatarios=get_arrendatarios_lista()
    #llena select locales
    locales=get_locales_lista()
    conn = sqlite3.connect(DB_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM rentas WHERE idrenta = ?',(id,))
    rentas = cursor.fetchone()
    conn.close()
    return render_template('rentas_update.html', rentas=rentas, arrendatarios=arrendatarios, locales=locales)


# Delete user via GET request
@app.route('/delete_rentas/<int:id>',methods=['GET'])
@login_required
@role_required('user','admin')
def delete_rentas_route(id):
    delete_rentas(id)
    return redirect(url_for('rentas'))






#LOCALES*******************************************************************************************
#ROUTE
#para ser usado en otra veew
@app.route('/locales')
@login_required
@role_required('user','admin')
def locales():
    locales = get_locales()
    return render_template('locales.html', locales=locales)



# Add user via POST request
@app.route('/add_local', methods=['POST'])
@login_required
@role_required('user','admin')
def add_local_route():
    local = request.form['local']
    direccion = request.form['direccion']
    tipocfe = request.form['tipocfe']
    notas = request.form['notas']    
    
    #qui si llama a la funcion pasando los parametros
    add_local(local,direccion,tipocfe,notas)
    return redirect(url_for('locales'))


# Update user via POST request
@app.route('/update_local/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('user','admin')
def update_local_route(id):
    #si es el POST del formulario, o boton actualizar
    if request.method == 'POST':
        local = request.form['local']
        direccion = request.form['direccion']
        tipocfe = request.form['tipocfe']
        notas = request.form['notas']
        update_local(id, local, direccion, tipocfe, notas)
        return redirect(url_for('locales'))


    #si es solo para llenar con los valores de arrendatario
    # Pre-fill form with current user data
    conn = sqlite3.connect(DB_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM locales WHERE idlocal = ?',(id,))
    locales = cursor.fetchone()
    conn.close()
    #ojo cambie locales x local, porque la pagina locales update pide una variable local: ...local_route/{{ local[0] }}"
    return render_template('locales_update.html', local=locales)



# # Delete user via GET request
@app.route('/delete_local/<int:id>',methods=['GET'])
@login_required
@role_required('user','admin')
def delete_local_route(id):
    delete_local(id)
    return redirect(url_for('locales'))






#ARRENDATARIOS ROUTING*************************************************************************************
#para ser usado en otra view
@app.route('/arrendatarios')
@login_required
@role_required('user','admin')
def arrendatarios():
    arren = get_arrendatarios()
    return render_template('arrendatarios.html', arren=arren)


# Add user via POST request
@app.route('/add_arrendatario', methods=['POST'])
@login_required
@role_required('user','admin')
def add_arrendatario_route():
    nombre = request.form['nombre']
    direccion = request.form['direccion']
    telefono = request.form['telefono']
    feccontrato = request.form['feccontrato']
    status = request.form['status']
    
    
    #qui si llama a la funcion pasando los parametros
    add_arrendatario(nombre,direccion,telefono,feccontrato,status)
    return redirect(url_for('arrendatarios'))



# Update user via POST request
@app.route('/update_arrendatario/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('user','admin')
def update_arrendatario_route(id):
    #si es el POST del formulario, o boton actualizar
    if request.method == 'POST':
        nombre = request.form['nombre']
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        feccontrato = request.form['feccontrato']
        status = request.form['status']
               
        update_arrendatario(id, nombre, direccion, telefono,feccontrato,status)
        return redirect(url_for('arrendatarios'))


    #si es solo para llenar con los valores de arrendatario
    # Pre-fill form with current user data
    conn = sqlite3.connect(DB_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM arrendatarios WHERE idarrendatario = ?',(id,))
    arrendatario = cursor.fetchone()
    conn.close()
    return render_template('arrendatarios_update.html', arrendatario=arrendatario)


# # Delete user via GET request
@app.route('/delete_arrendatario/<int:id>',methods=['GET'])
@login_required
@role_required('user','admin')
def delete_arrendatario_route(id):
    delete_arrendatario(id)
    return redirect(url_for('arrendatarios'))







#USERS*******************************************************************************************
#ROUTE
#para ser usado en otra view. 
@app.route('/users')
@login_required
@role_required('admin')
def users_def():
    users = get_users()
    return render_template('users.html', users=users)




# Add user via POST request
#se define la ruta y la funcion para que se usen en diferentes casos cuando se llame directo a la funcion o cuando se requiera pasar por la vista. 
# se deverian llamar distinto: /add_user y def add_user_def

#SE VA A SEPARAR EN FORMULARIO APARTE, POR LO QUE DEBE SEGUIR LA LOGICA DEL UPDATE
# @app.route('/add_user', methods=['POST'])
# @login_required
# @role_required('admin')
# def add_user_def():
#     usuario = request.form['usuario']
#     contraseña = request.form['contraseña']
#     alias = request.form['alias']
#     permiso = request.form['permiso']
#     rol = request.form['rol']
#     feccreacion = request.form['feccreacion']
#     status = request.form['status']
    
#     #qui si llama a la funcion pasando los parametros
#     add_user_sql(usuario,contraseña,alias,permiso,rol,feccreacion,status)
#     return redirect(url_for('users_def'))



#SE VA A SEPARAR EN FORMULARIO APARTE, POR LO QUE DEBE SEGUIR LA LOGICA DEL UPDATE

#para llamar al formulario de insert de manera separada
@app.route("/users_insert")
@login_required
@role_required('admin')
def users_insert():
    return render_template("users_insert.html")




# @app.route('/add_user', methods=['GET', 'POST'])
# @login_required
# @role_required('admin')
# def add_user_def():
#     #si es el POST del formulario, o boton actualizar
#     if request.method == 'POST':
#         usuario = request.form['usuario']
#         contraseña = request.form['contraseña']
#         alias = request.form['alias']
#         permiso = request.form['permiso']
#         rol = request.form['rol']
#         feccreacion = request.form['feccreacion']
#         status = request.form['status']
               
#         add_user_sql(usuario, contraseña, alias,permiso, rol, feccreacion, status)
#         return redirect(url_for('users_def'))


#     #si es solo para llenar con los valores de arrendatario
#     # NO NECESITA PREFILL
#     return render_template('users_insert.html')




#mejora para cifrar la contraseña
@app.route('/add_user', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_user_def():
    if request.method == 'POST':
        usuario = request.form['usuario']
        contraseña = request.form['contraseña']
        alias = request.form['alias']
        permiso = request.form['permiso']
        rol = request.form['rol']
        feccreacion = request.form['feccreacion']
        status = request.form['status']

        # Cifrado aquí
        contraseña_hash = generate_password_hash(contraseña)

        add_user_sql(usuario, contraseña_hash, alias, permiso, rol, feccreacion, status)
        return redirect(url_for('users_def'))

    return render_template('users_insert.html')





# Update user via POST request
@app.route('/update_user/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def update_user_def(id):
    #si es el POST del formulario, o boton actualizar
    if request.method == 'POST':
        usuario = request.form['usuario']
        contraseña = request.form['contraseña']
        alias = request.form['alias']
        permiso = request.form['permiso']
        rol = request.form['rol']
        feccreacion = request.form['feccreacion']
        status = request.form['status']
               
        update_user_sql(id, usuario, contraseña, alias,permiso, rol, feccreacion, status)
        return redirect(url_for('users_def'))


    #si es solo para llenar con los valores de arrendatario
    # Pre-fill form with current user data
    conn = sqlite3.connect(DB_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM usuarios WHERE idusuario = ?',(id,))
    users = cursor.fetchone()
    conn.close()
    return render_template('users_update.html', users=users)




# # Delete user via GET request
@app.route('/delete_user/<int:id>',methods=['GET'])
@login_required
@role_required('admin')
def delete_user_def(id):
    delete_user_sql(id)
    return redirect(url_for('users_def'))







if __name__ == '__main__':
    init_db()
    #app.run(debug=True)
    #para ponerla en produccion con docker
    app.run(host='0.0.0.0', port=5000)
