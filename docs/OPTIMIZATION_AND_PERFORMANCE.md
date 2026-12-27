# Optimization, performance and proxies (v1.38.3)

One page for everything in Arraytron that keeps a scene light: hiding and thinning instances by camera, levels of detail and proxy prototypes, proxy displays that show the layout without the models, big surfaces, and the caches. The details of each part are in the pages named under it.

Everything here is **USD native and reversible**: instances are hidden through `invisibleIds`, never deleted; a level of detail is a switch of `protoIndices`; the render uses the PointInstancer's own instancing (Karma XPU and CPU).

## Which tool for which problem

| Problem | Use | Where |
| --- | --- | --- |
| Too many instances in the render | Camera Optimisation: Frustum Culling, Distance Culling, Density By Distance | Optimize tab, CAMERA |
| Far instances cost too much geometry | Level Of Detail with LOD 1 / LOD 2 / Proxy prims, or Generate LODs | Prototype Bank rows, Optimize tab |
| No time to make LOD prims by hand | Generate LODs (reduced copies of the hero prototype) | Optimize tab, LOD GENERATOR |
| The viewport is slow because of the models | Display: Points Only, Boxes or Spheres | Debugging tab, DISPLAY |
| A huge scanned surface makes the node slow | the surface cache (automatic) and Scatter On Reduced Proxy | Surface mode |
| A million instances | Surface mode By Count, Point Limit | Surface mode |
| Heavy physics | Simulate & Cache, Collision Quality | Physics tab |
| Hand-over or a farm | Export USD, the PointInstancer as is | Export tab |
| A mirror that would make too many | Max Instances | Mirror tab |

## 1. Camera Optimisation (Optimize tab)

Wire a Camera LOP into the first input (before Arraytron), pick it in **Camera Prim**, and switch **Camera Optimisation** on (off by default). It runs as the last stage, so it sees the final positions, scales, Physics Settle results, Mirror and Grow.

* **Frustum Culling** (with a **Frustum Margin**): instances whose bounding sphere is completely outside the camera's view are hidden. The aperture and focal length decide the view; the camera's aperture ratio decides the aspect, not the render resolution. The bounding sphere is the prototype's bounding radius times the instance scale, and it includes the transform on the prototype's own root prim (v1.38.1).
* **Behind Camera**: Keep All, Reduce (a stable fraction) or Hide.
* **Distance Culling** (Max Distance): hide instances farther than that.
* **Density By Distance** (Near / Far Distance, Minimum Density, Seed): full density up to Near, falling to the Minimum at Far. Every instance has its own random number from its id, so a nearer camera only ever adds instances back and nothing flickers.
* A read-out gives the visible count and why instances were hidden (frustum, too far, thinned, behind).

Nothing is deleted: the hidden ids are in `invisibleIds`, and they merge with the ids that Grow hides. With the master switch off the node does not depend on time. Details: `CAMERA_LOD_PRIMVARS.md`.

## 2. Level of detail and proxy prototypes

Each Prototype Bank row has three optional prims: **LOD 1 Prim**, **LOD 2 Prim** and **Proxy Prim**. They become extra prototypes after the hero prototypes (the hero indices never change). With **Level Of Detail** on, every instance uses the coarsest level it has passed:

* **By distance:** the LOD 1, LOD 2 and Proxy distances (camera distance).
* **By screen size:** the share of the image height the instance covers.

A level without a prim falls back to the next finer one. The switch is one change of `protoIndices`, so the render keeps native instancing and costs the same as before. The primvar `arraytron_lod` (0 hero, 1, 2, 3 proxy) shows the level of every instance.

### Generate LODs

Tick **Generate LODs** and every enabled row without LOD prims of its own gets reduced copies of its hero, written under `<Output Prim Path>_LOD` and used as the levels. A prim you type in LOD 1, LOD 2 or Proxy Prim always wins.

* **Triangles (%)** per level: 50 (LOD 1), 20 (LOD 2), 5 (Proxy); **Minimum Triangles** 12.
* It reduces by vertex clustering on a uniform grid, the position of each cluster chosen by the quadric error (planes stay flat, spheres stay on the sphere). Plain numpy: the same result in Houdini 22 and 20.5 / 21, deterministic, cached while mesh and settings stay the same (82,000 triangles take well under a second).
* It keeps the look: transforms, face GeomSubsets, material bindings (own, inherited or collection) and primvars carry over, and since v1.38.2 the levels follow the materials of the hero copy (Lookdev colours reach every level). Houdini's own assets (left-handed meshes, instanceable prims) work (v1.21.1).
* **Limits:** static meshes only (the first time sample); skinned or animated meshes need hand made levels; hard edges soften at low percentages, which is what the far levels are for; basic shapes (Cube, Sphere ...) are copied as they are.

## 3. Proxy displays: see the layout without the models

Debugging tab, **Display**:

* **Instances**: the normal result.
* **Points Only**: every instance is hidden and the final points are drawn as guide points. The points follow the Mask, Falloff, Rows, Noise, Mirror and everything else, because they are the final points.
* **Boxes** and **Spheres** (v1.24.0): one box (the bound of the prototype) or one sphere (around that bound) per instance, turned and scaled like the instance and coloured by prototype. Use them to check size, spacing and overlap of the whole scatter without the cost of the models.

