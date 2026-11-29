// Un mensaje de la conversación con el asistente (panel y pantalla). Las respuestas indican su fuente
// y el rechazo de una pregunta clínica se marca en rojo.
export default function MensajeAsistente({ mensaje: m, autor = false }) {
  return (
    <div className={`asistente-msg asistente-msg-${m.de}${m.tema === 'clinico' ? ' asistente-msg-clinico' : ''}`}>
      {autor && <span className="asistente-autor">{m.de === 'usuario' ? 'Tú' : 'Prosta-AI'}</span>}
      {m.texto}
      {m.de === 'asistente' && (
        <span className="asistente-fuente">
          {m.fuente === 'llm'
            ? 'Redactada por un modelo local a partir de la guía de uso: revísala en la pantalla.'
            : 'Respuesta de la guía de uso de Prosta-AI.'}
        </span>
      )}
    </div>
  );
}
