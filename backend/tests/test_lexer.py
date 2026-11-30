from app.lenguaje.lexer import analizar_lexico
from app.lenguaje.tokens import TipoToken as T


def tipos(codigo):
    tokens, errores = analizar_lexico(codigo)
    assert errores == []
    return [t.tipo for t in tokens]


def test_comando_simple():
    assert tipos("ENCENDER led1") == [T.ENCENDER, T.IDENTIFICADOR, T.FIN]


def test_palabras_reservadas_sin_importar_mayusculas():
    assert tipos("encender Led1") == [T.ENCENDER, T.IDENTIFICADOR, T.FIN]
    tokens, _ = analizar_lexico("encender Led1")
    assert tokens[1].valor == "led1"


def test_condicional_completo():
    assert tipos("SI led1 == ENCENDIDO ENTONCES APAGAR led1") == [
        T.SI, T.IDENTIFICADOR, T.OP_REL, T.ESTADO, T.ENTONCES, T.APAGAR, T.IDENTIFICADOR, T.FIN,
    ]


def test_numeros_cadenas_y_operadores():
    tokens, errores = analizar_lexico('AJUSTAR temperatura A -3.5\nNOTIFICAR "Hola mundo" >= <= != < >')
    assert errores == []
    assert tokens[3].tipo == T.NUMERO and tokens[3].valor == -3.5
    assert tokens[6].tipo == T.CADENA and tokens[6].valor == "Hola mundo"
    assert [t.lexema for t in tokens if t.tipo == T.OP_REL] == [">=", "<=", "!=", "<", ">"]


def test_comentarios_y_lineas():
    tokens, _ = analizar_lexico("# comentario\nENCENDER led1 # otro\nAPAGAR led1")
    assert [t.tipo for t in tokens] == [
        T.SALTO_LINEA, T.ENCENDER, T.IDENTIFICADOR, T.SALTO_LINEA, T.APAGAR, T.IDENTIFICADOR, T.FIN,
    ]
    assert tokens[4].linea == 3


def test_error_caracter_no_reconocido():
    _, errores = analizar_lexico("ENCENDER led1@")
    assert len(errores) == 1
    assert errores[0].etapa == "lexico"
    assert "'@' no reconocido" in errores[0].mensaje
    assert (errores[0].linea, errores[0].columna) == (1, 14)


def test_error_cadena_sin_cerrar():
    _, errores = analizar_lexico('NOTIFICAR "hola')
    assert "sin cerrar" in errores[0].mensaje


def test_error_operador_incompleto():
    _, errores = analizar_lexico("SI led1 = ENCENDIDO ENTONCES APAGAR led1")
    assert "Operador incompleto" in errores[0].mensaje


def test_error_numero_mal_formado():
    _, errores = analizar_lexico("REPETIR 3x VECES ENCENDER led1")
    assert "mal formado" in errores[0].mensaje


def test_reporta_todos_los_errores():
    _, errores = analizar_lexico("ENCENDER led1@\nAPAGAR led2$")
    assert [e.linea for e in errores] == [1, 2]
