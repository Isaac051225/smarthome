"""Pruebas del código intermedio y de que las optimizaciones conservan el resultado."""
import pytest

from tests.conftest import correr


def textos(lista):
    return [i["texto"] for i in lista]


def test_ir_control():
    r, *_ = correr("ENCENDER led1")
    assert textos(r["ir"]) == ["SET_STATE led1 ENCENDIDO", "HALT"]


def test_ir_condicional():
    r, *_ = correr("SI led1 == ENCENDIDO ENTONCES APAGAR led1")
    assert textos(r["ir"]) == [
        "GET_STATE t1 led1",
        "COMPARE t2 t1 == ENCENDIDO",
        "JUMP_IF_FALSE t2 L1",
        "SET_STATE led1 APAGADO",
        "LABEL L1",
        "HALT",
    ]


def test_ir_correo_y_notificacion():
    r, *_ = correr('NOTIFICAR "Hola"\nENVIAR CORREO A "a@b.com" MENSAJE "Hola"')
    assert textos(r["ir"]) == ['NOTIFY "Hola"', 'SEND_EMAIL "a@b.com" "Hola"', "HALT"]


def test_ir_repetir_se_expande():
    r, *_ = correr('REPETIR 3 VECES NOTIFICAR "x"')
    assert textos(r["ir"]).count('NOTIFY "x"') == 3


# --- Optimización 1 -------------------------------------------------------
def test_opt1_elimina_redundante():
    r, *_ = correr("ENCENDER led1\nENCENDER led1")
    assert textos(r["ir"]) == ["SET_STATE led1 ENCENDIDO", "SET_STATE led1 ENCENDIDO", "HALT"]
    assert textos(r["ir_optimizado"]) == ["SET_STATE led1 ENCENDIDO", "HALT"]
    assert r["optimizaciones"][0]["optimizacion"] == "Eliminación de asignaciones redundantes"


def test_opt1_repetir_colapsa():
    r, *_ = correr("REPETIR 5 VECES ENCENDER led1")
    assert textos(r["ir_optimizado"]) == ["SET_STATE led1 ENCENDIDO", "HALT"]


# --- Optimización 2 -------------------------------------------------------
def test_opt2_elimina_sobrescrita():
    r, *_ = correr("ENCENDER led1\nAPAGAR led1")
    assert textos(r["ir_optimizado"]) == ["SET_STATE led1 APAGADO", "HALT"]
    assert r["optimizaciones"][0]["optimizacion"] == "Eliminación de asignaciones sobrescritas"


def test_opt2_no_elimina_si_hay_lectura():
    r, *_ = correr("ENCENDER led1\nCONSULTAR led1\nAPAGAR led1")
    assert textos(r["ir_optimizado"]) == textos(r["ir"])


def test_opt2_no_cruza_condicional():
    r, *_ = correr("ENCENDER led1\nSI led1 == ENCENDIDO ENTONCES APAGAR led1")
    assert "SET_STATE led1 ENCENDIDO" in textos(r["ir_optimizado"])


def test_opt2_no_cruza_notificaciones():
    r, *_ = correr('ENCENDER led1\nNOTIFICAR "Luz encendida"\nAPAGAR led1')
    assert textos(r["ir_optimizado"]) == textos(r["ir"])


def test_no_elimina_efectos_externos():
    r, *_ = correr('NOTIFICAR "a"\nNOTIFICAR "a"\nENVIAR CORREO A "a@b.com" MENSAJE "x"\nENVIAR CORREO A "a@b.com" MENSAJE "x"')
    assert textos(r["ir_optimizado"]) == textos(r["ir"])


def test_optimizaciones_combinadas():
    r, *_ = correr("ENCENDER led1\nAPAGAR led1\nENCENDER led1\nENCENDER led1")
    assert textos(r["ir_optimizado"]) == ["SET_STATE led1 ENCENDIDO", "HALT"]


# --- Las optimizaciones conservan el comportamiento -------------------------
PROGRAMAS = [
    "ENCENDER led1\nENCENDER led1",
    "ENCENDER led1\nAPAGAR led1",
    "ENCENDER led1\nAPAGAR led1\nENCENDER led1\nAPAGAR led2\nENCENDER led2",
    "ENCENDER led1\nCONSULTAR led1\nAPAGAR led1\nCONSULTAR led1",
    "ENCENDER led1\nSI led1 == ENCENDIDO ENTONCES APAGAR led1",
    "AJUSTAR temperatura A 35\nAJUSTAR temperatura A 20\nSI temperatura > 30 ENTONCES ENCENDER ventilador1",
    "AJUSTAR temperatura A 20\nAJUSTAR temperatura A 35\nSI temperatura > 30 ENTONCES ENCENDER ventilador1",
    'ACTIVAR alarma1\nSI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alarma activada"\nDESACTIVAR alarma1',
    'ENCENDER led1\nNOTIFICAR "x"\nAPAGAR led1\nENVIAR CORREO A "a@b.com" MENSAJE "y"',
    "REPETIR 4 VECES ENCENDER luz_sala\nABRIR puerta_principal\nCERRAR puerta_principal\nLISTAR DISPOSITIVOS",
]


def _observable(ejec, repo, correo):
    """Lo que un usuario puede observar: estado final, consultas, notificaciones y correos."""
    estados = {k: v["estado"] for k, v in repo.dispositivos.items()}
    consultas = [s["mensaje"] for s in ejec["salida"] if s["tipo"] in ("consulta", "notificacion", "correo")]
    return estados, consultas, repo.notificaciones, correo.enviados


@pytest.mark.parametrize("programa", PROGRAMAS)
def test_optimizacion_conserva_resultados(programa):
    sin_opt = correr(programa, optimizar=False)
    con_opt = correr(programa, optimizar=True)
    assert sin_opt[0]["exito"] and con_opt[0]["exito"]
    assert _observable(*sin_opt[1:]) == _observable(*con_opt[1:])
    assert len(con_opt[0]["ir_optimizado"]) <= len(sin_opt[0]["ir_optimizado"])
