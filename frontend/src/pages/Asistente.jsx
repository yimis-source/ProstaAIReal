import { useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { MAX_PREGUNTA } from '../api/asistente.js';
import { AVISO_EXPERIMENTAL } from '../constantes.js';
import ErrorApi from '../components/ErrorApi.jsx';
import MensajeAsistente from '../components/MensajeAsistente.jsx';
import useAsistente from '../components/useAsistente.js';
import '../components/Asistente.css';
import './Asistente.css';

const SALUDO =
  'Hola. Te oriento sobre el uso de Prosta-AI: cargar un estudio, seguir el procesamiento y revisar la ROI. ' +
  'Elige una pregunta de la derecha o escribe la tuya.';

// Sugerencias por tema: cada una es la pregunta modelo de un tema de la guía de uso
const TEMAS = [
  ['Para empezar', ['¿Qué puede hacer este asistente?', '¿Cómo funciona la aplicación?', '¿Cómo accedo por primera vez?']],
  ['Cargar', ['¿Cómo cargo un estudio?', '¿Qué formatos y tamaños se aceptan?', '¿Para qué sirve la máscara de referencia?']],
  ['Procesar', ['¿Cómo proceso un estudio?', '¿Qué son las cinco etapas?', '¿Qué hago si el procesamiento falla?']],
  ['ROI y métricas', ['¿Cómo veo la ROI?', '¿Qué es la ROI?', '¿Qué significan Dice e IoU?']],
  ['Mis estudios', ['¿Dónde veo mis estudios anteriores?', '¿Quién puede ver mis estudios?', '¿Qué significan los mensajes de error?']],
];

// Con ?trabajo=<id> el asistente responde con los datos de ese trabajo
const DEL_TRABAJO = [
  '¿En qué estado va este trabajo?',
  '¿Qué Dice e IoU obtuvo este trabajo?',
  '¿Cuántos cortes tiene este estudio?',
  '¿Por qué falló este trabajo?',
];

const HACE = [
  'Explica qué hace cada pantalla y cómo seguir el flujo',
  'Resuelve dudas de carga, formatos y mensajes de error',
  'Describe las etapas del procesamiento y los controles del visor',
  'Explica Dice e IoU como medidas de solapamiento',
];
const NO_HACE = [
  'No da opiniones médicas: rechaza esas preguntas',
  'No opina sobre las imágenes ni sobre la ROI',
  'No toma decisiones por ti',
  'No cambia ni borra tus datos',
];

function idDe(valor) {
  return /^[1-9]\d{0,9}$/.test(valor || '') ? Number(valor) : null;
}

// CU06 (RF-20 a RF-22): pantalla completa del asistente. Usa la misma lógica que el panel lateral
// (useAsistente); la conversación dura lo que la sesión en esta pantalla y no se guarda en el servidor.
export default function Asistente() {
  const [params] = useSearchParams();
  const crudo = params.get('trabajo');
  const idTrabajo = idDe(crudo);
  const [texto, setTexto] = useState('');
  const listaRef = useRef(null);
  const { historial, sugerencias, enviando, error, enviar, reiniciar } = useAsistente(
    () => ({ pantalla: 'asistente', idTrabajo }),
    ['¿Qué hago aquí?', '¿Qué puede hacer este asistente?', '¿Cómo funciona la aplicación?'],
  );

  // Desplaza solo la lista de mensajes, no toda la página
  useEffect(() => {
    const lista = listaRef.current;
    if (lista) lista.scrollTop = lista.scrollHeight;
  }, [historial, enviando]);

  function enviarTexto(e) {
    e.preventDefault();
    if (enviando || !texto.trim()) return;
    setTexto('');
    enviar(texto);
  }

  return (
    <section className="asistente-pagina">
      <div className="asistente-pagina-cabeza">
        <div>
          <h1>Asistente</h1>
          <p className="subtitulo">Orientación opcional para usar Prosta-AI y comprender su flujo de trabajo.</p>
        </div>
        <button type="button" className="btn" onClick={reiniciar} disabled={enviando || historial.length === 0}>
          Nueva conversación
        </button>
      </div>

      <div className="aviso" role="note">
        <span className="aviso-icono" aria-hidden="true">i</span>
        <p>
          Responde sobre controles, archivos y etapas de la aplicación; no responde preguntas de salud.{' '}
          {AVISO_EXPERIMENTAL}
        </p>
      </div>

      <div className="asistente-pagina-cuerpo">
        <div className="tarjeta asistente-chat">
          <div className="asistente-chat-cabeza">
            <div>
              <strong>Asistente de uso</strong>
              <p className="nota">
                {idTrabajo ? `Con el contexto del trabajo ${idTrabajo}` : 'Ayuda sobre Prosta-AI'}
              </p>
            </div>
            <span className="etiqueta etiqueta-info">Experimental</span>
          </div>
          {crudo !== null && !idTrabajo && (
            <p className="nota asistente-pagina-nota">El trabajo indicado no es válido; respondo sin contexto.</p>
          )}
          <div className="asistente-historial asistente-chat-lista" ref={listaRef} aria-live="polite">
            <MensajeAsistente mensaje={{ de: 'asistente', texto: SALUDO, fuente: 'reglas' }} autor />
            {historial.map((m, i) => (
              <MensajeAsistente key={i} mensaje={m} autor />
            ))}
            {enviando && <p className="nota" role="status">Un momento…</p>}
          </div>
          <ErrorApi error={error} />
          <div className="asistente-sugerencias" role="group" aria-label="Preguntas relacionadas">
            {sugerencias.map((s) => (
              <button key={s} type="button" onClick={() => enviar(s)} disabled={enviando}>
                {s}
              </button>
            ))}
          </div>
          <form className="asistente-form" onSubmit={enviarTexto}>
            <label htmlFor="asistente-pagina-pregunta" className="asistente-oculto">Tu pregunta</label>
            <input
              id="asistente-pagina-pregunta"
              value={texto}
              onChange={(e) => setTexto(e.target.value)}
              maxLength={MAX_PREGUNTA}
              placeholder="Pregunta sobre el uso de Prosta-AI…"
              autoComplete="off"
            />
            <button type="submit" className="btn btn-primario" disabled={enviando || !texto.trim()}>
              Enviar
            </button>
          </form>
          <p className="nota asistente-pagina-nota">No incluyas datos personales. Las respuestas pueden contener errores.</p>
        </div>

        <aside className="asistente-lado">
          <h2>Puedes preguntar</h2>
          {idTrabajo && (
            <div className="asistente-tema">
              <h3>Sobre el trabajo {idTrabajo}</h3>
              {DEL_TRABAJO.map((s) => (
                <button key={s} type="button" className="asistente-sugerencia" onClick={() => enviar(s)} disabled={enviando}>
                  {s}
                </button>
              ))}
            </div>
          )}
          {TEMAS.map(([tema, preguntas]) => (
            <div key={tema} className="asistente-tema">
              <h3>{tema}</h3>
              {preguntas.map((s) => (
                <button key={s} type="button" className="asistente-sugerencia" onClick={() => enviar(s)} disabled={enviando}>
                  {s}
                </button>
              ))}
            </div>
          ))}
          <div className="tarjeta asistente-alcance">
            <p className="tarjeta-titulo">Qué hace</p>
            <ul className="asistente-lista asistente-lista-si">
              {HACE.map((a) => <li key={a}>{a}</li>)}
            </ul>
            <p className="tarjeta-titulo">Qué no hace</p>
            <ul className="asistente-lista asistente-lista-no">
              {NO_HACE.map((a) => <li key={a}>{a}</li>)}
            </ul>
            <p className="nota">Solo orienta: tú decides qué hacer y todo se puede comprobar en la pantalla.</p>
          </div>
        </aside>
      </div>
    </section>
  );
}
