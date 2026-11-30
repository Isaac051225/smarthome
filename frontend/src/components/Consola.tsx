import type { LineaSalida } from "../types";

const EJEMPLOS: { titulo: string; codigo: string }[] = [
  { titulo: "Encender", codigo: "ENCENDER led1\nENCENDER luz_sala" },
  { titulo: "Condicional", codigo: "AJUSTAR temperatura A 32\nSI temperatura > 30 ENTONCES ENCENDER ventilador1" },
  { titulo: "Alarma", codigo: 'ACTIVAR alarma1\nSI alarma1 == ACTIVADA ENTONCES NOTIFICAR "Alarma activada"' },
  { titulo: "Correo", codigo: 'ENVIAR CORREO A "usuario@ejemplo.com" MENSAJE "Hola, esta es una prueba"' },
  { titulo: "Optimizable", codigo: "ENCENDER led1\nENCENDER led1\nENCENDER led2\nAPAGAR led2\nREPETIR 3 VECES ABRIR puerta_principal" },
  { titulo: "Consultas", codigo: "CONSULTAR led1\nLISTAR DISPOSITIVOS" },
  { titulo: "Error léxico", codigo: "ENCENDER led1@" },
  { titulo: "Error sintáctico", codigo: "ENCENDER\nAPAGAR" },
  { titulo: "Error semántico", codigo: "ENCENDER dispositivo99\nENCENDER alarma1\nSI led1 == 30 ENTONCES APAGAR led1" },
];

interface Props {
  codigo: string;
  setCodigo: (c: string) => void;
  optimizar: boolean;
  setOptimizar: (v: boolean) => void;
  onEjecutar: () => void;
  onAnalizar: () => void;
  cargando: boolean;
  salida: LineaSalida[];
}

const ICONOS: Record<LineaSalida["tipo"], string> = {
  ok: "✔", info: "›", consulta: "?", notificacion: "🔔", correo: "✉", error: "✖",
};

export default function Consola(p: Props) {
  const teclas = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      p.onEjecutar();
    }
  };
  const lineas = p.codigo.split("\n").length;

  return (
    <section className="panel consola">
      <div className="panel-titulo">
        <h2>Consola de instrucciones</h2>
        <div className="ejemplos">
          {EJEMPLOS.map((e) => (
            <button key={e.titulo} className="chip" onClick={() => p.setCodigo(e.codigo)}>
              {e.titulo}
            </button>
          ))}
        </div>
      </div>

      <div className="editor">
        <pre className="numeros" aria-hidden>
          {Array.from({ length: lineas }, (_, i) => i + 1).join("\n")}
        </pre>
        <textarea
          value={p.codigo}
          onChange={(e) => p.setCodigo(e.target.value)}
          onKeyDown={teclas}
          spellCheck={false}
          placeholder="Escribe instrucciones, una por línea. Ej: ENCENDER led1"
        />
      </div>

      <div className="controles">
        <label className="interruptor">
          <input type="checkbox" checked={p.optimizar} onChange={(e) => p.setOptimizar(e.target.checked)} />
          Optimizar
        </label>
        <span className="ayuda">Ctrl + Enter para ejecutar</span>
        <button className="secundario" onClick={p.onAnalizar} disabled={p.cargando}>Solo analizar</button>
        <button className="primario" onClick={p.onEjecutar} disabled={p.cargando}>
          {p.cargando ? "Ejecutando…" : "▶ Ejecutar"}
        </button>
      </div>

      <div className="salida">
        {p.salida.length === 0 && <div className="vacio">La salida aparecerá aquí.</div>}
        {p.salida.map((s, i) => (
          <div key={i} className={`linea-salida ${s.tipo}`}>
            <span className="ico">{ICONOS[s.tipo]}</span>
            {s.linea > 0 && <span className="num">L{s.linea}</span>}
            <span className="msg">{s.mensaje}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
