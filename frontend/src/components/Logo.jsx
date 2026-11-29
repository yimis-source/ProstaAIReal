import emblema from '../assets/emblema.png';

// Marca de Prosta-AI: el emblema del logo (próstata con la red y el punto de análisis) y el nombre, con «AI» en teal
export default function Logo({ claro = false }) {
  return (
    <span className={`logo${claro ? ' logo-claro' : ''}`}>
      <img className="logo-emblema" src={emblema} alt="" width="40" height="40" />
      <span className="logo-texto">Prosta<span className="logo-ai">-AI</span></span>
    </span>
  );
}
