"""Análisis semántico.

Recorre el AST y, para cada nodo, ejecuta acciones semánticas:

    verificarDispositivo(id)         -> el dispositivo existe en la tabla de símbolos
    verificarOperacion(op, id)       -> la operación es compatible con su tipo
    verificarTipos(condición)        -> el valor comparado es del tipo correcto
    construirInstruccion(...)        -> genera la representación interna (dict)

El resultado es una lista de instrucciones internas ya validadas y
anotadas (con tipo de dispositivo y estado destino), que es la entrada
del generador de código intermedio.
"""
import difflib
import re

from ..errores import ErrorCompilacion
from ..lenguaje import ast
from .tabla_simbolos import TIPOS_DISPOSITIVO, TablaSimbolos

PATRON_CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
MAX_REPETICIONES = 100
MAX_LONGITUD_MENSAJE = 500


class AnalizadorSemantico:
    def __init__(self, tabla: TablaSimbolos):
        self.tabla = tabla
        self.errores: list[ErrorCompilacion] = []

    def _error(self, nodo: ast.Nodo, mensaje: str, categoria: str) -> None:
        self.errores.append(ErrorCompilacion("semantico", mensaje, nodo.linea, 0, categoria))

    # --- acciones semánticas ---------------------------------------------
    def verificar_dispositivo(self, nodo: ast.Nodo, identificador: str):
        simbolo = self.tabla.buscar(identificador)
        if simbolo is None:
            msg = f"El dispositivo '{identificador}' no existe."
            parecidos = difflib.get_close_matches(identificador, [s.identificador for s in self.tabla.todos()], n=1)
            if parecidos:
                msg += f" ¿Quisiste decir '{parecidos[0]}'?"
            self._error(nodo, msg, "DISPOSITIVO_NO_DECLARADO")
        return simbolo

    def verificar_operacion(self, nodo: ast.Nodo, operacion: str, simbolo) -> bool:
        if operacion not in simbolo.operaciones:
            self._error(
                nodo,
                f"Operación incompatible: no se puede {operacion} '{simbolo.identificador}' "
                f"(tipo {simbolo.tipo}). Operaciones permitidas: {', '.join(simbolo.operaciones)}.",
                "OPERACION_INCOMPATIBLE",
            )
            return False
        return True

    # --- recorrido ---------------------------------------------------------
    def analizar(self, programa: ast.Programa) -> tuple[list[dict], list[ErrorCompilacion]]:
        internas = []
        for instr in programa.instrucciones:
            r = self._instruccion(instr)
            if r is not None:
                internas.append(r)
        return internas, self.errores

    def _instruccion(self, n: ast.Nodo) -> dict | None:
        metodo = getattr(self, f"_{type(n).__name__.lower()}")
        return metodo(n)

    def _comandocontrol(self, n: ast.ComandoControl):
        s = self.verificar_dispositivo(n, n.dispositivo)
        if s is None or not self.verificar_operacion(n, n.operacion, s):
            return None
        return {
            "tipo": "CONTROL_DISPOSITIVO",
            "operacion": n.operacion,
            "dispositivo": n.dispositivo,
            "tipo_dispositivo": s.tipo,
            "estado_destino": TIPOS_DISPOSITIVO[s.tipo]["operaciones"][n.operacion],
            "linea": n.linea,
        }

    def _consultar(self, n: ast.Consultar):
        s = self.verificar_dispositivo(n, n.dispositivo)
        if s is None:
            return None
        return {"tipo": "CONSULTA", "dispositivo": n.dispositivo, "tipo_dispositivo": s.tipo, "linea": n.linea}

    def _listar(self, n: ast.Listar):
        return {"tipo": "LISTADO", "linea": n.linea}

    def _ajustar(self, n: ast.Ajustar):
        s = self.verificar_dispositivo(n, n.dispositivo)
        if s is None or not self.verificar_operacion(n, "AJUSTAR", s):
            return None
        minimo, maximo = TIPOS_DISPOSITIVO[s.tipo]["rango"]
        if not (minimo <= n.valor <= maximo):
            self._error(n, f"Valor fuera de rango para '{n.dispositivo}': {n.valor} "
                           f"(permitido de {minimo} a {maximo}).", "VALOR_FUERA_DE_RANGO")
            return None
        return {"tipo": "AJUSTE", "dispositivo": n.dispositivo, "valor": n.valor, "linea": n.linea}

    def _notificar(self, n: ast.Notificar):
        if not n.mensaje.strip():
            self._error(n, "El mensaje de la notificación está vacío.", "MENSAJE_VACIO")
            return None
        if len(n.mensaje) > MAX_LONGITUD_MENSAJE:
            self._error(n, f"El mensaje supera {MAX_LONGITUD_MENSAJE} caracteres.", "MENSAJE_DEMASIADO_LARGO")
            return None
        return {"tipo": "NOTIFICACION", "mensaje": n.mensaje, "linea": n.linea}

    def _enviarcorreo(self, n: ast.EnviarCorreo):
        ok = True
        if not PATRON_CORREO.match(n.destinatario):
            self._error(n, f"El correo '{n.destinatario}' no tiene un formato válido.", "CORREO_INVALIDO")
            ok = False
        if not n.mensaje.strip():
            self._error(n, "El mensaje del correo está vacío.", "MENSAJE_VACIO")
            ok = False
        if not ok:
            return None
        return {"tipo": "CORREO", "destinatario": n.destinatario, "mensaje": n.mensaje, "linea": n.linea}

    def _condicional(self, n: ast.Condicional):
        cond = self._comparacion(n.condicion)
        entonces = self._instruccion(n.entonces)
        if cond is None or entonces is None:
            return None
        return {"tipo": "CONDICIONAL", "condicion": cond, "entonces": entonces, "linea": n.linea}

    def _comparacion(self, c: ast.Comparacion):
        s = self.verificar_dispositivo(c, c.dispositivo)
        if s is None:
            return None
        info = TIPOS_DISPOSITIVO[s.tipo]
        if info["numerico"]:
            if c.valor.tipo != "NUMERO":
                self._error(c, f"Tipos incompatibles: '{c.dispositivo}' es numérico y se comparó "
                               f"con el estado {c.valor.valor}.", "TIPOS_INCOMPATIBLES")
                return None
        else:
            if c.valor.tipo != "ESTADO":
                self._error(c, f"Tipos incompatibles: '{c.dispositivo}' ({s.tipo}) tiene un estado, "
                               f"no se puede comparar con el número {c.valor.valor}.", "TIPOS_INCOMPATIBLES")
                return None
            if c.valor.valor not in info["estados"]:
                self._error(c, f"El estado {c.valor.valor} no es válido para '{c.dispositivo}' ({s.tipo}). "
                               f"Estados válidos: {', '.join(info['estados'])}.", "ESTADO_INVALIDO")
                return None
            if c.operador not in ("==", "!="):
                self._error(c, f"El operador '{c.operador}' solo aplica a valores numéricos; "
                               f"usa == o != para estados.", "OPERADOR_INVALIDO")
                return None
        return {"dispositivo": c.dispositivo, "operador": c.operador,
                "valor": c.valor.valor, "tipo_valor": c.valor.tipo}

    def _repetir(self, n: ast.Repetir):
        ok = True
        if not isinstance(n.veces, int) or not (1 <= n.veces <= MAX_REPETICIONES):
            self._error(n, f"REPETIR requiere un entero entre 1 y {MAX_REPETICIONES}, se recibió {n.veces}.",
                        "REPETICIONES_INVALIDAS")
            ok = False
        cuerpo = self._instruccion(n.cuerpo)
        if not ok or cuerpo is None:
            return None
        return {"tipo": "REPETICION", "veces": n.veces, "cuerpo": cuerpo, "linea": n.linea}


def analizar_semantico(programa: ast.Programa, tabla: TablaSimbolos):
    return AnalizadorSemantico(tabla).analizar(programa)
