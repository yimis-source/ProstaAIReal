import Icono from './Iconos.jsx';

const PASOS = ['Cargar', 'Procesar', 'Visualizar'];

// Indicador Cargar -> Procesar -> Visualizar (actual: 1, 2 o 3)
export default function Pasos({ actual }) {
  return (
    <ol className="pasos" aria-label="Pasos del flujo">
      {PASOS.map((nombre, i) => {
        const n = i + 1;
        const estado = n < actual ? 'hecho' : n === actual ? 'actual' : 'pendiente';
        return (
          <li key={nombre} className={`paso paso-${estado}`} aria-current={estado === 'actual' ? 'step' : undefined}>
            <span className="paso-num">{estado === 'hecho' ? <Icono nombre="check" tamano={14} /> : n}</span>
            <span className="paso-nombre">{nombre}</span>
            {n < PASOS.length && <span className={`paso-linea${n < actual ? ' paso-linea-hecha' : ''}`} aria-hidden="true" />}
          </li>
        );
      })}
    </ol>
  );
}
