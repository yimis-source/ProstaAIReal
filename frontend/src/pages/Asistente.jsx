import { useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { MAX_PREGUNTA } from '../api/asistente.js';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import ErrorApi from '../components/ErrorApi.jsx';
import Icono from '../components/Iconos.jsx';
import MensajeAsistente from '../components/MensajeAsistente.jsx';
import useAsistente from '../components/useAsistente.js';
import '../components/Asistente.css';
import './Asistente.css';

const SALUDO =
  'Hola. Puedo ayudarte a cargar archivos de prueba, seguir el procesamiento y usar el comparador de ROI. ' +
  '¿Qué te gustaría explorar?';

// Las tres preguntas del diseño (cu06_asistente.svg); el resto se despliega con «Ver más preguntas»
const PRINCIPALES = [
  '¿Qué formatos puedo cargar?',
  '¿Qué significa cada etapa del procesamiento?',
  '¿Cómo cambio de corte o ajusto la opacidad?',
];

// Más sugerencias por tema: cada una es la pregunta modelo de un tema de la guía de uso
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

const AYUDA = [
  'Carga y validación de archivos',
  'Navegación por el flujo',
  'Controles del comparador',
  'Limitaciones de la ROI',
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

function Sugerencia({ texto, onClick, disabled }) {
  return (
    <button type="button" className="asistente-sugerencia" onClick={onClick} disabled={disabled}>
      <span>{texto}</span>
      <Icono nombre="diagonal" tamano={16} />
    </button>
  );
}

// Bloque que se abre y cierra animando altura y opacidad; cerrado queda oculto (visibility) y fuera
// del orden de tabulación
function Desplegable({ id, abierto, children }) {
  return (
    <div id={id} className={`asistente-desplegable${abierto ? ' abierto' : ''}`}>
      <div className="asistente-desplegable-interior">{children}</div>
    </div>
  );
}

// CU06 (RF-20 a RF-22): pantalla completa del asistente. Usa la misma lógica que el panel lateral
// (useAsistente); la conversación dura lo que la sesión en esta pantalla y no se guarda en el servidor.
export default function Asistente() {
  const [params] = useSearchParams();
  const crudo = params.get('trabajo');
  const idTrabajo = idDe(crudo);
  const [texto, setTexto] = useState('');
  const [masPreguntas, setMasPreguntas] = useState(false);
  const [verLimites, setVerLimites] = useState(false);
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
      <EncabezadoPagina
        titulo="Asistente IA"
        subtitulo="Orientación opcional para usar Prosta-AI y comprender su flujo de trabajo."
      >
        <button type="button" className="btn btn-secundario asistente-nueva" onClick={reiniciar}
          disabled={enviando || historial.length === 0}>
          <Icono nombre="editar" tamano={18} />
          Nueva conversación
        </button>
      </EncabezadoPagina>

      <div className="asistente-banda" role="note">
        <Icono nombre="info" tamano={18} />
        <strong>No ofrece interpretación clínica</strong>
        <span className="asistente-banda-separador" aria-hidden="true" />
        <span>Responde sobre controles, archivos y etapas de la aplicación.</span>
      </div>

      <div className="asistente-pagina-cuerpo">
        <div className="asistente-chat">
          <div className="asistente-chat-cabeza">
            <span className="asistente-chat-icono" aria-hidden="true"><Icono nombre="conversa" tamano={18} /></span>
            <div className="asistente-chat-titulo">
              <strong>Asistente de uso</strong>
              <span>{idTrabajo ? `Con el contexto del trabajo ${idTrabajo}` : 'Ayuda sobre Prosta-AI'}</span>
            </div>
            <span className="asistente-chip"><span className="asistente-chip-punto" aria-hidden="true" />Experimental</span>
          </div>
          {crudo !== null && !idTrabajo && (
            <p className="asistente-pie-nota asistente-aviso-trabajo">El trabajo indicado no es válido; respondo sin contexto.</p>
          )}
          <div className="asistente-chat-lista" ref={listaRef} aria-live="polite">
            <MensajeAsistente mensaje={{ de: 'asistente', texto: SALUDO, sinFuente: true }} autor />
            {historial.map((m, i) => (
              <MensajeAsistente key={i} mensaje={m} autor />
            ))}
            {enviando && (
              <div className="asistente-fila asistente-fila-asistente">
                <span className="asistente-fila-autor">Prosta-AI</span>
                <div className="asistente-escribiendo" role="status">
                  <span className="asistente-oculto">Un momento…</span>
                  <i aria-hidden="true" /><i aria-hidden="true" /><i aria-hidden="true" />
                </div>
              </div>
            )}
          </div>
          <div className="asistente-chat-pie">
            <ErrorApi error={error} />
            {historial.length > 0 && !enviando && sugerencias.length > 0 && (
              <div className="asistente-relacionadas" role="group" aria-label="Preguntas relacionadas">
                {sugerencias.map((s) => (
                  <button key={s} type="button" onClick={() => enviar(s)} disabled={enviando}>
                    {s}
                  </button>
                ))}
              </div>
            )}
            <form className="asistente-caja" onSubmit={enviarTexto}>
              <label htmlFor="asistente-pagina-pregunta" className="asistente-oculto">Tu pregunta</label>
              <input
                id="asistente-pagina-pregunta"
                value={texto}
                onChange={(e) => setTexto(e.target.value)}
                maxLength={MAX_PREGUNTA}
                placeholder="Pregunta sobre el uso de Prosta-AI…"
                autoComplete="off"
              />
              <button type="submit" className="asistente-enviar" aria-label="Enviar" title="Enviar"
                disabled={enviando || !texto.trim()}>
                <Icono nombre="arriba" tamano={18} />
              </button>
            </form>
            <p className="asistente-pie-nota">No incluyas datos personales. Las respuestas pueden contener errores.</p>
          </div>
        </div>

        <aside className="asistente-lado">
          <h2>Puedes preguntar</h2>
          {idTrabajo && (
            <div className="asistente-tema">
              <h3>Sobre el trabajo {idTrabajo}</h3>
              {DEL_TRABAJO.map((s) => (
                <Sugerencia key={s} texto={s} onClick={() => enviar(s)} disabled={enviando} />
              ))}
            </div>
          )}
          <div className="asistente-tema asistente-principales">
            {PRINCIPALES.map((s) => (
              <Sugerencia key={s} texto={s} onClick={() => enviar(s)} disabled={enviando} />
            ))}
          </div>
          <button type="button" className="asistente-ver-mas" aria-expanded={masPreguntas}
            aria-controls="asistente-mas-preguntas" onClick={() => setMasPreguntas((v) => !v)}>
            {masPreguntas ? 'Ver menos preguntas' : 'Ver más preguntas'}
            <Icono nombre="abajo" tamano={16} />
          </button>
          <Desplegable id="asistente-mas-preguntas" abierto={masPreguntas}>
            {TEMAS.map(([tema, preguntas]) => (
              <div key={tema} className="asistente-tema">
                <h3>{tema}</h3>
                {preguntas.map((s) => (
                  <Sugerencia key={s} texto={s} onClick={() => enviar(s)} disabled={enviando} />
                ))}
              </div>
            ))}
          </Desplegable>

          <div className="asistente-ayuda">
            <h3>En qué puede ayudarte</h3>
            <ul className="asistente-checks">
              {AYUDA.map((a) => (
                <li key={a}><Icono nombre="check" tamano={16} />{a}</li>
              ))}
            </ul>
            <button type="button" className="asistente-ver-mas asistente-ver-limites" aria-expanded={verLimites}
              aria-controls="asistente-limites" onClick={() => setVerLimites((v) => !v)}>
              Qué no hace
              <Icono nombre="abajo" tamano={16} />
            </button>
            <Desplegable id="asistente-limites" abierto={verLimites}>
              <ul className="asistente-checks asistente-checks-no">
                {NO_HACE.map((a) => (
                  <li key={a}><Icono nombre="cruz" tamano={14} />{a}</li>
                ))}
              </ul>
              <p className="asistente-ayuda-nota">
                También explica Dice e IoU como medidas de solapamiento y los mensajes de error. Solo orienta: tú
                decides qué hacer y todo se puede comprobar en la pantalla.
              </p>
            </Desplegable>
          </div>

          <p className="asistente-escudo">
            <Icono nombre="escudoLinea" tamano={18} />
            <span>Este asistente no evalúa imágenes ni determina el significado clínico de una ROI.</span>
          </p>
        </aside>
      </div>
    </section>
  );
}
