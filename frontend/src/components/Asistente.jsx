import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { obtenerEstudio } from '../api/cliente.js';
import { MAX_PREGUNTA, preguntarAsistente } from '../api/asistente.js';
import { AVISO_EXPERIMENTAL } from '../constantes.js';
import ErrorApi from './ErrorApi.jsx';
import './Asistente.css';

const SUGERENCIAS_INICIALES = ['¿Qué hago aquí?', '¿Cómo funciona la aplicación?', '¿Qué significan Dice e IoU?'];

// Pantalla actual según la ruta (contrato 4.11) y, en estado y ROI, el id del estudio
function pantallaDe(ruta) {
  const estudio = ruta.match(/^\/estudios\/([^/]+)\/(estado|roi)$/);
  if (estudio) return { pantalla: estudio[2], idEstudio: estudio[1] };
  const fijas = { '/': 'inicio', '/acceso': 'acceso', '/cargar': 'cargar', '/estudios': 'estudios' };
  return { pantalla: fijas[ruta] || null, idEstudio: null };
}

// Último trabajo del estudio abierto: da contexto (estado, Dice, cortes) sin enviar la imagen
async function ultimoTrabajo(idEstudio) {
  if (!idEstudio) return null;
  try {
    const estudio = await obtenerEstudio(idEstudio);
    const trabajos = estudio?.trabajos || [];
    return trabajos.length ? trabajos.reduce((a, b) => (b.id > a.id ? b : a)).id : null;
  } catch {
    return null; // sin contexto, el asistente responde igual
  }
}

// CU06 (RF-20 a RF-22): panel lateral «¿Necesitas ayuda?». Solo orienta: no cambia datos y todo lo
// que responde queda en el historial para que el usuario lo revise. El aviso está siempre visible.
export default function Asistente() {
  const { pathname } = useLocation();
  const [abierto, setAbierto] = useState(false);
  const [historial, setHistorial] = useState([]);
  const [sugerencias, setSugerencias] = useState(SUGERENCIAS_INICIALES);
  const [texto, setTexto] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState(null);
  const finRef = useRef(null);

  useEffect(() => {
    finRef.current?.scrollIntoView?.({ block: 'end' });
  }, [historial, abierto]);

  async function enviar(pregunta) {
    const limpia = pregunta.trim();
    if (!limpia || enviando) return;
    setEnviando(true);
    setError(null);
    setTexto('');
    setHistorial((h) => [...h, { de: 'usuario', texto: limpia }]);
    try {
      const { pantalla, idEstudio } = pantallaDe(pathname);
      const idTrabajo = await ultimoTrabajo(idEstudio);
      const r = await preguntarAsistente(limpia, { pantalla, idTrabajo });
      setHistorial((h) => [...h, { de: 'asistente', texto: r.respuesta, tema: r.tema, fuente: r.fuente }]);
      if (r.sugerencias?.length) setSugerencias(r.sugerencias);
    } catch (e) {
      setError(e);
    } finally {
      setEnviando(false);
    }
  }

  if (!abierto) {
    return (
      <button type="button" className="asistente-abrir" onClick={() => setAbierto(true)} aria-expanded="false">
        ¿Necesitas ayuda?
      </button>
    );
  }

  return (
    <aside className="asistente-panel" aria-label="Asistente de orientación">
      <div className="asistente-cabecera">
        <h2>¿Necesitas ayuda?</h2>
        <button type="button" className="asistente-cerrar" onClick={() => setAbierto(false)} aria-label="Cerrar el asistente">
          ×
        </button>
      </div>
      <div className="aviso" role="note">
        <span className="aviso-icono" aria-hidden="true">i</span>
        <p>
          Te oriento sobre el uso de Prosta-AI; no respondo preguntas de salud. {AVISO_EXPERIMENTAL}
        </p>
      </div>
      <div className="asistente-historial" aria-live="polite">
        {historial.length === 0 && (
          <p className="nota">Pregúntame cómo usar esta pantalla, cómo cargar o procesar un estudio, o qué significan Dice e IoU.</p>
        )}
        {historial.map((m, i) => (
          <div
            key={i}
            className={`asistente-msg asistente-msg-${m.de}${m.tema === 'clinico' ? ' asistente-msg-clinico' : ''}`}
          >
            {m.texto}
            {m.de === 'asistente' && (
              <span className="asistente-fuente">
                {m.fuente === 'llm'
                  ? 'Redactada por un modelo local a partir de la guía de uso: revísala en la pantalla.'
                  : 'Respuesta de la guía de uso de Prosta-AI.'}
              </span>
            )}
          </div>
        ))}
        {enviando && <p className="nota" role="status">Un momento…</p>}
        <div ref={finRef} />
      </div>
      <ErrorApi error={error} />
      <div className="asistente-sugerencias">
        {sugerencias.map((s) => (
          <button key={s} type="button" onClick={() => enviar(s)} disabled={enviando}>
            {s}
          </button>
        ))}
      </div>
      <form
        className="asistente-form"
        onSubmit={(e) => {
          e.preventDefault();
          enviar(texto);
        }}
      >
        <label htmlFor="asistente-pregunta" className="asistente-oculto">Tu pregunta</label>
        <input
          id="asistente-pregunta"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          maxLength={MAX_PREGUNTA}
          placeholder="Escribe tu pregunta…"
          autoComplete="off"
        />
        <button type="submit" className="btn btn-primario" disabled={enviando || !texto.trim()}>
          Enviar
        </button>
      </form>
    </aside>
  );
}
