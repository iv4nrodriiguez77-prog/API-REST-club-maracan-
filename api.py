from flask import Blueprint, jsonify, request
from Modelo.Dao import (
    db, Equipo, Reserva, Usuario, Cancha, Pago,
    Evento, InscripcionEvento, Arbitro, ArbitroEvento
)
from datetime import datetime

api = Blueprint('api', __name__, url_prefix='/api')


# ===================== HELPERS =====================

def _parse_dt(valor):
    """Convierte 'YYYY-MM-DDTHH:MM' o 'YYYY-MM-DD HH:MM:SS' a datetime."""
    if not valor:
        return None
    return datetime.fromisoformat(str(valor).replace(' ', 'T'))


# ===================== SERIALIZADORES =====================

def serial_usuario(u):
    return {
        'idUsuario': u.idUsuario,
        'nombre': u.nombre,
        'correo': u.correo,
        'status': u.status,
        'rol': u.rol
    }

def serial_cancha(c):
    return {
        'id_cancha': c.id_cancha,
        'nombre': c.nombre,
        'precio_hora': c.precio_hora
    }

def serial_equipo(e):
    return {
        'id_equipos_torneo': e.id_equipos_torneo,
        'nombreEquipo': e.nombreEquipo,
        'nombre': e.nombre,
        'cantidadJugadores': e.cantidadJugadores,
        'telefono': e.telefono,
        'status': e.status,
        'escudo': e.escudo
    }

def serial_reserva(r):
    return {
        'id_reservas_cancha': r.id_reservas_cancha,
        'nombre': r.nombre,
        'fecha': str(r.fecha) if r.fecha else None,
        'hora': str(r.hora) if r.hora else None,
        'duracion_horas': r.duracion_horas,
        'telefono': r.telefono,
        'status': r.status,
        'idUsuario': r.idUsuario,
        'id_cancha': r.id_cancha
    }

def serial_pago(p):
    return {
        'id_pago': p.id_pago,
        'id_reservas_cancha': p.id_reservas_cancha,
        'monto': p.monto,
        'metodo_pago': p.metodo_pago,
        'estatus_pago': p.estatus_pago,
        'referencia_segura': p.referencia_segura,
        'fecha_pago': str(p.fecha_pago) if p.fecha_pago else None
    }

def serial_evento(e):
    return {
        'id_evento': e.id_evento,
        'nombre_evento': e.nombre_evento,
        'descripcion': e.descripcion,
        'fecha_inicio': str(e.fecha_inicio) if e.fecha_inicio else None,
        'fecha_fin': str(e.fecha_fin) if e.fecha_fin else None,
        'organizador': e.organizador,
        'id_cancha': e.id_cancha
    }

def serial_arbitro(a):
    return {
        'idArbitro': a.idArbitro,
        'nombre': a.nombre,
        'apellido': a.apellido,
        'telefono': a.telefono,
        'correo': a.correo,
        'categoria': a.categoria,
        'disponibilidad': a.disponibilidad,
        'status': a.status
    }

def serial_inscripcion(i):
    return {
        'id_inscripcion': i.id_inscripcion,
        'id_evento': i.id_evento,
        'id_equipos_torneo': i.id_equipos_torneo,
        'fecha_inscripcion': str(i.fecha_inscripcion) if i.fecha_inscripcion else None
    }

def serial_arbitro_evento(ae):
    return {
        'id': ae.id,
        'id_arbitro': ae.id_arbitro,
        'id_evento': ae.id_evento
    }


# ===================== LOGIN (para Angular) =====================

@api.route('/login', methods=['POST'])
def login_api():
    data = request.get_json() or {}
    correo = data.get('correo')
    contrasena = data.get('contrasena')
    u = Usuario.query.filter_by(correo=correo).first()
    if u and u.contrasena == contrasena:
        return jsonify({'ok': True, 'usuario': serial_usuario(u)})
    return jsonify({'ok': False, 'error': 'Credenciales incorrectas'}), 401


