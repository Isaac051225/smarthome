"""Persistencia con SQLAlchemy (PostgreSQL en Docker, SQLite en local/pruebas)."""
import os
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from ..semantica.tabla_simbolos import DISPOSITIVOS_INICIALES

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smarthome.db")


def _ahora():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Dispositivo(Base):
    __tablename__ = "dispositivos"
    identificador: Mapped[str] = mapped_column(String(50), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    tipo: Mapped[str] = mapped_column(String(20))
    estado: Mapped[str] = mapped_column(String(20))
    actualizado: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_ahora, onupdate=_ahora)

    def to_dict(self) -> dict:
        return {"identificador": self.identificador, "nombre": self.nombre,
                "tipo": self.tipo, "estado": self.estado}


class Ejecucion(Base):
    __tablename__ = "historial"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_ahora)
    codigo: Mapped[str] = mapped_column(Text)
    exito: Mapped[bool] = mapped_column(Boolean)
    etapa_error: Mapped[str | None] = mapped_column(String(20), nullable=True)
    salida: Mapped[list] = mapped_column(JSON, default=list)

    def to_dict(self) -> dict:
        return {"id": self.id, "fecha": self.fecha.isoformat(), "codigo": self.codigo,
                "exito": self.exito, "etapa_error": self.etapa_error, "salida": self.salida}


class Notificacion(Base):
    __tablename__ = "notificaciones"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_ahora)
    tipo: Mapped[str] = mapped_column(String(20))
    mensaje: Mapped[str] = mapped_column(Text)

    def to_dict(self) -> dict:
        return {"id": self.id, "fecha": self.fecha.isoformat(), "tipo": self.tipo, "mensaje": self.mensaje}


def crear_motor(url: str = DATABASE_URL):
    args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=args, pool_pre_ping=True)


engine = crear_motor()
SesionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def inicializar(sesion_factory=None, motor=None) -> None:
    """Crea las tablas e inserta los dispositivos iniciales si no existen."""
    Base.metadata.create_all(motor or engine)
    with (sesion_factory or SesionLocal)() as s:
        reiniciar_dispositivos(s, solo_faltantes=True)
        s.commit()


def reiniciar_dispositivos(s: Session, solo_faltantes: bool = False) -> None:
    for d in DISPOSITIVOS_INICIALES:
        existente = s.get(Dispositivo, d["identificador"])
        if existente is None:
            s.add(Dispositivo(**d))
        elif not solo_faltantes:
            existente.estado = d["estado"]


class RepositorioBD:
    """Implementa el repositorio que usa la máquina virtual."""

    def __init__(self, sesion: Session):
        self.s = sesion

    def obtener(self, identificador):
        d = self.s.get(Dispositivo, identificador)
        return d.to_dict() if d else None

    def actualizar_estado(self, identificador, estado):
        self.s.get(Dispositivo, identificador).estado = estado

    def listar(self):
        orden = {d["identificador"]: i for i, d in enumerate(DISPOSITIVOS_INICIALES)}
        dispositivos = [d.to_dict() for d in self.s.scalars(select(Dispositivo))]
        return sorted(dispositivos, key=lambda d: (orden.get(d["identificador"], len(orden)), d["identificador"]))

    def registrar_notificacion(self, mensaje, tipo):
        self.s.add(Notificacion(tipo=tipo, mensaje=mensaje))
