// Validación en el navegador de la carga (contrato 4.4). La API vuelve a validar todo:
// esto solo evita subir archivos que de todas formas se rechazarían. Mensajes iguales a los del contrato.
export const MB = 1024 * 1024;
export const MAX_ARCHIVO = 50 * MB;
export const MAX_ESTUDIO = 150 * MB;

export const MENSAJES = {
  sinImagen: 'Seleccione al menos un archivo de imagen.',
  formato: 'Formato no admitido. Se aceptan archivos NIfTI (.nii o .nii.gz) o una serie DICOM en .zip.',
  formatoReferencia: 'Formato no admitido. La máscara de referencia debe ser un archivo NIfTI (.nii o .nii.gz).',
  archivo: 'El archivo supera el máximo de 50 MB.',
  estudio: 'El estudio supera el máximo de 150 MB.',
  vacio: 'El archivo está dañado o no es un NIfTI válido.',
};

export const esNifti = (nombre) => /\.nii(\.gz)?$/i.test(nombre);
export const esZip = (nombre) => /\.zip$/i.test(nombre);
// La imagen puede ser NIfTI o una serie DICOM en .zip; la referencia, solo NIfTI
export const esImagen = (nombre) => esNifti(nombre) || esZip(nombre);

// Devuelve el mensaje del primer problema o '' si la selección es válida
export function validarCarga(imagen, referencia) {
  if (!imagen) return MENSAJES.sinImagen;
  if (!esImagen(imagen.name)) return MENSAJES.formato;
  if (referencia && !esNifti(referencia.name)) return MENSAJES.formatoReferencia;
  for (const f of [imagen, referencia].filter(Boolean)) {
    if (f.size === 0) return MENSAJES.vacio;
    // En DICOM cuenta el .zip tal como se sube
    if (f.size > MAX_ARCHIVO) return MENSAJES.archivo;
  }
  const total = imagen.size + (referencia ? referencia.size : 0);
  if (total > MAX_ESTUDIO) return MENSAJES.estudio;
  return '';
}

export function formatoTamano(bytes) {
  if (bytes < MB) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  return `${(bytes / MB).toFixed(1).replace('.', ',')} MB`;
}
