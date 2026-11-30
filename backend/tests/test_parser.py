from app.lenguaje import ast
from app.lenguaje.lexer import analizar_lexico
from app.lenguaje.parser import analizar_sintactico


def parsear(codigo):
    tokens, errores = analizar_lexico(codigo)
    assert errores == []
    return analizar_sintactico(tokens)


def test_comando_valido():
    prog, errores = parsear("APAGAR led1")
    assert errores == []
    assert prog.instrucciones == [ast.ComandoControl(1, "APAGAR", "led1")]


def test_falta_identificador():
    _, errores = parsear("APAGAR")
    assert len(errores) == 1
    assert errores[0].etapa == "sintactico"
    assert "Se esperaba un identificador de dispositivo" in errores[0].mensaje


def test_ast_condicional():
    prog, errores = parsear("SI led1 == ENCENDIDO ENTONCES APAGAR led1")
    assert errores == []
    cond = prog.instrucciones[0]
    assert isinstance(cond, ast.Condicional)
    assert cond.condicion.dispositivo == "led1"
    assert cond.condicion.operador == "=="
    assert cond.condicion.valor.valor == "ENCENDIDO"
    assert cond.entonces == ast.ComandoControl(1, "APAGAR", "led1")


def test_ast_a_diccionario():
    prog, _ = parsear("SI temperatura > 30 ENTONCES ENCENDER ventilador1")
    d = prog.to_dict()
    assert d["nodo"] == "Programa"
    assert d["instrucciones"][0]["nodo"] == "Condicional"
    assert d["instrucciones"][0]["entonces"]["operacion"] == "ENCENDER"


def test_todas_las_instrucciones():
    codigo = "\n".join([
        "ENCENDER led1", "APAGAR led1", "ACTIVAR alarma1", "DESACTIVAR alarma1",
        "ABRIR puerta_principal", "CERRAR puerta_principal", "CONSULTAR led1",
        "LISTAR DISPOSITIVOS", "AJUSTAR temperatura A 31", 'NOTIFICAR "Hola"',
        'ENVIAR CORREO A "a@b.com" MENSAJE "Hola"',
        "SI alarma1 == ACTIVADA ENTONCES NOTIFICAR \"Alarma activada\"",
        "REPETIR 2 VECES ENCENDER led2",
    ])
    prog, errores = parsear(codigo)
    assert errores == []
    assert len(prog.instrucciones) == 13


def test_lineas_vacias_permitidas():
    prog, errores = parsear("\n\nENCENDER led1\n\n\nAPAGAR led1\n")
    assert errores == [] and len(prog.instrucciones) == 2


def test_token_sobrante():
    _, errores = parsear("ENCENDER led1 led2")
    assert "fin de la línea" in errores[0].mensaje


def test_instruccion_desconocida():
    _, errores = parsear("PRENDER led1")
    assert "Instrucción desconocida 'PRENDER'" in errores[0].mensaje


def test_listar_sin_dispositivos():
    _, errores = parsear("LISTAR")
    assert "DISPOSITIVOS" in errores[0].mensaje


def test_condicional_incompleto():
    _, errores = parsear("SI led1 == ENCENDIDO")
    assert "ENTONCES" in errores[0].mensaje
    _, errores = parsear("SI led1 == ENCENDIDO ENTONCES")
    assert "después de 'ENTONCES'" in errores[0].mensaje


def test_recuperacion_reporta_varios_errores():
    prog, errores = parsear("ENCENDER\nAPAGAR led1\nCONSULTAR")
    assert [e.linea for e in errores] == [1, 3]
    assert len(prog.instrucciones) == 1