# ===================== USUARIOS =====================

@api.route('/usuarios', methods=['GET'])
def get_usuarios():
    return jsonify([serial_usuario(u) for u in Usuario.query.all()])

@api.route('/usuarios/<int:id>', methods=['GET'])
def get_usuario(id):
    u = Usuario.query.get(id)
    if not u:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_usuario(u))

@api.route('/usuarios', methods=['POST'])
def crear_usuario():
    data = request.get_json()
    u = Usuario(
        nombre=data.get('nombre'),
        correo=data.get('correo'),
        contrasena=data.get('contrasena'),
        rol=data.get('rol', 'cliente'),
        status=data.get('status', 'Activo')
    )
    db.session.add(u)
    db.session.commit()
    return jsonify(serial_usuario(u)), 201

@api.route('/usuarios/<int:id>', methods=['PUT'])
def editar_usuario(id):
    u = Usuario.query.get(id)
    if not u:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    u.nombre = data.get('nombre', u.nombre)
    u.correo = data.get('correo', u.correo)
    if data.get('contrasena'):
        u.contrasena = data['contrasena']
    u.rol = data.get('rol', u.rol)
    u.status = data.get('status', u.status)
    db.session.commit()
    return jsonify(serial_usuario(u))

@api.route('/usuarios/<int:id>', methods=['DELETE'])
def eliminar_usuario(id):
    u = Usuario.query.get(id)
    if not u:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(u)
    db.session.commit()
    return jsonify({'mensaje': 'Usuario eliminado'})


# ===================== CANCHAS =====================

@api.route('/canchas', methods=['GET'])
def get_canchas():
    return jsonify([serial_cancha(c) for c in Cancha.query.all()])

@api.route('/canchas/<int:id>', methods=['GET'])
def get_cancha(id):
    c = Cancha.query.get(id)
    if not c:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_cancha(c))

@api.route('/canchas', methods=['POST'])
def crear_cancha():
    data = request.get_json()
    c = Cancha(
        nombre=data.get('nombre'),
        precio_hora=data.get('precio_hora')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify(serial_cancha(c)), 201

@api.route('/canchas/<int:id>', methods=['PUT'])
def editar_cancha(id):
    c = Cancha.query.get(id)
    if not c:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    c.nombre = data.get('nombre', c.nombre)
    c.precio_hora = data.get('precio_hora', c.precio_hora)
    db.session.commit()
    return jsonify(serial_cancha(c))

@api.route('/canchas/<int:id>', methods=['DELETE'])
def eliminar_cancha(id):
    c = Cancha.query.get(id)
    if not c:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(c)
    db.session.commit()
    return jsonify({'mensaje': 'Cancha eliminada'})


# ===================== EQUIPOS =====================

@api.route('/equipos', methods=['GET'])
def get_equipos():
    return jsonify([serial_equipo(e) for e in Equipo.query.all()])

@api.route('/equipos/<int:id>', methods=['GET'])
def get_equipo(id):
    e = Equipo.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_equipo(e))

@api.route('/equipos', methods=['POST'])
def crear_equipo():
    data = request.get_json()
    e = Equipo(
        nombreEquipo=data.get('nombreEquipo'),
        nombre=data.get('nombre'),
        cantidadJugadores=data.get('cantidadJugadores'),
        telefono=data.get('telefono'),
        escudo=data.get('escudo', ''),
        status=data.get('status', 'Activo')
    )
    db.session.add(e)
    db.session.commit()
    return jsonify(serial_equipo(e)), 201

@api.route('/equipos/<int:id>', methods=['PUT'])
def editar_equipo(id):
    e = Equipo.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    e.nombreEquipo = data.get('nombreEquipo', e.nombreEquipo)
    e.nombre = data.get('nombre', e.nombre)
    e.cantidadJugadores = data.get('cantidadJugadores', e.cantidadJugadores)
    e.telefono = data.get('telefono', e.telefono)
    e.escudo = data.get('escudo', e.escudo)
    e.status = data.get('status', e.status)
    db.session.commit()
    return jsonify(serial_equipo(e))

