"""Verify rotated EGM96 GeoTIFFs, including every stored pixel."""

import math

import numpy as np
from osgeo import gdal, osr

from shift_egm96 import NAMES, open_source, paths

gdal.UseExceptions()


def verify(name):
    source, output = paths(name)
    src = open_source(source)
    dst = gdal.Open(str(output), gdal.GA_ReadOnly)
    if dst is None:
        raise RuntimeError(f"Cannot open {output}")
    width, height = src.RasterXSize, src.RasterYSize
    assert (dst.RasterXSize, dst.RasterYSize, dst.RasterCount) == (width, height, 1)
    expected = list(src.GetGeoTransform())
    expected[0] -= 180
    assert all(math.isclose(a, b, abs_tol=1e-10, rel_tol=0)
               for a, b in zip(dst.GetGeoTransform(), expected))
    assert math.isclose(expected[0] + expected[1] / 2, -180, abs_tol=1e-10)
    source_srs, output_srs = osr.SpatialReference(), osr.SpatialReference()
    source_srs.ImportFromWkt(src.GetProjection())
    output_srs.ImportFromWkt(dst.GetProjection())
    assert source_srs.IsSame(output_srs)
    for key, value in src.GetMetadata().items():
        assert dst.GetMetadataItem(key) == value, key
    src_band, dst_band = src.GetRasterBand(1), dst.GetRasterBand(1)
    assert src_band.DataType == dst_band.DataType
    assert src_band.GetNoDataValue() == dst_band.GetNoDataValue()
    assert math.isclose(dst_band.GetScale(), float(src.GetMetadataItem("Scale")))
    assert math.isclose(dst_band.GetOffset(), float(src.GetMetadataItem("Offset")))
    half = width // 2
    for y in range(0, height, 128):
        rows = min(128, height - y)
        assert np.array_equal(dst_band.ReadAsArray(0, y, half, rows),
                              src_band.ReadAsArray(half, y, half, rows)), y
        assert np.array_equal(dst_band.ReadAsArray(half, y, half, rows),
                              src_band.ReadAsArray(0, y, half, rows)), y
    print(f"Verified {output}: metadata and all {width * height:,} pixels")


if __name__ == "__main__":
    for name in NAMES:
        verify(name)
