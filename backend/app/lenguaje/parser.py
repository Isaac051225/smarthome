"""Analizador sintáctico descendente recursivo (LL(1)).

Cada regla de la gramática (ver docs/DOCUMENTACION_TECNICA.md) es un
método. Con un solo token de anticipación se decide qué producción usar.

Recuperación de errores en "modo pánico": al encontrar un error se
registra, se descartan tokens hasta el siguiente salto de línea y se
continúa con la siguiente instrucción. Así se reportan todos los errores
de un programa de varias líneas de una sola vez.
"""
from ..errores import ErrorCompilacion
from . import ast
from .tokens import COMANDOS_CONTROL, TipoToken, Token

T = TipoToken


class _ErrorSintactico(Exception):
    def __init__(self, error: ErrorCompilacion):
        self.error = error


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errores: list[ErrorCompilacion] = []

    # --- utilidades -------------------------------------------------------
    @property
    def actual(self) -> Token:
        return self.tokens[self.pos]

    def _avanzar(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.tipo != T.FIN:
            self.pos += 1
        return tok

    def _describir(self, tok: Token) -> str:
        if tok.tipo == T.FIN:
            return "el fin del programa"
        if tok.tipo == T.SALTO_LINEA:
            return "el fin de la línea"
        return f"'{tok.lexema}'"

    def _fallar(self, mensaje: str, tok: Token | None = None, categoria: str = "") -> None:
        tok = tok or self.actual
        raise _ErrorSintactico(
            ErrorCompilacion("sintactico", mensaje, tok.linea, tok.columna, categoria)
        )

    def _esperar(self, tipo: TipoToken, descripcion: str, categoria: str = "TOKEN_ESPERADO") -> Token:
        if self.actual.tipo != tipo:
            self._fallar(
                f"Se esperaba {descripcion}, se encontró {self._describir(self.actual)}.",
                categoria=categoria,
            )
        return self._avanzar()

    def _sincronizar(self) -> None:
        while self.actual.tipo not in (T.SALTO_LINEA, T.FIN):
            self._avanzar()

    # --- programa = { SALTO } [ instruccion { SALTO { SALTO } instruccion } ] { SALTO } FIN
    def parsear(self) -> tuple[ast.Programa, list[ErrorCompilacion]]:
        programa = ast.Programa(linea=1)
        while self.actual.tipo != T.FIN:
            if self.actual.tipo == T.SALTO_LINEA:
                self._avanzar()
                continue
            try:
                instr = self._instruccion()
                if self.actual.tipo not in (T.SALTO_LINEA, T.FIN):
                    self._fallar(
                        f"Se esperaba el fin de la línea, se encontró {self._describir(self.actual)}.",
                        categoria="TOKEN_SOBRANTE",
                    )
                programa.instrucciones.append(instr)
            except _ErrorSintactico as e:
                self.errores.append(e.error)
                self._sincronizar()
        return programa, self.errores

    # --- instruccion ------------------------------------------------------
    def _instruccion(self) -> ast.Nodo:
        tok = self.actual
        if tok.tipo in COMANDOS_CONTROL:
            return self._control()
        if tok.tipo == T.CONSULTAR:
            return self._consultar()
        if tok.tipo == T.LISTAR:
            return self._listar()
        if tok.tipo == T.AJUSTAR:
            return self._ajustar()
        if tok.tipo == T.NOTIFICAR:
            return self._notificar()
        if tok.tipo == T.ENVIAR:
            return self._enviar_correo()
        if tok.tipo == T.SI:
            return self._condicional()
        if tok.tipo == T.REPETIR:
            return self._repetir()
        if tok.tipo == T.IDENTIFICADOR:
            self._fallar(f"Instrucción desconocida '{tok.lexema}'.", categoria="INSTRUCCION_DESCONOCIDA")
        self._fallar(
            f"Se esperaba una instrucción, se encontró {self._describir(tok)}.",
            categoria="INSTRUCCION_DESCONOCIDA",
        )

    def _id_dispositivo(self, comando: str) -> Token:
        return self._esperar(
            T.IDENTIFICADOR,
            f"un identificador de dispositivo después de '{comando}'",
            categoria="FALTA_IDENTIFICADOR",
        )

    # control = ( ENCENDER | APAGAR | ACTIVAR | DESACTIVAR | ABRIR | CERRAR ) IDENTIFICADOR
    def _control(self) -> ast.ComandoControl:
        cmd = self._avanzar()
        disp = self._id_dispositivo(cmd.tipo.value)
        return ast.ComandoControl(cmd.linea, cmd.tipo.value, disp.valor)

    # consultar = CONSULTAR IDENTIFICADOR
    def _consultar(self) -> ast.Consultar:
        cmd = self._avanzar()
        disp = self._id_dispositivo("CONSULTAR")
        return ast.Consultar(cmd.linea, disp.valor)

    # listar = LISTAR DISPOSITIVOS
    def _listar(self) -> ast.Listar:
        cmd = self._avanzar()
        self._esperar(T.DISPOSITIVOS, "la palabra 'DISPOSITIVOS' después de 'LISTAR'")
        return ast.Listar(cmd.linea)

    # ajustar = AJUSTAR IDENTIFICADOR A NUMERO
    def _ajustar(self) -> ast.Ajustar:
        cmd = self._avanzar()
        disp = self._id_dispositivo("AJUSTAR")
        self._esperar(T.A, "la palabra 'A'")
        num = self._esperar(T.NUMERO, "un número")
        return ast.Ajustar(cmd.linea, disp.valor, num.valor)

    # notificar = NOTIFICAR CADENA
    def _notificar(self) -> ast.Notificar:
        cmd = self._avanzar()
        msg = self._esperar(T.CADENA, 'un mensaje entre comillas, p. ej. "Hola"')
        return ast.Notificar(cmd.linea, msg.valor)

    # enviar_correo = ENVIAR CORREO A CADENA MENSAJE CADENA
    def _enviar_correo(self) -> ast.EnviarCorreo:
        cmd = self._avanzar()
        self._esperar(T.CORREO, "la palabra 'CORREO' después de 'ENVIAR'")
        self._esperar(T.A, "la palabra 'A'")
        dest = self._esperar(T.CADENA, "el correo del destinatario entre comillas")
        self._esperar(T.MENSAJE, "la palabra 'MENSAJE'")
        msg = self._esperar(T.CADENA, "el mensaje entre comillas")
        return ast.EnviarCorreo(cmd.linea, dest.valor, msg.valor)

    # condicional = SI condicion ENTONCES instruccion
    def _condicional(self) -> ast.Condicional:
        cmd = self._avanzar()
        cond = self._condicion()
        self._esperar(T.ENTONCES, "la palabra 'ENTONCES'")
        if self.actual.tipo in (T.SALTO_LINEA, T.FIN):
            self._fallar("Se esperaba una instrucción después de 'ENTONCES'.", categoria="FALTA_INSTRUCCION")
        return ast.Condicional(cmd.linea, cond, self._instruccion())

    # condicion = IDENTIFICADOR OP_REL valor
    def _condicion(self) -> ast.Comparacion:
        disp = self._esperar(T.IDENTIFICADOR, "un identificador de dispositivo en la condición",
                             categoria="FALTA_IDENTIFICADOR")
        op = self._esperar(T.OP_REL, "un operador de comparación (==, !=, >, <, >=, <=)")
        return ast.Comparacion(disp.linea, disp.valor, op.valor, self._valor())

    # valor = ESTADO | NUMERO
    def _valor(self) -> ast.Valor:
        tok = self.actual
        if tok.tipo == T.ESTADO:
            self._avanzar()
            return ast.Valor(tok.linea, "ESTADO", tok.valor)
        if tok.tipo == T.NUMERO:
            self._avanzar()
            return ast.Valor(tok.linea, "NUMERO", tok.valor)
        self._fallar(
            f"Se esperaba un estado (ENCENDIDO, APAGADO, ...) o un número, se encontró {self._describir(tok)}."
        )

    # repetir = REPETIR NUMERO VECES instruccion
    def _repetir(self) -> ast.Repetir:
        cmd = self._avanzar()
        n = self._esperar(T.NUMERO, "el número de repeticiones")
        self._esperar(T.VECES, "la palabra 'VECES'")
        if self.actual.tipo in (T.SALTO_LINEA, T.FIN):
            self._fallar("Se esperaba una instrucción después de 'VECES'.", categoria="FALTA_INSTRUCCION")
        return ast.Repetir(cmd.linea, n.valor, self._instruccion())


def analizar_sintactico(tokens: list[Token]) -> tuple[ast.Programa, list[ErrorCompilacion]]:
    return Parser(tokens).parsear()