@api.route('/equipos/<int:id>', methods=['DELETE'])
def eliminar_equipo(id):
    e = Equipo.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(e)
    db.session.commit()
    return jsonify({'mensaje': 'Equipo eliminado'})


# ===================== RESERVAS =====================

@api.route('/reservas', methods=['GET'])
def get_reservas():
    return jsonify([serial_reserva(r) for r in Reserva.query.all()])

@api.route('/reservas/<int:id>', methods=['GET'])
def get_reserva(id):
    r = Reserva.query.get(id)
    if not r:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_reserva(r))

@api.route('/reservas', methods=['POST'])
def crear_reserva():
    data = request.get_json()
    r = Reserva(
        nombre=data.get('nombre'),
        fecha=data.get('fecha'),
        hora=data.get('hora'),
        duracion_horas=data.get('duracion_horas'),
        telefono=data.get('telefono'),
        status=data.get('status', 'Activo'),
        idUsuario=data.get('idUsuario'),
        id_cancha=data.get('id_cancha')
    )
    db.session.add(r)
    db.session.commit()
    return jsonify(serial_reserva(r)), 201

@api.route('/reservas/<int:id>', methods=['PUT'])
def editar_reserva(id):
    r = Reserva.query.get(id)
    if not r:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    r.nombre = data.get('nombre', r.nombre)
    r.fecha = data.get('fecha', r.fecha)
    r.hora = data.get('hora', r.hora)
    r.duracion_horas = data.get('duracion_horas', r.duracion_horas)
    r.telefono = data.get('telefono', r.telefono)
    r.status = data.get('status', r.status)
    r.idUsuario = data.get('idUsuario', r.idUsuario)
    r.id_cancha = data.get('id_cancha', r.id_cancha)
    db.session.commit()
    return jsonify(serial_reserva(r))

@api.route('/reservas/<int:id>', methods=['DELETE'])
def eliminar_reserva(id):
    r = Reserva.query.get(id)
    if not r:
        return jsonify({'error': 'No encontrado'}), 404
    Pago.query.filter_by(id_reservas_cancha=r.id_reservas_cancha).delete()
    db.session.delete(r)
    db.session.commit()
    return jsonify({'mensaje': 'Reserva eliminada'})


# ===================== PAGOS =====================

@api.route('/pagos', methods=['GET'])
def get_pagos():
    return jsonify([serial_pago(p) for p in Pago.query.all()])

@api.route('/pagos/<int:id>', methods=['GET'])
def get_pago(id):
    p = Pago.query.get(id)
    if not p:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_pago(p))

@api.route('/pagos', methods=['POST'])
def crear_pago():
    data = request.get_json()
    p = Pago(
        id_reservas_cancha=data.get('id_reservas_cancha'),
        monto=data.get('monto'),
        metodo_pago=data.get('metodo_pago'),
        estatus_pago=data.get('estatus_pago'),
        referencia_segura=data.get('referencia_segura'),
        fecha_pago=_parse_dt(data.get('fecha_pago')) or datetime.now()
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(serial_pago(p)), 201

@api.route('/pagos/<int:id>', methods=['PUT'])
def editar_pago(id):
    p = Pago.query.get(id)
    if not p:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    p.id_reservas_cancha = data.get('id_reservas_cancha', p.id_reservas_cancha)
    p.monto = data.get('monto', p.monto)
    p.metodo_pago = data.get('metodo_pago', p.metodo_pago)
    p.estatus_pago = data.get('estatus_pago', p.estatus_pago)
    p.referencia_segura = data.get('referencia_segura', p.referencia_segura)
    if data.get('fecha_pago'):
        p.fecha_pago = _parse_dt(data['fecha_pago'])
    db.session.commit()
    return jsonify(serial_pago(p))

@api.route('/pagos/<int:id>', methods=['DELETE'])
def eliminar_pago(id):
    p = Pago.query.get(id)
    if not p:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({'mensaje': 'Pago eliminado'})


# ===================== EVENTOS =====================

@api.route('/eventos', methods=['GET'])
def get_eventos():
    return jsonify([serial_evento(e) for e in Evento.query.all()])

@api.route('/eventos/<int:id>', methods=['GET'])
def get_evento(id):
    e = Evento.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_evento(e))

