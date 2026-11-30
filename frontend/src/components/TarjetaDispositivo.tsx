import { useEffect, useState } from "react";
import type { Dispositivo } from "../types";

interface Props {
  d: Dispositivo;
  onComando: (codigo: string) => void;
  resaltado: boolean;
}

const ACTIVO = new Set(["ENCENDIDO", "ACTIVADA", "ABIERTA"]);

function Icono({ d }: { d: Dispositivo }) {
  const activo = ACTIVO.has(d.estado);
  switch (d.tipo) {
    case "LUZ":
      return (
        <svg viewBox="0 0 64 64" className={`icono foco ${activo ? "on" : ""}`}>
          <circle cx="32" cy="26" r="16" />
          <rect x="25" y="42" width="14" height="5" rx="1" />
          <rect x="27" y="49" width="10" height="4" rx="1" />
        </svg>
      );
    case "VENTILADOR":
      return (
        <svg viewBox="0 0 64 64" className={`icono ventilador ${activo ? "on" : ""}`}>
          <g className="aspas">
            {[0, 120, 240].map((a) => (
              <ellipse key={a} cx="32" cy="17" rx="7" ry="14" transform={`rotate(${a} 32 32)`} />
            ))}
          </g>
          <circle cx="32" cy="32" r="5" className="centro" />
        </svg>
      );
    case "PUERTA":
      return (
        <svg viewBox="0 0 64 64" className={`icono puerta ${activo ? "on" : ""}`}>
          <rect x="16" y="8" width="32" height="50" rx="2" className="marco" />
          <rect x="18" y="10" width="28" height="46" rx="1" className="hoja" />
          <circle cx="40" cy="34" r="2" className="perilla" />
        </svg>
      );
    case "ALARMA":
      return (
        <svg viewBox="0 0 64 64" className={`icono alarma ${activo ? "on" : ""}`}>
          <path d="M18 46 V30 a14 14 0 0 1 28 0 V46 Z" />
          <rect x="14" y="46" width="36" height="6" rx="2" />
          <circle cx="32" cy="14" r="3" />
        </svg>
      );
    case "SENSOR": {
      const v = Number(d.estado);
      const pct = Math.max(0, Math.min(1, (v + 10) / 60));
      return (
        <svg viewBox="0 0 64 64" className="icono termometro">
          <rect x="27" y="6" width="10" height="40" rx="5" className="tubo" />
          <rect x="29" y={8 + 36 * (1 - pct)} width="6" height={36 * pct + 2} className="mercurio"
            style={{ fill: v > 30 ? "var(--rojo)" : "var(--azul)" }} />
          <circle cx="32" cy="50" r="8" style={{ fill: v > 30 ? "var(--rojo)" : "var(--azul)" }} />
        </svg>
      );
    }
  }
}

export default function TarjetaDispositivo({ d, onComando, resaltado }: Props) {
  const [temp, setTemp] = useState(Number(d.estado));
  useEffect(() => setTemp(Number(d.estado)), [d.estado]);
  const activo = ACTIVO.has(d.estado);

  return (
    <div className={`tarjeta ${activo ? "activa" : ""} ${resaltado ? "resaltada" : ""}`}>
      <Icono d={d} />
      <div className="tarjeta-info">
        <div className="tarjeta-nombre">{d.nombre}</div>
        <code className="tarjeta-id">{d.identificador}</code>
        <div className={`estado ${activo ? "estado-on" : ""}`}>
          {d.tipo === "SENSOR" ? `${d.estado} °C` : d.estado}
        </div>
      </div>
      <div className="tarjeta-acciones">
        {d.tipo === "SENSOR" ? (
          <input
            type="range" min={-10} max={50} value={temp}
            onChange={(e) => setTemp(Number(e.target.value))}
            onMouseUp={() => onComando(`AJUSTAR ${d.identificador} A ${temp}`)}
            onTouchEnd={() => onComando(`AJUSTAR ${d.identificador} A ${temp}`)}
            onKeyUp={() => onComando(`AJUSTAR ${d.identificador} A ${temp}`)}
            title="Arrastra para simular la temperatura"
          />
        ) : (
          d.operaciones
            .filter((op) => op !== "CONSULTAR")
            .map((op) => (
              <button key={op} className="mini" onClick={() => onComando(`${op} ${d.identificador}`)}>
                {op}
              </button>
            ))
        )}
      </div>
    </div>
  );
}
