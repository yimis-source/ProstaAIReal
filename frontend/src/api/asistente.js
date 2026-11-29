// CU06 (RF-20 a RF-22): asistente de orientación (docs/ejecucion/contrato_api.md, 4.11)
// Usa pedir() de cliente.js: mismo token, mismos errores y, ante un 401, se cierra la sesión
import { pedir } from './cliente.js';

export const MAX_PREGUNTA = 500;

// 4.11 POST /api/asistente -> {respuesta, tema, sugerencias, aviso, fuente: "reglas" | "llm"}
// `pantalla` e `idTrabajo` son opcionales; un trabajo ajeno devuelve 404
export function preguntarAsistente(pregunta, { pantalla, idTrabajo } = {}) {
  const cuerpo = { pregunta };
  if (pantalla) cuerpo.pantalla = pantalla;
  if (idTrabajo !== undefined && idTrabajo !== null) cuerpo.id_trabajo = idTrabajo;
  return pedir('/asistente', { metodo: 'POST', json: cuerpo });
}
