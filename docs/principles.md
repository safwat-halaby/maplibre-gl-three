## Core Principles

### Object hierarchy and lifecycle

A `ThreeDManager` owns layers. Each layer owns "assets" and Three.js primitives (scene, camera, etc.). The primitives allow direct Three.js access, while the "assets" are convenience wrappers, and they ultimately manipulate the same primitives. Currently the only asset type is the 3D Tiles asset, created with [`tilesAsset = await layer.load3dTiles()`](api/index.md#load3dtiles).

A `ThreeDManager` is associated with one MapLibre map. On the rare occasion of using multiple MapLibre maps, you should use multiple `ThreeDManager` objects, one for each map.

**Lifecycle related functions:**

- `threeDManager.destroy()` Destroys all managed layers, and all assets managed by those layers.
- `layer.destroy()` Destroys the layer and destroys all its assets.
- `asset.destroy()` Destroys a specific asset. If it's a 3D Tiles asset, frees all internal data associated with the 3D Tiles model.
- MapLibre's [`map.removeLayer(layer.id)`](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/#removelayer) Detaches the layer and disposes its renderer; preserves the scene and assets for reattachment.
- MapLibre's  [`map.addLayer(layer)`](https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/#addlayer) Creates a new renderer and (re)attaches the existing content.

A destroyed layer will call Three.js's [`scene.clear()`](https://threejs.org/docs/#api/en/core/Object3D.clear). Any additional disposals are caller-owned. You should take care of disposing any materials, textures, meshes etc that you created yourself.

### Layer order and depth

By default, the layers honor the MapLibre Style Spec layer order. Any layer below your layer renders below it, and any layer above renders above it. You can modify this using the layer's separator options when creating a layer.

You can also create multiple layers to control depth in a finegrained way.

Within a layer itself, depth is ruled by distance from camera by default. Nearer objects can occlude further objects. This can be manipulated via the Three.js primitives.

### Heights and datums

*Recommended backround knowledge: Understanding the difference between 3D Tiles and MapLibre's 3D terrain.*

Georeferenced 3D Tiles work in ECEF coordinates; a 3-number coordinate representing an offset from the Earth's core. `[0, 0, 0]` is the Earth's center. ECEF does not really care about sea level.

On the other hand, MapLibre uses longitude/latitude, and the MapLibre 3D terrain uses height above sea level (orthometric height).

As strange as it sounds, sea level is [not uniform](https://en.wikipedia.org/wiki/Geoid), so converting from ECEF to MapLibre's height cannot happen with pure math alone, and requires a dataset known as a vertical datum. By default, this library loads the low-res 1.19MiB 15-arcminute EGM96 grid from jsDelivr as soon as the `threeDManager` is initialized. The vertical datum is used whenever you convert from ECEF to `lngLatAlt` or vice versa.

You can configure a different URL to fetch from, or you can disable the vertical datum altogether, in which case any ECEF to `lngLatAlt` will yield ellipsoidal height, and not sea-level height. The CDN urls are currently: 

```md
## 15-minute - 1.19MiB - default

https://cdn.jsdelivr.net/npm/maplibre-gl-three@3.1.0/www/datasets/vertical-datum/egm96-15-uint16.tif

## 5-minute - 6.25MiB

https://cdn.jsdelivr.net/npm/maplibre-gl-three@3.1.0/www/datasets/vertical-datum/egm96-5-uint16.tif
```

The 5-minute dataset is high-resolution but is larger. For the accuracy tradeoffs between the two datasets, please refer to the [GeographicLib docs](https://geographiclib.sourceforge.io/C++/doc/geoid.html#geoidinterp), bearing in mind that maplibre-gl-three uses bilinear interpolation when sampling.

Both datasets are included in the npm package and can be found in node_modules and self-hosted. See the [vertical datum documentation](https://github.com/safwat-halaby/maplibre-gl-three/tree/master/www/datasets/vertical-datum) for their provenance and format.

Note that if the original data itself has vertical errors, the automatic datum corrections cannot fix those, and you would need to offset the objects manually.

In terms of aligning 3D Tiles, or other ECEF objects with MapLibre's height, you have two options.

**If you have 3D terrain (Terrain-RGB):**

Load 3D terrain into MapLibre and keep the vertical datum on. This will give you automatic alignment.

If you are using 3D Tiles as a "background" on which you wish to draw MapLibre Style Spec objects, consider making the MapLibre terrain *transparent*, as in, do not load any background tile to MapLibre. MapLibre will still use the height data to draw the vector features at their proper height above sea level, but the terrain itself would not be visible, and instead you would render 3D Tiles, which includes a rendering of a ground. Since the vertical datum is enabled, the 3D Tiles ground will very closely follow the transparent terrain, and the MapLibre objects will appear to be sitting properly on the 3D Tiles.

**If you do not wish to load 3D terrain and have relatively flat-grounded 3D Tiles:**

MapLibre will render all the features at sea level (`0`) since you have no terrain. In this case, you can disable the vertical datum, and manually offset the 3D Tiles model until it sits at sea level (`0`) as well. This only works well with 3D Tiles that have mostly flat ground, because the MapLibre features would all be at the same height of `0`.

**If you do not wish to load 3D terrain and your 3D Tiles are not flat-grounded:**

You're out of luck. Your 3D Tiles have slopes, but MapLibre does not have any ground data to work with since you did not load any terrain, and will render the features flat. This is impossible to align. In theory, it is possible to derive terrain data from the 3D Tiles model, but this is typically done server-side, in advance, to generate terrain.

### Network Dependencies

3d-tiles-renderer has some network dependencies that are lazily fetched from `https://cdn.jsdelivr.net` when needed. You can fetch them from elsewhere by changing `ThreeDManager`'s `tilesRendererConfig` options (see below).

By default a vertical datum is fetched from `https://cdn.jsdelivr.net` when [`ThreeDManager.init()`](api/index.md#init) is called. This can be modified or disabled via [`VerticalDatumOptions`](./api/index.md#verticaldatumoptions). Here are the default options:

```js
const threeDManager = new ThreeDManager({
    tilesRendererConfig: {
        dracoPath: 'https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/draco/',
        ktx2Path: 'https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/basis/',
    },
    verticalDatum: {
        enabled: true,
        path: 'https://cdn.jsdelivr.net/npm/maplibre-gl-three@3.1.0/www/datasets/vertical-datum/egm96-15-uint16.tif'
    }
});
```
