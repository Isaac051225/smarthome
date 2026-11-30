export type TipoDispositivo = "LUZ" | "VENTILADOR" | "PUERTA" | "ALARMA" | "SENSOR";

export interface Dispositivo {
  identificador: string;
  nombre: string;
  tipo: TipoDispositivo;
  estado: string;
  operaciones: string[];
}

export interface ErrorCompilacion {
  etapa: "lexico" | "sintactico" | "semantico" | "ejecucion";
  mensaje: string;
  linea: number;
  columna: number;
  categoria: string;
  texto: string;
}

export interface Token {
  tipo: string;
  lexema: string;
  linea: number;
  columna: number;
}

export interface InstruccionIR {
  op: string;
  args: unknown[];
  linea: number;
  texto: string;
}

export interface Optimizacion {
  optimizacion: string;
  eliminada: string;
  linea: number;
  motivo: string;
}

export interface LineaSalida {
  tipo: "ok" | "info" | "consulta" | "notificacion" | "correo" | "error";
  mensaje: string;
  linea: number;
}

export interface ResultadoEjecucion {
  exito: boolean;
  etapa_error: string | null;
  errores: ErrorCompilacion[];
  tokens: Token[];
  ast: Record<string, unknown> | null;
  representacion_semantica: Record<string, unknown>[];
  ir: InstruccionIR[];
  ir_optimizado: InstruccionIR[];
  optimizaciones: Optimizacion[];
  ejecucion: { exito: boolean; salida: LineaSalida[]; cambios: unknown[] };
  dispositivos: Dispositivo[];
}

export interface EntradaHistorial {
  id: number;
  fecha: string;
  codigo: string;
  exito: boolean;
  etapa_error: string | null;
  salida: LineaSalida[];
}

export interface Notificacion {
  id: number;
  fecha: string;
  tipo: string;
  mensaje: string;
}
