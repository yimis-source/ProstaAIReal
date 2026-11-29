"""Genera series DICOM sintéticas (sin datos de personas) y zips de prueba de zip slip."""
import io, sys, zipfile, time
import numpy as np, SimpleITK as sitk
out = sys.argv[1]
arr = (np.random.default_rng(0).random((16, 64, 64)) * 1000).astype(np.int16)
img = sitk.GetImageFromArray(arr); img.SetSpacing((0.6, 0.6, 3.0))
uid = "1.2.826.0.1.3680043.2.1125." + str(int(time.time()))
cortes = []
w = sitk.ImageFileWriter(); w.KeepOriginalImageUIDOn()
import tempfile, os
tmp = tempfile.mkdtemp(dir=out)
for k in range(arr.shape[0]):
    s = img[:, :, k]
    for t, v in [("0008|0060", "MR"), ("0010|0010", "SINTETICO^PRUEBA"), ("0010|0020", "QA-0000"),
                 ("0020|000e", uid), ("0020|000d", uid + ".1"), ("0020|0013", str(k + 1)),
                 ("0020|0032", f"0\\0\\{k*3.0}"), ("0020|0037", "1\\0\\0\\0\\1\\0"),
                 ("0028|0030", "0.6\\0.6"), ("0018|0050", "3.0"), ("0008|0016", "1.2.840.10008.5.1.4.1.1.4"),
                 ("0008|0018", uid + f".2.{k}")]:
        s.SetMetaData(t, v)
    p = os.path.join(tmp, f"c{k:03d}.dcm"); w.SetFileName(p); w.Execute(s); cortes.append(p)
def zipear(nombre, ruta_de):
    # Con ZipInfo la ruta queda tal cual: ZipFile.write quita la «/» inicial y el .zip «absoluto» salía relativo (D-055)
    with zipfile.ZipFile(os.path.join(out, nombre), "w") as z:
        for k, p in enumerate(cortes):
            info = zipfile.ZipInfo("c.dcm", date_time=time.localtime()[:6])
            info.filename = ruta_de(k)
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(p, "rb") as f:
                z.writestr(info, f.read())
zipear("serie_valida.zip", lambda k: f"serie/c{k:03d}.dcm")
zipear("zip_slip_relativa.zip", lambda k: f"../../../../tmp/prosta_zipslip/c{k:03d}.dcm")
zipear("zip_slip_absoluta.zip", lambda k: f"/tmp/prosta_zipslip_abs/c{k:03d}.dcm")
zipear("zip_slip_mixta.zip", lambda k: f"serie/c{k:03d}.dcm" if k else "serie/../../fuera.dcm")
for nombre in ("zip_slip_relativa.zip", "zip_slip_absoluta.zip", "zip_slip_mixta.zip"):
    print(nombre, zipfile.ZipFile(os.path.join(out, nombre)).namelist()[:1])
for p in cortes: os.remove(p)
os.rmdir(tmp)
print(os.listdir(out))
