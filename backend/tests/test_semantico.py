from app.lenguaje.lexer import analizar_lexico
from app.lenguaje.parser import analizar_sintactico
from app.semantica.analizador import analizar_semantico


def semantico(codigo, tabla):
    tokens, _ = analizar_lexico(codigo)
    prog, errores = analizar_sintactico(tokens)
    assert errores == []
    return analizar_semantico(prog, tabla)


def test_tabla_de_simbolos(tabla):
    led = tabla.buscar("led1")
    assert led.tipo == "LUZ"
    assert led.operaciones == ["ENCENDER", "APAGAR", "CONSULTAR"]
    assert tabla.buscar("alarma1").operaciones == ["ACTIVAR", "DESACTIVAR", "CONSULTAR"]
    assert len(tabla.todos()) >= 3


def test_accion_semantica_construye_instruccion(tabla):
    internas, errores = semantico("ENCENDER led1", tabla)
    assert errores == []
    assert internas[0] == {
        "tipo": "CONTROL_DISPOSITIVO", "operacion": "ENCENDER", "dispositivo": "led1",
        "tipo_dispositivo": "LUZ", "estado_destino": "ENCENDIDO", "linea": 1,
    }


def test_dispositivo_inexistente(tabla):
    _, errores = semantico("ENCENDER dispositivo99", tabla)
    assert errores[0].categoria == "DISPOSITIVO_NO_DECLARADO"


def test_sugerencia_de_nombre(tabla):
    _, errores = semantico("ENCENDER led3", tabla)
    assert "¿Quisiste decir" in errores[0].mensaje


def test_operacion_incompatible(tabla):
    _, errores = semantico("ENCENDER alarma1", tabla)
    assert errores[0].categoria == "OPERACION_INCOMPATIBLE"
    _, errores = semantico("ABRIR led1", tabla)
    assert errores[0].categoria == "OPERACION_INCOMPATIBLE"


def test_tipos_en_condicion(tabla):
    _, errores = semantico("SI led1 == 30 ENTONCES APAGAR led1", tabla)
    assert errores[0].categoria == "TIPOS_INCOMPATIBLES"
    _, errores = semantico("SI temperatura == ENCENDIDO ENTONCES APAGAR led1", tabla)
    assert errores[0].categoria == "TIPOS_INCOMPATIBLES"
    _, errores = semantico("SI led1 == ABIERTA ENTONCES APAGAR led1", tabla)
    assert errores[0].categoria == "ESTADO_INVALIDO"
    _, errores = semantico("SI led1 > ENCENDIDO ENTONCES APAGAR led1", tabla)
    assert errores[0].categoria == "OPERADOR_INVALIDO"


def test_condicion_valida(tabla):
    internas, errores = semantico("SI temperatura > 30 ENTONCES ENCENDER ventilador1", tabla)
    assert errores == []
    assert internas[0]["tipo"] == "CONDICIONAL"
    assert internas[0]["condicion"]["tipo_valor"] == "NUMERO"


def test_correo_invalido(tabla):
    _, errores = semantico('ENVIAR CORREO A "no-es-correo" MENSAJE "hola"', tabla)
    assert errores[0].categoria == "CORREO_INVALIDO"


def test_mensaje_vacio(tabla):
    _, errores = semantico('NOTIFICAR "   "', tabla)
    assert errores[0].categoria == "MENSAJE_VACIO"


def test_ajuste_fuera_de_rango(tabla):
    _, errores = semantico("AJUSTAR temperatura A 500", tabla)
    assert errores[0].categoria == "VALOR_FUERA_DE_RANGO"
    _, errores = semantico("AJUSTAR led1 A 5", tabla)
    assert errores[0].categoria == "OPERACION_INCOMPATIBLE"


def test_repeticiones_invalidas(tabla):
    _, errores = semantico("REPETIR 0 VECES ENCENDER led1", tabla)
    assert errores[0].categoria == "REPETICIONES_INVALIDAS"
    _, errores = semantico("REPETIR 2.5 VECES ENCENDER led1", tabla)
    assert errores[0].categoria == "REPETICIONES_INVALIDAS"


def test_reporta_todos_los_errores(tabla):
    _, errores = semantico("ENCENDER x\nENCENDER alarma1\nENCENDER led1", tabla)
    assert [e.linea for e in errores] == [1, 2]
