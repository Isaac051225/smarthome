import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import Analisis from "./components/Analisis";
import Consola from "./components/Consola";
import TarjetaDispositivo from "./components/TarjetaDispositivo";
import type { Dispositivo, EntradaHistorial, LineaSalida, Notificacion, ResultadoEjecucion } from "./types";

export default function App() {
  const [dispositivos, setDispositivos] = useState<Dispositivo[]>([]);
  const [codigo, setCodigo] = useState("ENCENDER led1");
  const [optimizar, setOptimizar] = useState(true);
  const [cargando, setCargando] = useState(false);
  const [resultado, setResultado] = useState<ResultadoEjecucion | null>(null);
  const [salida, setSalida] = useState<LineaSalida[]>([]);
  const [historial, setHistorial] = useState<EntradaHistorial[]>([]);
  const [notificaciones, setNotificaciones] = useState<Notificacion[]>([]);
  const [cambiados, setCambiados] = useState<Set<string>>(new Set());
  const [conexion, setConexion] = useState<string | null>(null);

  const refrescarListas = useCallback(async () => {
    const [h, n] = await Promise.all([api.historial(), api.notificaciones()]);
    setHistorial(h);
    setNotificaciones(n);
  }, []);

  useEffect(() => {
    api.dispositivos()
      .then((d) => { setDispositivos(d); setConexion(null); })
      .catch(() => setConexion("No se pudo conectar con el backend. ¿Está corriendo en el puerto 8000?"));
    refrescarListas().catch(() => {});
  }, [refrescarListas]);

  const correr = async (texto: string, ejecutar = true) => {
    setCargando(true);
    try {
      const r = await api.ejecutar(texto, optimizar, ejecutar);
      setResultado(r);
      setSalida(r.ejecucion.salida);
      const antes = new Map(dispositivos.map((d) => [d.identificador, d.estado]));
      setCambiados(new Set(r.dispositivos.filter((d) => antes.get(d.identificador) !== d.estado).map((d) => d.identificador)));
      setDispositivos(r.dispositivos);
      setTimeout(() => setCambiados(new Set()), 1200);
      await refrescarListas();
      setConexion(null);
    } catch (e) {
      setConexion(String(e));
    } finally {
      setCargando(false);
    }
  };

  const comandoRapido = (c: string) => {
    setCodigo(c);
    correr(c);
  };

  const reiniciar = async () => {
    setDispositivos(await api.reiniciar());
    setSalida([{ tipo: "info", mensaje: "Dispositivos reiniciados a su estado inicial.", linea: 0 }]);
  };

  return (
    <div className="app">
      <header>
        <div className="logo">⌂</div>
        <div>
          <h1>SmartHome</h1>
          <p>Centro de control por instrucciones · CommandFlow</p>
        </div>
        <a className="enlace" href="http://localhost:8025" target="_blank" rel="noreferrer">Bandeja Mailpit ↗</a>
      </header>

      {conexion && <div className="aviso">{conexion}</div>}

      <main>
        <section className="panel dispositivos">
          <div className="panel-titulo">
            <h2>Dispositivos</h2>
            <button className="secundario" onClick={reiniciar}>Reiniciar</button>
          </div>
          <div className="rejilla">
            {dispositivos.map((d) => (
              <TarjetaDispositivo key={d.identificador} d={d} onComando={comandoRapido}
                resaltado={cambiados.has(d.identificador)} />
            ))}
          </div>
        </section>

        <Consola
          codigo={codigo} setCodigo={setCodigo}
          optimizar={optimizar} setOptimizar={setOptimizar}
          onEjecutar={() => correr(codigo)} onAnalizar={() => correr(codigo, false)}
          cargando={cargando} salida={salida}
        />

        <Analisis resultado={resultado} historial={historial} notificaciones={notificaciones} />
      </main>
    </div>
  );
}
