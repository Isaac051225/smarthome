"""Une todas las etapas: léxico -> sintáctico -> semántico -> IR -> optimización.

La ejecución (VM) se hace aparte para mantener separado el procesamiento
del lenguaje de la ejecución de acciones.
"""
from .ir.generador import generar_ir
from .lenguaje.lexer import analizar_lexico
from .lenguaje.parser import analizar_sintactico
from .optimizador.optimizador import optimizar as optimizar_ir
from .semantica.analizador import analizar_semantico
from .semantica.tabla_simbolos import TablaSimbolos


def compilar(codigo: str, tabla: TablaSimbolos, optimizar: bool = True) -> dict:
    resultado = {
        "exito": False,
        "etapa_error": None,
        "errores": [],
        "tokens": [],
        "ast": None,
        "representacion_semantica": [],
        "ir": [],
        "ir_optimizado": [],
        "optimizaciones": [],
        "_ir_ejecutable": [],
    }

    tokens, errores = analizar_lexico(codigo)
    resultado["tokens"] = [t.to_dict() for t in tokens]
    if errores:
        return _fallo(resultado, "lexico", errores)

    programa, errores = analizar_sintactico(tokens)
    resultado["ast"] = programa.to_dict()
    if errores:
        return _fallo(resultado, "sintactico", errores)

    internas, errores = analizar_semantico(programa, tabla)
    resultado["representacion_semantica"] = internas
    if errores:
        return _fallo(resultado, "semantico", errores)

    ir = generar_ir(internas)
    resultado["ir"] = [i.to_dict() for i in ir]

    if optimizar:
        ir_opt, reporte = optimizar_ir(ir)
    else:
        ir_opt, reporte = ir, []
    resultado["ir_optimizado"] = [i.to_dict() for i in ir_opt]
    resultado["optimizaciones"] = reporte
    resultado["_ir_ejecutable"] = ir_opt
    resultado["exito"] = True
    return resultado


def _fallo(resultado: dict, etapa: str, errores) -> dict:
    resultado["etapa_error"] = etapa
    resultado["errores"] = [e.to_dict() for e in errores]
    return resultado
