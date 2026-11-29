import { useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { obtenerEstudio } from '../api/cliente.js';
import { MAX_PREGUNTA } from '../api/asistente.js';
import { AVISO_EXPERIMENTAL } from '../constantes.js';
import ErrorApi from './ErrorApi.jsx';
import MensajeAsistente from './MensajeAsistente.jsx';
import useAsistente from './useAsistente.js';
import './Asistente.css';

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
// En /asistente no se muestra: esa pantalla ya es la conversación completa.
export default function Asistente() {
  const { pathname } = useLocation();
  const [abierto, setAbierto] = useState(false);
  const [texto, setTexto] = useState('');
  const finRef = useRef(null);
  const { historial, sugerencias, enviando, error, enviar } = useAsistente(async () => {
    const { pantalla, idEstudio } = pantallaDe(pathname);
    return { pantalla, idTrabajo: await ultimoTrabajo(idEstudio) };
  });

  useEffect(() => {
    finRef.current?.scrollIntoView?.({ block: 'end' });
  }, [historial, abierto]);

  if (pathname === '/asistente') return null;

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
          <MensajeAsistente key={i} mensaje={m} />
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
          if (enviando || !texto.trim()) return;
          setTexto('');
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
