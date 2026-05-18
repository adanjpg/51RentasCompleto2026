# db_manager.py
import sqlite3
import os
from flask import Flask, jsonify 


#DB_path = os.path.join(os.getcwd(), 'rentas.db')
#corregir a la ruta donde esta el app.py
DB_path = os.path.join(os.path.dirname(__file__), 'rentas.db')

def init_db():
    conn =sqlite3.connect(DB_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rentas (
            idrenta INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            monto FLOAT NOT NULL,
            idarrendatario INTEGER NOT NULL,
            idlocal INTEGER NOT NULL,
            notas TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS locales (
            idlocal INTEGER PRIMARY KEY AUTOINCREMENT,
            local TEXT NOT NULL,
            direccion TEXT NOT NULL,
            tipoCFE TEXT NOT NULL DEFAULT "Domiciliario",
            notas TEXT DEFAULT "Ninguna"
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS arrendatarios (
            idarrendatario INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT NOT NULL,
            telefono TEXT NOT NULL,
            feccontrato TEXT,
            status TEXT DEFAULT "Activo"
        )
    ''')

    cursor.execute('''
    CREATE VIEW IF NOT EXISTS wrentasactuales AS
    SELECT 
        `rentas`.`idrenta` AS `Id`,
        `arrendatarios`.`nombre` AS `Nombre`,
        `rentas`.`fecha` AS `Fecha`,
        `rentas`.`monto` AS `Monto`,
        `rentas`.`notas` AS `Notas`
    FROM
        (`arrendatarios`
        JOIN `rentas` ON ((`rentas`.`idarrendatario` = `arrendatarios`.`idarrendatario`)))
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
            idusuario INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            contraseña TEXT NOT NULL,
            alias TEXT NOT NULL,
            permiso TEXT NOT NULL,
            rol TEXT,      
            feccreacion TEXT,
            status TEXT DEFAULT "Activo"
        )
    ''')



    

    # #c1=conn.cursor()
    # cursor.execute('''
    #     insert into rentas(fecha, monto, idarrendatario, idlocal, notas) 
    #     values("2024-10-02", 2000,	2,	3,	"Ninguna")
    # ''')


    # c2=conn.cursor()
    # dataloc = [
    #     ("Local 1 Libramiento explanada","Libramiento explanada","Domiciliario","Ninguna"),
    #     ("Local 2 Libramiento lado vecino","Hidalgo 36 A","Domiciliario","Ninguna"),
	#     ("Local 3 Libramiento lado libramiento","Hidalgo 36 B","Domiciliario","Ninguna"),
	#     ("PB Calle Central P.B.","Calle Central Poniente 217 P.B.","Domiciliario","Ninguna"),
	#     ("PA Calle Central P.A.","Calle Central Poniente 217 P.A.","Domiciliario","Ninguna"),
	#     ("Rústico Libramiento","Rústico Libramiento ","No aplica","Ninguna")
	    
    # ]
    
    # cursor.executemany ('''
    #     insert into locales(local, direccion, tipoCFE, notas) 
    #     values(?,?,?,?)''', dataloc)


    # c3=conn.cursor()
    # dataarr = [
    #     ("Ruperto Olán Ramos","Desconocida","9613013575","2024-08-01","Activo"),
    #     ("José Román","Desconocida","9612176451","2022-02-01","Activo"),
    #     ("Leslie María Penagos Orlayneta","Calle Central 217, PA","9921052037","2021-01-01","Activo"),
    #     ("C.P. Sandro","Desconocida","9612951337","2023-08-01","Inactivo"),
    #     ("Carlita","Desconocida","9622278796","2024-10-05","Activo"),
    #     ("Helidegner Moguel","Desconocida","9614527965","2020-03-15","Activo"),
    #     ("Fabricio Lira","Desconocida","9612881296","2021-05-15","Activo")
    # ]

    # cursor.executemany ('''
    #     insert into arrendatarios(nombre, direccion, telefono, feccontrato, status) 
    #     values(?,?,?,?,?)''', dataarr)

   
    #c4=conn.cursor()
    #dataarr = [
    #     ("adan","pass2025","ñeps","total","admin","2025-03-08","Activo"),
    #     ("alis","pass2025","donat","mantenimiento","user","2025-03-08","Activo"),
    #     ("luis","pass2025","droke","restringido","guess","2025-03-08","Activo")
         
    #] 

    #cursor.executemany ('''
    #     insert into usuarios(usuario, contraseña, alias, permiso, rol, feccreacion, status) 
    #     values(?,?,?,?,?,?,?)''', dataarr)

    #conn.commit()

    conn.commit()
    conn.close()









#*******************************************************************************************
#DATA***************************************************************************************
#INDEX PRINCIPAL
# Get all rentas from the databse
def get_rentas_actuales():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    sql='''SELECT rentas.idrenta AS Id, arrendatarios.nombre AS Nombre, rentas.fecha AS Fecha,
        rentas.monto AS Monto, rentas.notas AS Notas
        FROM (arrendatarios JOIN rentas ON ((rentas.idarrendatario = arrendatarios.idarrendatario))) 
        WHERE strftime('%m', Fecha) = strftime('%m', 'now') AND strftime('%Y', Fecha) = strftime('%Y', 'now');'''
    cursor.execute(sql) #"SELECT * FROM wrentasactuales WHERE strftime('%m', fecha) = strftime('%m', 'now') AND strftime('%Y', fecha) = strftime('%Y', 'now');")
    wrentas = cursor.fetchall()
    conn.close()
    return wrentas



def get_alias(usuario, contraseña):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    #sql='''SELECT alias from usuarios where usuario=? and contraseña=?''',(usuario, contraseña)
    cursor.execute('''SELECT alias from usuarios where usuario=? and contraseña=? LIMIT 1''',(usuario, contraseña)) 
    alias = cursor.fetchone()
    conn.close()
    return alias


def get_rol(usuario, contraseña):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    #sql='''SELECT permiso from usuarios where usuario=? and contraseña=?''',(usuario, contraseña)
    cursor.execute('''SELECT rol from usuarios where usuario=? and contraseña=? LIMIT 1''',(usuario, contraseña)) 
    rol = cursor.fetchone()
    conn.close()
    return rol






#RENTAS
#DATA
#********************************************************************************************
def get_rentas():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT * FROM rentas')
    rentas = cursor.fetchall()
    conn.close()
    return rentas



# Add a user to the database
def add_rentas(fecha, monto, idarr, idloc, notas):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''INSERT INTO rentas (fecha, monto, idarrendatario, idlocal, notas) VALUES 
                   (?,?,?,?,?)''',(fecha, monto, idarr, idloc, notas))
    #print(cursor)
    conn.commit()
    conn.close()


# Update user's details
def update_rentas(id, fecha, monto, idarr, idloc, notas):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''UPDATE rentas SET fecha = ?, monto = ?, idarrendatario = ?, idlocal = ?, notas = ? 
                   WHERE idrenta = ?''',(fecha, monto, idarr, idloc, notas, id))
    conn.commit()
    conn.close()


# # Delete a user by ID
def delete_rentas(id):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('DELETE FROM rentas WHERE idrenta = ?', (id,))
    conn.commit()
    conn.close()





#**************************************************************************************************
#LOCALES*******************************************************************************************
#DATA

def get_locales():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT * FROM locales')
    locales = cursor.fetchall()
    conn.close()
    return locales


def get_locales_lista():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT idlocal, local FROM locales order by local')
    locales = cursor.fetchall()
    conn.close()
    return locales


# Delete a user by ID
def delete_local(id):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('DELETE FROM locales WHERE idlocal = ?', (id,))
    conn.commit()
    conn.close()


# Add a user to the database
def add_local(local,direccion,tipocfe,notas):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''INSERT INTO locales (local,direccion,tipocfe,notas) 
                   VALUES (?,?,?,?)''', (local,direccion,tipocfe,notas))
    conn.commit()
    conn.close()

# Update user's details
def update_local(id, local, direccion, tipocfe,notas):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''UPDATE locales SET local = ?, direccion = ?, tipocfe = ?, notas = ? 
                   WHERE idlocal = ?''',(local, direccion, tipocfe,notas,id))
    conn.commit()
    conn.close()






