EGM96 and EGM2008 data was originally released by the NGA under the public domain. The raw files I used are the GeographicLib files which were obtained from: https://sourceforge.net/projects/geographiclib/files/geoids-distrib/
They were converted to better fit this project, as described below.

```
egm96-5.pgm
egm96-5.pgm.aux.xml
egm96-5.wld
egm96-15.pgm
egm96-15.pgm.aux.xml
egm96-15.wld
// The egm2008 files were also obtained but are not currently used.
```

The files use a 16-bit binary PGM (Portable Graymap). Each pixel is an unsigned integer, not a height directly. The decode formula is:

```
heightInMeters = offset + scale x pixelValue
```

For example, GeographicLib documents this header for egm96-5.pgm in the xml metadata:

```
P5
# ...
# Offset -108
# Scale 0.003
# ...
```

So a stored value of 40000 represents:
-108 + 0.003 x 40000 = 12 meters


The PGM also start at east 0 which is a bit less convenient to work with. The python scripts produce `egm96-5-uint16.tif` and `egm96-15-uint16.tif` which are:

- Shifted so that they start at east -180. Essentially the right half of the dataset changes places with its left half.
- Very small - internally it is still stored as a 16 BIT unisgned integer rather than a float. The offset and scale are included in the tiff metadata. It is also compressed losslessly.

## How to run

Run `run_egm96.ps1` from PowerShell. It sets the gdal/qgis path and runs python.

The scripts require Python GDAL and NumPy, supplied by QGIS.
Extract the GeographicLib distributions into this directory so that the source
files are located at `egm96-5/geoids/egm96-5.pgm` and
`egm96-15/geoids/egm96-15.pgm`, alongside their auxiliary files.

```powershell
powershell -ExecutionPolicy Bypass -File .\run_egm96.ps1 -Action convert
powershell -ExecutionPolicy Bypass -File .\run_egm96.ps1 -Action verify
```

The conversion writes `egm96-5-uint16.tif` and `egm96-15-uint16.tif` to their
respective `geoids` folders and refuses to overwrite existing outputs. To rerun
it, move or rename those output files first.
To use another QGIS installation, pass `-QgisRoot 'C:\path\to\QGIS'` to the launcher; it expects the installation's Python 3.12.

Outputs are losslessly compressed GeoTIFFs. Stored values remain UInt16, not height in metres. The files included in this directory are the outputs of the script that were copied here.

The first pixel centre is at -180 degrees,
so the western raster edge is half a pixel west of -180. Similarly, the latitude edges extend half a pixel beyond the poles. The conversion does not interpolate at all; the exact same pixels in the GeographicLib data are present in the output data.

The conversion scripts are completely AI-authored but human-verified. This readme is mostly human-authored with some light AI assistance.