@api.route('/eventos', methods=['POST'])
def crear_evento():
    data = request.get_json()
    e = Evento(
        nombre_evento=data.get('nombre_evento'),
        descripcion=data.get('descripcion'),
        fecha_inicio=_parse_dt(data.get('fecha_inicio')),
        fecha_fin=_parse_dt(data.get('fecha_fin')),
        organizador=data.get('organizador'),
        id_cancha=data.get('id_cancha')
    )
    db.session.add(e)
    db.session.commit()
    return jsonify(serial_evento(e)), 201

@api.route('/eventos/<int:id>', methods=['PUT'])
def editar_evento(id):
    e = Evento.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    e.nombre_evento = data.get('nombre_evento', e.nombre_evento)
    e.descripcion = data.get('descripcion', e.descripcion)
    if data.get('fecha_inicio'):
        e.fecha_inicio = _parse_dt(data['fecha_inicio'])
    if data.get('fecha_fin'):
        e.fecha_fin = _parse_dt(data['fecha_fin'])
    e.organizador = data.get('organizador', e.organizador)
    e.id_cancha = data.get('id_cancha', e.id_cancha)
    db.session.commit()
    return jsonify(serial_evento(e))

@api.route('/eventos/<int:id>', methods=['DELETE'])
def eliminar_evento(id):
    e = Evento.query.get(id)
    if not e:
        return jsonify({'error': 'No encontrado'}), 404
    InscripcionEvento.query.filter_by(id_evento=id).delete()
    ArbitroEvento.query.filter_by(id_evento=id).delete()
    db.session.delete(e)
    db.session.commit()
    return jsonify({'mensaje': 'Evento eliminado'})


# ===================== ÁRBITROS =====================

@api.route('/arbitros', methods=['GET'])
def get_arbitros():
    return jsonify([serial_arbitro(a) for a in Arbitro.query.all()])

@api.route('/arbitros/<int:id>', methods=['GET'])
def get_arbitro(id):
    a = Arbitro.query.get(id)
    if not a:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_arbitro(a))

@api.route('/arbitros', methods=['POST'])
def crear_arbitro():
    data = request.get_json()
    a = Arbitro(
        nombre=data.get('nombre'),
        apellido=data.get('apellido'),
        telefono=data.get('telefono'),
        correo=data.get('correo'),
        categoria=data.get('categoria'),
        disponibilidad=data.get('disponibilidad', 'Disponible'),
        status=data.get('status', 'Activo')
    )
    db.session.add(a)
    db.session.commit()
    return jsonify(serial_arbitro(a)), 201

@api.route('/arbitros/<int:id>', methods=['PUT'])
def editar_arbitro(id):
    a = Arbitro.query.get(id)
    if not a:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    a.nombre = data.get('nombre', a.nombre)
    a.apellido = data.get('apellido', a.apellido)
    a.telefono = data.get('telefono', a.telefono)
    a.correo = data.get('correo', a.correo)
    a.categoria = data.get('categoria', a.categoria)
    a.disponibilidad = data.get('disponibilidad', a.disponibilidad)
    a.status = data.get('status', a.status)
    db.session.commit()
    return jsonify(serial_arbitro(a))

@api.route('/arbitros/<int:id>', methods=['DELETE'])
def eliminar_arbitro(id):
    a = Arbitro.query.get(id)
    if not a:
        return jsonify({'error': 'No encontrado'}), 404
    ArbitroEvento.query.filter_by(id_arbitro=id).delete()
    db.session.delete(a)
    db.session.commit()
    return jsonify({'mensaje': 'Árbitro eliminado'})


