import Icono from './Iconos.jsx';

// Marca de Prosta-AI: recuadro azul con el marco de la ROI y el nombre (cu00_inicio.svg)
export default function Logo({ claro = false }) {
  return (
    <span className={`logo${claro ? ' logo-claro' : ''}`}>
      <span className="logo-icono"><Icono nombre="marco" tamano={20} /></span>
      <span className="logo-texto">Prosta-AI</span>
    </span>
  );
}