#********************************************************************************************
#********************************************************************************************
#ARRENDATARIOS
#DATA
#********************************************************************************************
def get_arrendatarios():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT * FROM arrendatarios')
    arren = cursor.fetchall()
    conn.close()
    return arren


def get_arrendatarios_lista():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT idarrendatario, nombre FROM arrendatarios where status="Activo" order by nombre')
    arren = cursor.fetchall()
    conn.close()
    return arren


# Add a arrendatario to the database
def add_arrendatario(nombre,direccion,telefono,feccontrato,status):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''INSERT INTO arrendatarios (nombre,direccion,telefono,feccontrato,status) 
                   VALUES (?,?,?,?,?)''', (nombre,direccion,telefono,feccontrato,status))
    conn.commit()
    conn.close()


# Update uarrendatario details
def update_arrendatario(id, nombre, direccion, telefono,feccontrato,status):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('UPDATE arrendatarios SET nombre = ?, direccion = ?, telefono = ?, feccontrato = ?, status = ? WHERE idarrendatario = ?',(nombre, direccion, telefono,feccontrato,status,id))
    conn.commit()
    conn.close()


# Delete a arrendatario by ID
def delete_arrendatario(id):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('DELETE FROM arrendatarios WHERE idarrendatario = ?', (id,))
    conn.commit()
    conn.close()




#***********************************************************************************************
#USERS:  data
#**********************************************************************************************
def get_users():
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('SELECT * FROM usuarios')
    users = cursor.fetchall()
    conn.close()
    return users


# Add a arrendatario to the database
def add_user_sql(usuario,contraseña,alias,permiso,rol,feccreacion,status):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('''INSERT INTO usuarios (usuario,contraseña,alias,permiso,rol,feccreacion,status) 
                   VALUES (?,?,?,?,?,?,?)''', (usuario,contraseña,alias,permiso,rol,feccreacion,status))
    conn.commit()
    conn.close()


# Update uarrendatario details
def update_user_sql(id, usuario, contraseña, alias,permiso,rol,feccreacion,status):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('UPDATE usuarios SET usuario = ?, contraseña = ?, alias = ?, permiso = ?, rol = ?, feccreacion= ?, status= ? WHERE idusuario = ?' ,(usuario, contraseña, alias,permiso,rol,feccreacion,status,id))
    conn.commit()
    conn.close()







# Delete a user by ID
def delete_user_sql(id):
    conn=sqlite3.connect(DB_path)
    cursor=conn.cursor()
    cursor.execute('DELETE FROM usuarios WHERE idusuario = ?', (id,))
    conn.commit()
    conn.close()