These are guides (guide purpose) written next to the instancer in `<output>_View`, never rendered. **The render shows nothing while Points Only, Boxes or Spheres is on**: switch back to Instances before rendering. **Visualize** (same tab) shows the Mask, the Field Stack or the Position Noise as colour on the surface and on the instances; see `NOISE_AND_DISPLAY.md`.

## 4. Big surfaces (Surface mode)

Measured on a set with a scanned mountain of 8,380,418 triangles in Houdini 20.5.445 (`SURFACE_PROXY.md`):

| | before (1.30.1) | now |
| --- | --- | --- |
| Surface text, read when the node is selected | 9 s | 0.2 s |
| First cook | 27 s | 13 s |
| Recook (new Seed, Density, Slope ...) | 17 s | 0.5 s |
| Recook with Reduced Proxy (150,000 triangles) | - | 0.3 s |

* **The surface is read once and kept.** The triangles, areas and normals of the Surface Prim stay in memory (read only) until the incoming stage cooks again or the prim changes; up to about 3 GB, the oldest entry goes first. Everything that reads a surface (Surface, Biome, Cluster, Paint, Fields, Mask Paint) shares the cache. The cache lives in the Houdini process; it is not saved in the hip, so the first cook after loading still reads the surface once.
* **Scatter On Reduced Proxy** (off by default): scatter on a reduced copy of the surface (vertex clustering, 8 million triangles in about 3 s, kept until the surface or the target changes). **Target Triangles** (default 100,000). The amount of points follows the area of the original surface, so By Density does not change with the reduction, and By Count stays exact. The points lie within about one grid cell of the real surface: right for terrain, raise Target Triangles when they must sit exactly on the skin.
* **Ghost Proxy** (Hidden, Viewport Only (default), Viewport And Render): the reduced surface as a translucent mesh in `<output>_View/GhostProxy`.
* **Point Limit** (default 10,000, up to 5,000,000): the most points Surface mode makes. The **Scattered** counter (Scatter tab) says when it limited the scatter and shows how many instances there are, how many were generated and removed, and how many use each prototype.
* **A million instances:** Surface mode By Count cooks 1,000,000 instances in about 3.9 s first and 4.0 s on a recook, against 9.1 s and 4.0 s for the native Instancer LOP on the same set (exact counts, v1.31.1; faster prototype paths and points in the 20.5 / 21 build).

## 5. Caches and hand-over

* **Physics Settle**: **Simulate & Cache** writes the settled positions to the Cache Folder; Grow, camera culling and overrides run on top of the cache and never re-simulate. **Collision Quality** (Draft, Standard, High) sets the proxy hull size, the margin, substeps and solver iterations. The hull vertex cap is the real quality knob for detailed stones (a 90-vertex stone with Draft overlaps its neighbours by about 23 percent of its thickness). Cost is roughly linear in the number of stones. Ship the cache folder with the hip. See `PHYSICS_SETTLE.md`.
* **Export USD** (Export tab) writes the final instances (positions, orientations, scales, ids, prototype indices, hidden ids, primvars and the prototypes) to a self-contained layer for a farm or a downstream stage; the guides are not exported.
* **Determinism**: the same settings, scene and Houdini version give bit-identical instances (tested across two processes), so caching is a choice. See `CACHING_AND_PIPELINE.md`.
* **Mirror** can multiply a scatter quickly (five operations make 32 times as many instances): **Max Instances** (default 20,000,000) stops any operation that would exceed it, and the Mirror line says so.
* **Primvars** (Optimize tab) are written only when ticked, so they cost nothing otherwise.

## Recipes

* **A forest for a render:** Camera Optimisation on (Frustum Culling, a Max Distance, Density By Distance), Generate LODs on, Level Of Detail by screen size. Check the Scattered counter and the camera read-out.
* **Layout work on a heavy scene:** set Display to Boxes while you place things, back to Instances to look and render.
* **Scanned terrain:** Surface mode with Scatter On Reduced Proxy at 100,000 to 150,000 triangles while you tune, switch it off (or raise the target) for the final if the points must sit on the skin.
* **Physics:** Draft while testing, Standard or High for the final, Simulate & Cache before sending to a farm.

## Not verified / limits

* How the Optimize tab, the Display menu and the ghost look and feel in the interface (GUI); the timings above are hython on the sets named.
* One camera at the current frame: no motion-blur shutter range, no multi-camera union, and distance culling and LODs follow the camera prim, not the viewport camera.
* LOD prims are prims of the stream and are chosen per bank row; Generate LODs needs static meshes.
* The frustum uses the camera aperture, not the render resolution, and the sphere test uses the instance origin and the prototype's bounding radius, not the exact shape.

Tests: `tests/validate_camera.py` (camera, LOD, primvars), `tests/validate_lodgen.py`, `tests/validate_surfproxy.py`, `tests/validate_noise.py` (the displays), `tests/validate_physics.py`, `tests/validate_mirror.py`.
