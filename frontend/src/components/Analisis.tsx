import { useState } from "react";
import type { EntradaHistorial, Notificacion, ResultadoEjecucion } from "../types";

type Pestana = "tokens" | "ast" | "semantica" | "ir" | "historial" | "notificaciones";

interface Props {
  resultado: ResultadoEjecucion | null;
  historial: EntradaHistorial[];
  notificaciones: Notificacion[];
}

const ETAPAS: Record<string, string> = { lexico: "léxico", sintactico: "sintáctico", semantico: "semántico" };

function Arbol({ nodo, nombre }: { nodo: unknown; nombre?: string }) {
  if (nodo === null || typeof nodo !== "object") {
    return (
      <div className="arbol-hoja">
        {nombre && <span className="arbol-clave">{nombre}: </span>}
        <span className="arbol-valor">{JSON.stringify(nodo)}</span>
      </div>
    );
  }
  const obj = nodo as Record<string, unknown>;
  const titulo = Array.isArray(nodo) ? `[${nodo.length}]` : (obj.nodo as string) ?? (obj.tipo as string) ?? "";
  const hijos = Array.isArray(nodo)
    ? nodo.map((v, i) => [String(i), v] as const)
    : Object.entries(obj).filter(([k]) => k !== "nodo");
  return (
    <details open className="arbol-nodo">
      <summary>
        {nombre && <span className="arbol-clave">{nombre}: </span>}
        <span className="arbol-tipo">{titulo}</span>
      </summary>
      <div className="arbol-hijos">
        {hijos.map(([k, v]) => <Arbol key={k} nodo={v} nombre={k} />)}
      </div>
    </details>
  );
}

export default function Analisis({ resultado: r, historial, notificaciones }: Props) {
  const [pestana, setPestana] = useState<Pestana>("tokens");
  const pestanas: [Pestana, string][] = [
    ["tokens", "Tokens"], ["ast", "AST"], ["semantica", "Semántica"],
    ["ir", "Código intermedio"], ["historial", "Historial"], ["notificaciones", "Notificaciones"],
  ];

  return (
    <section className="panel analisis">
      <div className="pestanas">
        {pestanas.map(([id, texto]) => (
          <button key={id} className={pestana === id ? "activa" : ""} onClick={() => setPestana(id)}>
            {texto}
          </button>
        ))}
        {r && (
          <span className={`insignia ${r.exito ? "bien" : "mal"}`}>
            {r.exito ? "Compilación correcta" : `Error ${ETAPAS[r.etapa_error ?? ""] ?? r.etapa_error}`}
          </span>
        )}
      </div>

      <div className="contenido">
        {!r && !["historial", "notificaciones"].includes(pestana) && (
          <div className="vacio">Ejecuta o analiza un programa para ver cada etapa del compilador.</div>
        )}

        {r && pestana === "tokens" && (
          <table>
            <thead><tr><th>#</th><th>Tipo</th><th>Lexema</th><th>Línea</th><th>Col.</th></tr></thead>
            <tbody>
              {r.tokens.map((t, i) => (
                <tr key={i}><td>{i + 1}</td><td><code>{t.tipo}</code></td><td>{t.lexema}</td><td>{t.linea}</td><td>{t.columna}</td></tr>
              ))}
            </tbody>
          </table>
        )}

        {r && pestana === "ast" && (r.ast ? <Arbol nodo={r.ast} /> : <div className="vacio">No se generó AST (error léxico).</div>)}

        {r && pestana === "semantica" && (
          r.errores.length > 0 ? (
            <ul className="errores">{r.errores.map((e, i) => <li key={i}><b>{e.categoria || e.etapa}</b> — {e.texto}</li>)}</ul>
          ) : (
            <pre className="json">{JSON.stringify(r.representacion_semantica, null, 2)}</pre>
          )
        )}

        {r && pestana === "ir" && (
          <>
            <div className="ir-columnas">
              <div>
                <h3>IR original ({r.ir.length})</h3>
                <ol className="ir">{r.ir.map((i, k) => <li key={k}>{i.texto}</li>)}</ol>
              </div>
              <div>
                <h3>IR optimizado ({r.ir_optimizado.length})</h3>
                <ol className="ir">{r.ir_optimizado.map((i, k) => <li key={k}>{i.texto}</li>)}</ol>
              </div>
            </div>
            {r.optimizaciones.length > 0 && (
              <>
                <h3>Optimizaciones aplicadas</h3>
                <ul className="optimizaciones">
                  {r.optimizaciones.map((o, k) => (
                    <li key={k}><b>{o.optimizacion}</b>: se eliminó <code>{o.eliminada}</code> (línea {o.linea}). {o.motivo}</li>
                  ))}
                </ul>
              </>
            )}
          </>
        )}

        {pestana === "historial" && (
          <ul className="lista">
            {historial.map((h) => (
              <li key={h.id} className={h.exito ? "bien" : "mal"}>
                <span className="fecha">{new Date(h.fecha).toLocaleString()}</span>
                <pre>{h.codigo}</pre>
              </li>
            ))}
            {historial.length === 0 && <div className="vacio">Sin ejecuciones todavía.</div>}
          </ul>
        )}

        {pestana === "notificaciones" && (
          <ul className="lista">
            {notificaciones.map((n) => (
              <li key={n.id}>
                <span className="fecha">{new Date(n.fecha).toLocaleString()}</span>
                <span className="etiqueta">{n.tipo}</span> {n.mensaje}
              </li>
            ))}
            {notificaciones.length === 0 && <div className="vacio">Sin notificaciones.</div>}
          </ul>
        )}
      </div>
    </section>
  );
}
