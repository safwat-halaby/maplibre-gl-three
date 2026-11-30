"""Rotate the GeographicLib EGM96 grids to start at longitude -180 degrees."""

from pathlib import Path

from osgeo import gdal

gdal.UseExceptions()

ROOT = Path(__file__).resolve().parent
NAMES = ("egm96-5", "egm96-15")


def paths(name):
    directory = ROOT / name / "geoids"
    return directory / f"{name}.pgm", directory / f"{name}-uint16.tif"


def open_source(path):
    ds = gdal.Open(str(path), gdal.GA_ReadOnly)
    if ds is None:
        raise RuntimeError(f"Cannot open {path}")
    gt = ds.GetGeoTransform()
    width = ds.RasterXSize
    if (ds.RasterCount != 1 or width % 2 or gt[2] != 0 or gt[4] != 0
            or gt[1] <= 0 or abs(width * gt[1] - 360) > 1e-8
            or abs(gt[0] + gt[1] / 2) > 1e-8):
        raise ValueError(f"Unexpected grid layout: {path}")
    if not ds.GetProjection() or ds.GetMetadataItem("AREA_OR_POINT") != "Point":
        raise ValueError(f"Missing point-grid CRS or metadata: {path}")
    for key in ("Scale", "Offset"):
        if ds.GetMetadataItem(key) is None:
            raise ValueError(f"Missing {key} metadata: {path}")
        float(ds.GetMetadataItem(key))
    return ds


def convert(source, output):
    src = open_source(source)
    band = src.GetRasterBand(1)
    width, height = src.RasterXSize, src.RasterYSize
    half = width // 2
    gt = list(src.GetGeoTransform())
    gt[0] -= 180

    dst = gdal.GetDriverByName("GTiff").Create(
        str(output), width, height, 1, band.DataType,
        options=["TILED=YES", "COMPRESS=DEFLATE", "PREDICTOR=2"],
    )
    dst.SetGeoTransform(gt)
    dst.SetProjection(src.GetProjection())
    dst.SetMetadata(src.GetMetadata())
    out_band = dst.GetRasterBand(1)
    out_band.SetColorInterpretation(band.GetColorInterpretation())
    out_band.SetScale(float(src.GetMetadataItem("Scale")))
    out_band.SetOffset(float(src.GetMetadataItem("Offset")))
    if band.GetNoDataValue() is not None:
        out_band.SetNoDataValue(band.GetNoDataValue())

    # Read a small number of rows at a time; do not interpolate or alter values.
    for y in range(0, height, 128):
        rows = min(128, height - y)
        right = band.ReadAsArray(half, y, half, rows)
        left = band.ReadAsArray(0, y, half, rows)
        out_band.WriteArray(right, 0, y)
        out_band.WriteArray(left, half, y)
    dst.FlushCache()
    dst = None
    src = None
    print(f"Created {output}")


def main():
    pairs = [paths(name) for name in NAMES]
    for source, output in pairs:
        if output.exists():
            raise FileExistsError(f"Refusing to overwrite {output}")
        open_source(source)
    for source, output in pairs:
        convert(source, output)


if __name__ == "__main__":
    main()
