"""Analizador léxico (scanner) del lenguaje SmartHome.

Implementado como un autómata finito determinista (AFD) escrito a mano.
Desde el estado inicial, el primer carácter decide a qué sub-autómata se
entra:

    letra o _      -> PALABRA      [A-Za-z0-9_]*      -> reservada / ESTADO / IDENTIFICADOR
    dígito o -d    -> NUMERO       d+ ( . d+ )?
    "              -> CADENA       [^"\\n]* "
    = ! < >        -> OPERADOR     ==  !=  <  <=  >  >=
    \\n            -> SALTO_LINEA
    espacio, \\t   -> se ignora
    #              -> comentario hasta fin de línea
    otro           -> ERROR LÉXICO

Las palabras reservadas no distinguen mayúsculas de minúsculas.
Los identificadores se normalizan a minúsculas.
"""
from ..errores import ErrorCompilacion
from .tokens import ESTADOS, PALABRAS_RESERVADAS, TipoToken, Token


def _es_letra(c: str) -> bool:
    return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"


def _es_digito(c: str) -> bool:
    return "0" <= c <= "9"


class Lexer:
    def __init__(self, codigo: str):
        self.codigo = codigo
        self.pos = 0
        self.linea = 1
        self.columna = 1
        self.tokens: list[Token] = []
        self.errores: list[ErrorCompilacion] = []

    # --- utilidades -------------------------------------------------------
    def _actual(self) -> str:
        return self.codigo[self.pos] if self.pos < len(self.codigo) else ""

    def _siguiente(self) -> str:
        p = self.pos + 1
        return self.codigo[p] if p < len(self.codigo) else ""

    def _avanzar(self) -> str:
        c = self._actual()
        self.pos += 1
        if c == "\n":
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1
        return c

    def _error(self, mensaje: str, linea: int, columna: int) -> None:
        self.errores.append(ErrorCompilacion("lexico", mensaje, linea, columna, "CARACTER_INVALIDO"))

    # --- autómata principal -----------------------------------------------
    def analizar(self) -> tuple[list[Token], list[ErrorCompilacion]]:
        while self.pos < len(self.codigo):
            c = self._actual()
            linea, col = self.linea, self.columna

            if c in " \t\r":
                self._avanzar()
            elif c == "#":
                while self._actual() not in ("", "\n"):
                    self._avanzar()
            elif c == "\n":
                self._avanzar()
                self.tokens.append(Token(TipoToken.SALTO_LINEA, "\\n", linea, col))
            elif _es_letra(c):
                self._palabra(linea, col)
            elif _es_digito(c) or (c == "-" and _es_digito(self._siguiente())):
                self._numero(linea, col)
            elif c == '"':
                self._cadena(linea, col)
            elif c in "=!<>":
                self._operador(linea, col)
            else:
                self._avanzar()
                self._error(f"Carácter '{c}' no reconocido.", linea, col)

        self.tokens.append(Token(TipoToken.FIN, "", self.linea, self.columna))
        return self.tokens, self.errores

    # --- sub-autómatas ----------------------------------------------------
    def _palabra(self, linea: int, col: int) -> None:
        inicio = self.pos
        while _es_letra(self._actual()) or _es_digito(self._actual()):
            self._avanzar()
        lexema = self.codigo[inicio:self.pos]
        mayus = lexema.upper()
        if mayus in PALABRAS_RESERVADAS:
            self.tokens.append(Token(PALABRAS_RESERVADAS[mayus], lexema, linea, col, mayus))
        elif mayus in ESTADOS:
            self.tokens.append(Token(TipoToken.ESTADO, lexema, linea, col, mayus))
        else:
            self.tokens.append(Token(TipoToken.IDENTIFICADOR, lexema, linea, col, lexema.lower()))

    def _numero(self, linea: int, col: int) -> None:
        inicio = self.pos
        if self._actual() == "-":
            self._avanzar()
        while _es_digito(self._actual()):
            self._avanzar()
        if self._actual() == "." and _es_digito(self._siguiente()):
            self._avanzar()
            while _es_digito(self._actual()):
                self._avanzar()
        # Un número pegado a una letra (p. ej. 12abc) es un error léxico
        if _es_letra(self._actual()):
            while _es_letra(self._actual()) or _es_digito(self._actual()):
                self._avanzar()
            self._error(f"Número mal formado '{self.codigo[inicio:self.pos]}'.", linea, col)
            return
        lexema = self.codigo[inicio:self.pos]
        valor = float(lexema) if "." in lexema else int(lexema)
        self.tokens.append(Token(TipoToken.NUMERO, lexema, linea, col, valor))

    def _cadena(self, linea: int, col: int) -> None:
        self._avanzar()  # comilla de apertura
        inicio = self.pos
        while self._actual() not in ('"', "\n", ""):
            self._avanzar()
        if self._actual() != '"':
            self._error("Cadena sin cerrar: falta la comilla de cierre.", linea, col)
            return
        texto = self.codigo[inicio:self.pos]
        self._avanzar()  # comilla de cierre
        self.tokens.append(Token(TipoToken.CADENA, f'"{texto}"', linea, col, texto))

    def _operador(self, linea: int, col: int) -> None:
        c = self._avanzar()
        if self._actual() == "=":
            self._avanzar()
            op = c + "="
        elif c in "<>":
            op = c
        else:
            self._error(f"Operador incompleto '{c}': ¿quisiste decir '{c}='?", linea, col)
            return
        self.tokens.append(Token(TipoToken.OP_REL, op, linea, col, op))


def analizar_lexico(codigo: str) -> tuple[list[Token], list[ErrorCompilacion]]:
    return Lexer(codigo).analizar()
