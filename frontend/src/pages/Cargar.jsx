import { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { cargarEstudio } from '../api/cliente.js';
import EncabezadoPagina from '../components/EncabezadoPagina.jsx';
import ErrorApi from '../components/ErrorApi.jsx';
import Icono from '../components/Iconos.jsx';
import Pasos from '../components/Pasos.jsx';
import { esImagen, esNifti, formatoTamano, MAX_ARCHIVO, validarCarga } from '../validacion.js';

const NOMBRES = { archivos: 'Imagen T2', referencia: 'Máscara de referencia' };

// Problema de un archivo antes de enviarlo (la API vuelve a validar todo)
function problemaDe(archivo, admiteZip) {
  if (!archivo) return '';
  const admitido = admiteZip ? esImagen : esNifti;
  if (!admitido(archivo.name)) return 'Formato no admitido';
  if (archivo.size > MAX_ARCHIVO) return 'Supera 50 MB';
  return '';
}

// Zona para arrastrar o elegir un archivo (NIfTI, o DICOM en .zip si `admiteZip`), como en cu02_cargar.svg
function ZonaArchivo({ id, titulo, ayuda, archivo, onCambio, opcional, admiteZip, compacta }) {
  const entrada = useRef(null);
  const [encima, setEncima] = useState(false);

  function soltar(e) {
    e.preventDefault();
    setEncima(false);
    const f = e.dataTransfer.files && e.dataTransfer.files[0];
    if (f) onCambio(f);
  }

  return (
    <div className={`zona${compacta ? ' zona-compacta' : ''}${encima ? ' zona-encima' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setEncima(true); }} onDragLeave={() => setEncima(false)} onDrop={soltar}>
      {!compacta && <span className="icono-nube" aria-hidden="true"><Icono nombre="nube" tamano={28} /></span>}
      <div className="zona-texto">
        <p className="zona-titulo">{titulo}{opcional && <span className="etiqueta">Opcional</span>}</p>
        <p className="nota">{ayuda}</p>
      </div>
      <input ref={entrada} id={id} type="file" accept={admiteZip ? '.nii,.gz,.zip' : '.nii,.gz'} hidden
        onChange={(e) => { onCambio(e.target.files[0] || null); e.target.value = ''; }} />
      <button type="button" className="btn btn-secundario" onClick={() => entrada.current.click()}>
        <Icono nombre="mas" tamano={16} />{archivo ? 'Cambiar archivo' : 'Seleccionar archivo'}
      </button>
    </div>
  );
}

// Fila de «Archivos seleccionados»: nombre, tamaño, barra de validación y quitar
function FilaArchivo({ archivo, rol, problema, onQuitar }) {
  return (
    <li className={`archivo${problema ? ' archivo-error' : ''}`}>
      <span className={`archivo-icono${problema ? ' archivo-icono-error' : ''}`} aria-hidden="true">
        <Icono nombre={problema ? 'cruz' : 'archivo'} tamano={18} />
      </span>
      <div className="archivo-cuerpo">
        <div className="archivo-fila">
          <p className="archivo-nombre">{archivo.name}</p>
          <span className={problema ? 'archivo-excluido' : 'archivo-porcentaje'}>{problema ? 'Excluido' : '100 %'}</span>
        </div>
        {!problema && <div className="archivo-barra"><span /></div>}
        <div className="archivo-fila">
          <p className="nota">{formatoTamano(archivo.size)} · {rol}{problema ? ` · ${problema}` : ''}</p>
          <span className={problema ? 'archivo-excluido' : 'archivo-valido'}>{problema ? 'Archivo rechazado' : 'Validado · Listo para enviar'}</span>
        </div>
      </div>
      <button type="button" className="archivo-quitar" onClick={onQuitar} aria-label={`Quitar ${archivo.name}`}>
        <Icono nombre="cruz" tamano={16} />
      </button>
    </li>
  );
}

// CU02: carga de un estudio (imagen NIfTI o DICOM en .zip y máscara de referencia opcional)
export default function Cargar() {
  const navegar = useNavigate();
  const [imagen, setImagen] = useState(null);
  const [referencia, setReferencia] = useState(null);
  const [error, setError] = useState(null);
  const [enviando, setEnviando] = useState(false);

  const archivos = [
    imagen && { archivo: imagen, rol: 'Imagen T2', problema: problemaDe(imagen, true), quitar: () => setImagen(null) },
    referencia && { archivo: referencia, rol: 'Máscara de referencia', problema: problemaDe(referencia, false), quitar: () => setReferencia(null) },
  ].filter(Boolean);
  const validos = archivos.filter((a) => !a.problema);
  const excluidos = archivos.length - validos.length;
  const total = validos.reduce((t, a) => t + a.archivo.size, 0);

  async function enviar(e) {
    e.preventDefault();
    setError(null);
    const problema = validarCarga(imagen, referencia);
    if (problema) return setError(problema);
    setEnviando(true);
    try {
      const estudio = await cargarEstudio(imagen, referencia);
      navegar(`/estudios/${estudio.id}/estado`);
    } catch (err) {
      setError(err);
      setEnviando(false);
    }
  }

  return (
    <section>
      <EncabezadoPagina titulo="Cargar estudios"
        subtitulo="Añade tus archivos de prueba para preparar un estudio anónimo." />
      <Pasos actual={1} />

      <form className="carga" onSubmit={enviar} noValidate>
        <div className="carga-principal">
          <ZonaArchivo id="imagen" titulo="Arrastra tu imagen de prueba aquí" archivo={imagen} onCambio={setImagen} admiteZip
            ayuda="Imagen T2: DICOM en .zip o NIfTI (.nii, .nii.gz) · hasta 50 MB" />
          <ZonaArchivo id="referencia" titulo="Máscara de referencia" opcional compacta archivo={referencia} onCambio={setReferencia}
            ayuda="Si la cargas, al procesar se calculan Dice e IoU contra ella. NIfTI de hasta 50 MB." />

          {archivos.length > 0 && (
            <div className="tarjeta lista-archivos-tarjeta">
              <div className="lista-archivos-cabeza">
                <p className="tarjeta-titulo">Archivos seleccionados</p>
                <span className="chip-gris"><span className="punto" aria-hidden="true" />
                  {validos.length} {validos.length === 1 ? 'válido' : 'válidos'}{excluidos ? ` · ${excluidos} ${excluidos === 1 ? 'excluido' : 'excluidos'}` : ''}
                </span>
              </div>
              <ul className="lista-archivos">
                {archivos.map((a) => (
                  <FilaArchivo key={a.rol} archivo={a.archivo} rol={a.rol} problema={a.problema} onQuitar={a.quitar} />
                ))}
              </ul>
            </div>
          )}
        </div>

        <aside className="carga-lado">
          <div className="tarjeta">
            <p className="tarjeta-titulo estudio-prueba">Estudio de prueba</p>
            <p className="cifra-titulo">ID ANÓNIMO ASIGNADO</p>
            <p className="codigo codigo-pendiente">EST-····</p>
            <p className="nota">La API asigna el código al cargar y no guarda el nombre original del archivo.</p>
            <dl className="resumen resumen-carga">
              <dt>Archivos válidos</dt><dd>{validos.length}</dd>
              <dt>Tamaño total</dt><dd>{total ? formatoTamano(total) : '—'}</dd>
              <dt>Máximo del estudio</dt><dd>150 MB</dd>
            </dl>
            {excluidos > 0 && <p className="nota">El archivo rechazado no se incluirá en el procesamiento.</p>}
          </div>
          <div className="tarjeta tarjeta-teal">
            <Icono nombre="escudo" tamano={22} />
            <p className="tarjeta-titulo">Se eliminan los metadatos de texto o se rechaza el archivo</p>
            <p>Usa únicamente archivos de prueba sin datos personales. No incluyas nombres en los archivos. De un DICOM se
              guarda solo la imagen, sin sus datos.</p>
          </div>
        </aside>

        <div className="carga-pie">
          <ErrorApi error={error} nombres={NOMBRES} />
          <div className="carga-pie-fila">
            <p className="nota carga-listo">
              {imagen && !problemaDe(imagen, true) && (
                <><Icono nombre="check" tamano={18} /> {validos.length} {validos.length === 1 ? 'archivo validado' : 'archivos validados'}. El estudio está listo.</>
              )}
            </p>
            <button className="btn btn-primario" disabled={enviando || !imagen}>
              <Icono nombre="flecha" tamano={18} />{enviando ? 'Enviando…' : 'Continuar a procesamiento'}
            </button>
          </div>
        </div>
      </form>
    </section>
  );
}
