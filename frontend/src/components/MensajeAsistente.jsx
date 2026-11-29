// Un mensaje de la conversación con el asistente (panel y pantalla). Las respuestas indican su fuente.
// El rechazo de una pregunta de salud se muestra como aviso informativo, no como error (HE-17); conserva
// la clase asistente-msg-clinico para las pruebas de recorrido.
const PASO = /^(\d+)\.\s+(.*)$/;

// Separa el texto en párrafos y listas numeradas («1. …») para mostrar cada paso con su número
function bloques(texto) {
  const salida = [];
  for (const linea of String(texto ?? '').split('\n')) {
    const limpia = linea.trim();
    if (!limpia) continue;
    const paso = PASO.exec(limpia);
    const ultimo = salida[salida.length - 1];
    if (paso) {
      if (ultimo?.tipo === 'pasos') ultimo.items.push([paso[1], paso[2]]);
      else salida.push({ tipo: 'pasos', items: [[paso[1], paso[2]]] });
    } else {
      salida.push({ tipo: 'parrafo', texto: limpia });
    }
  }
  return salida;
}

function TextoConPasos({ texto }) {
  return bloques(texto).map((b, i) =>
    b.tipo === 'pasos' ? (
      <ol key={i} className="asistente-pasos">
        {b.items.map(([n, t], j) => (
          <li key={j}>
            <span className="asistente-paso-num" aria-hidden="true">{n}</span>
            <span>{t}</span>
          </li>
        ))}
      </ol>
    ) : (
      <p key={i} className="asistente-parrafo">{b.texto}</p>
    ),
  );
}

function Fuente({ m }) {
  if (m.de !== 'asistente' || m.sinFuente) return null;
  return (
    <span className="asistente-fuente">
      {m.fuente === 'llm'
        ? 'Redactada por un modelo local a partir de la guía de uso: revísala en la pantalla.'
        : 'Respuesta de la guía de uso de Prosta-AI.'}
    </span>
  );
}

// `autor` (pantalla completa): etiqueta «Prosta-AI»/«Tú» sobre la burbuja y pasos numerados.
export default function MensajeAsistente({ mensaje: m, autor = false }) {
  const clinico = m.tema === 'clinico';
  const clases = `asistente-msg asistente-msg-${m.de}${clinico ? ' asistente-msg-clinico asistente-msg-informativo' : ''}`;
  const alcance = clinico && <span className="asistente-msg-alcance">Fuera del alcance del asistente</span>;

  if (!autor) {
    return (
      <div className={clases}>
        {alcance}
        {m.texto}
        <Fuente m={m} />
      </div>
    );
  }

  return (
    <div className={`asistente-fila asistente-fila-${m.de}`}>
      <span className="asistente-fila-autor">{m.de === 'usuario' ? 'Tú' : 'Prosta-AI'}</span>
      <div className={clases}>
        {alcance}
        {m.de === 'usuario' ? m.texto : <TextoConPasos texto={m.texto} />}
        <Fuente m={m} />
      </div>
    </div>
  );
}