# ===================== INSCRIPCIONES =====================

@api.route('/inscripciones', methods=['GET'])
def get_inscripciones():
    return jsonify([serial_inscripcion(i) for i in InscripcionEvento.query.all()])

@api.route('/inscripciones/<int:id>', methods=['GET'])
def get_inscripcion(id):
    i = InscripcionEvento.query.get(id)
    if not i:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_inscripcion(i))

@api.route('/inscripciones', methods=['POST'])
def crear_inscripcion():
    data = request.get_json()
    existe = InscripcionEvento.query.filter_by(
        id_evento=data.get('id_evento'),
        id_equipos_torneo=data.get('id_equipos_torneo')
    ).first()
    if existe:
        return jsonify({'error': 'Este equipo ya está inscrito en este evento'}), 409
    ins = InscripcionEvento(
        id_evento=data.get('id_evento'),
        id_equipos_torneo=data.get('id_equipos_torneo')
    )
    db.session.add(ins)
    db.session.commit()
    return jsonify(serial_inscripcion(ins)), 201

@api.route('/inscripciones/<int:id>', methods=['PUT'])
def editar_inscripcion(id):
    ins = InscripcionEvento.query.get(id)
    if not ins:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    ins.id_evento = data.get('id_evento', ins.id_evento)
    ins.id_equipos_torneo = data.get('id_equipos_torneo', ins.id_equipos_torneo)
    db.session.commit()
    return jsonify(serial_inscripcion(ins))

@api.route('/inscripciones/<int:id>', methods=['DELETE'])
def eliminar_inscripcion(id):
    ins = InscripcionEvento.query.get(id)
    if not ins:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(ins)
    db.session.commit()
    return jsonify({'mensaje': 'Inscripción eliminada'})


# ===================== ÁRBITROS-EVENTOS (asignaciones) =====================

@api.route('/arbitros_eventos', methods=['GET'])
def get_arbitros_eventos():
    return jsonify([serial_arbitro_evento(ae) for ae in ArbitroEvento.query.all()])

@api.route('/arbitros_eventos/<int:id>', methods=['GET'])
def get_arbitro_evento(id):
    ae = ArbitroEvento.query.get(id)
    if not ae:
        return jsonify({'error': 'No encontrado'}), 404
    return jsonify(serial_arbitro_evento(ae))

@api.route('/arbitros_eventos', methods=['POST'])
def crear_arbitro_evento():
    data = request.get_json()
    existe = ArbitroEvento.query.filter_by(
        id_arbitro=data.get('id_arbitro'),
        id_evento=data.get('id_evento')
    ).first()
    if existe:
        return jsonify({'error': 'Ese árbitro ya está asignado a este evento'}), 409
    ae = ArbitroEvento(
        id_arbitro=data.get('id_arbitro'),
        id_evento=data.get('id_evento')
    )
    db.session.add(ae)
    db.session.commit()
    return jsonify(serial_arbitro_evento(ae)), 201

@api.route('/arbitros_eventos/<int:id>', methods=['PUT'])
def editar_arbitro_evento(id):
    ae = ArbitroEvento.query.get(id)
    if not ae:
        return jsonify({'error': 'No encontrado'}), 404
    data = request.get_json()
    ae.id_arbitro = data.get('id_arbitro', ae.id_arbitro)
    ae.id_evento = data.get('id_evento', ae.id_evento)
    db.session.commit()
    return jsonify(serial_arbitro_evento(ae))

@api.route('/arbitros_eventos/<int:id>', methods=['DELETE'])
def eliminar_arbitro_evento(id):
    ae = ArbitroEvento.query.get(id)
    if not ae:
        return jsonify({'error': 'No encontrado'}), 404
    db.session.delete(ae)
    db.session.commit()
    return jsonify({'mensaje': 'Asignación eliminada'})
