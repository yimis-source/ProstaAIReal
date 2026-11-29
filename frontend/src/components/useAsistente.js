import { useState } from 'react';
import { preguntarAsistente } from '../api/asistente.js';

export const SUGERENCIAS_INICIALES = ['¿Qué hago aquí?', '¿Cómo funciona la aplicación?', '¿Qué significan Dice e IoU?'];

// CU06: conversación con el asistente, común al panel lateral y a la pantalla /asistente.
// `obtenerContexto()` devuelve {pantalla, idTrabajo} (puede ser async) en el momento de preguntar.
export default function useAsistente(obtenerContexto, iniciales = SUGERENCIAS_INICIALES) {
  const [historial, setHistorial] = useState([]);
  const [sugerencias, setSugerencias] = useState(iniciales);
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState(null);

  async function enviar(pregunta) {
    const limpia = pregunta.trim();
    if (!limpia || enviando) return false;
    setEnviando(true);
    setError(null);
    setHistorial((h) => [...h, { de: 'usuario', texto: limpia }]);
    try {
      const contexto = (await obtenerContexto?.()) || {};
      const r = await preguntarAsistente(limpia, contexto);
      setHistorial((h) => [...h, { de: 'asistente', texto: r.respuesta, tema: r.tema, fuente: r.fuente }]);
      if (r.sugerencias?.length) setSugerencias(r.sugerencias);
    } catch (e) {
      setError(e);
    } finally {
      setEnviando(false);
    }
    return true;
  }

  // «Nueva conversación»: vacía el historial de la sesión (no hay nada guardado en el servidor)
  function reiniciar() {
    setHistorial([]);
    setSugerencias(iniciales);
    setError(null);
  }

  return { historial, sugerencias, enviando, error, enviar, reiniciar };
}
