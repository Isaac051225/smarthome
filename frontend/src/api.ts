import type { Dispositivo, EntradaHistorial, Notificacion, ResultadoEjecucion } from "./types";

async function pedir<T>(ruta: string, opciones?: RequestInit): Promise<T> {
  const r = await fetch(`/api${ruta}`, {
    headers: { "Content-Type": "application/json" },
    ...opciones,
  });
  if (!r.ok) throw new Error(`Error ${r.status} al llamar ${ruta}`);
  return r.json() as Promise<T>;
}

export const api = {
  dispositivos: () => pedir<Dispositivo[]>("/dispositivos"),
  ejecutar: (codigo: string, optimizar: boolean, ejecutar = true) =>
    pedir<ResultadoEjecucion>("/ejecutar", {
      method: "POST",
      body: JSON.stringify({ codigo, optimizar, ejecutar }),
    }),
  historial: () => pedir<EntradaHistorial[]>("/historial"),
  notificaciones: () => pedir<Notificacion[]>("/notificaciones"),
  reiniciar: () => pedir<Dispositivo[]>("/reiniciar", { method: "POST" }),
};
