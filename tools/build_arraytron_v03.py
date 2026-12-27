"""Package Arraytron v0.3 (Prototype Bank: four source methods, weighted selection, modular processor-stage network) v0.3.5 (adds Circle / Radial),
v0.3.6 (adds the variation extras), v0.4.0 (adds the optional Physics Settle system), v0.4.5 (adds the Curve distribution)
v0.4.6 (adds Surface Scatter) v0.5.0 (adds the Mask pipeline) v0.5.1 (adds No Overlap) or v0.5.2 (adds the Grow animation and the six-tab interface).
Usage: hython tools/build_arraytron_v03.py [v0.3.0|v0.3.5|v0.3.6|v0.4.0|v0.4.5|v0.4.6|v0.5.0|v0.5.1|v0.5.2]   (old tags v03 / v035 still work)
Network (master plan names): LOP side  merge_inputs > sop_stage_1..4 > SOURCE_RESOLVER > USD_COMPILER > ensure_prototype_visible
> bounds_guide > transform_distribution > OUT_ARRAYTRON.  SOP side inside USD_COMPILER  generate_* > DISTRIBUTION_GENERATOR >
VARIATION_PROCESSOR > PROTOTYPE_ASSIGNMENT > OUT_POINTS.  v0.4.0 inserts PHYSICS_WORLD > PHYSICS_SPAWN > PHYSICS_APPLY behind a PHYSICS_SWITCH, and a
sim branch PHYSICS_PROXIES > PHYSICS_SOLVER (rbdbulletsolver) with PHYSICS_COLLIDERS that only cooks while baking."""
from pathlib import Path
import json, os, re, sys, hou
from pxr import UsdGeom
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_arraytron_v016 as base
import versions
CONFIG={'v0.3.0':dict(vex='vex_v03',guide='guide_bounds_v021.py',circle=False,variation=False),
        'v0.3.5':dict(vex='vex_v035',guide='guide_bounds_v035.py',circle=True,variation=False),
        'v0.3.6':dict(vex='vex_v036',guide='guide_bounds_v035.py',circle=True,variation=True),
        'v0.4.0':dict(vex='vex_v040',guide='guide_bounds_v040.py',circle=True,variation=True,physics=True),
        'v0.4.5':dict(vex='vex_v040',guide='guide_bounds_v045.py',circle=True,variation=True,physics=True,curve=True),
        'v0.4.6':dict(vex='vex_v040',guide='guide_bounds_v045.py',circle=True,variation=True,physics=True,curve=True,surface=True),
        'v0.5.0':dict(vex='vex_v050',guide='guide_bounds_v045.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True),
        'v0.5.1':dict(vex='vex_v050',guide='guide_bounds_v045.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True),
        'v0.5.2':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True),
        'v0.6.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True),
        'v0.7.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True),
        'v0.8.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True),
        'v0.9.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True),
        'v1.0.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True),
        'v1.1.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True),
        'v1.5.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True),
        'v1.6.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True),     # v1.6.0: the same features with the Paint tool shortcuts; v1.1.0: the same features, plus the Houdini 20.5 / 21 build (H205, chosen by the running Houdini: versions.is_h205())
        'v1.6.1':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True),     # v1.6.1: the same features, the Paint tool no longer switches the Distribution Mode on its own; v1.6.0: the same features with the Paint tool shortcuts; v1.1.0: the same features, plus the Houdini 20.5 / 21 build (H205, chosen by the running Houdini: versions.is_h205())
        'v1.6.2':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True),     # v1.6.2: the same features, the Settle tab is called Physics
        'v1.7.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True),     # v1.7.0: the same features, plus Pick Instance (click an instance in the viewport to create its override row)
        'v1.8.0':dict(vex='vex_v050',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True),     # v1.8.0: the same features, plus the built-in LOD generator (Optimize tab)
        'v1.9.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True),     # v1.9.0: the same features, plus the Instance Place distribution mode
        'v1.10.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True),     # v1.10.0: the same features, plus Instance Place arrays (copies with steps)
        'v1.11.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True),     # v1.11.0: the same features, plus the Place tool extras (snap, drag, along curve) and the new node name
        'v1.12.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True),     # v1.12.0: the same features, plus Falloff (scale and density towards the edge of the layout)
        'v1.13.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True),     # v1.13.0: the same features, plus the mode-aware Falloff (paint strokes, clusters, 3D grid) and the renamed tabs with an Export tab
        'v1.14.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True),     # v1.14.0: the same features, plus Rows for the Line, Circle and Curve modes
        'v1.15.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True),     # v1.15.0: the same features, plus the Biome distribution mode
        'v1.16.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True),     # v1.16.0: the same features, plus an Effect per condition in every biome row
        'v1.17.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True),     # v1.17.0: the Mode Palette (big icon cells with the mode titles)
        'v1.18.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True),     # v1.18.0: the Asset Library in the Parameters pane; Stagger Rows is a slider
        'v1.19.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True),     # v1.19.0: Biome layers, exclusion and presets
        'v1.20.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True),     # v1.20.0: the painted biome map
        'v1.21.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True),     # v1.21.0: the LOD generator keeps the materials
        'v1.21.1':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True),     # v1.21.1: the same, and an instanceable prototype (Houdini test geometry) is traversed through its instance proxies
        'v1.22.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True),     # v1.22.0: Stagger Rows cycles and keeps a Circle on its orbit, Display: Points Only, position Noise for every mode
        'v1.23.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True),     # v1.23.0: copy the settings of one Arraytron node onto another (code, and the Import Settings button)
        'v1.24.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True),     # v1.24.0: Display: Boxes / Spheres proxy of the whole scatter
        'v1.25.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True),     # v1.25.0: every noise type also as the Mask noise; the Noise section is called Noise Positional Shift
        'v1.25.1':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True),     # v1.25.1: the test setup of a new node checks only the mode and Prototype 1, and has a button
        'v1.25.2':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True),     # v1.25.2: the built-in test ground is left out when Surface Prim points at an external surface
        'v1.26.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True),     # v1.26.0: Mask Source Painted (a live viewport brush with feather) and full mask remap (Gamma, Remap Curve, Output Range)
        'v1.27.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True),     # v1.27.0: the full mask brush (Foreground / Background, Shift and Ctrl operations, Smooth, Sample, Multiply / Maximum / Minimum, symmetry, Fill, drag-resize)
        'v1.28.0':dict(vex='vex_v190',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True),     # v1.28.0: the mask painted with Houdini's own Attribute Paint brush, baked and scattered by a Finish button
        'v1.29.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True),     # v1.29.0: the Prototype Bank source type Group Children (every child prim of a group becomes a prototype)
        'v1.30.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True),     # v1.30.0: Surface mode, Keep By Direction (the faces within a spread angle of a direction or of the way to a light)
        'v1.30.1':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True),     # v1.30.1: the Bounds Transform gizmo is an option (Show Gizmo, off), owned by the viewer state and hidden in the brush tools
        'v1.31.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True),  # v1.31.0: big surfaces are read once and kept, Surface mode can scatter on a reduced proxy (ghost), Place is retired (see Arraytron Stamp)
        'v1.31.1':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True),  # v1.31.1: faster 20.5 / 21 prototype paths and point creation for big scatters (a million instances), the same features
        'v1.32.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True),
        'v1.33.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True),  # v1.33.0: the Field Stack offers Height, Distance, Exclusion and Mask (the Mask field keeps points off the mask, on it or around it); Mask Effect None (shape only)
        'v1.34.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True),
        'v1.34.1':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True),  # v1.34.1: Check for Updates tries again when GitHub or the network is busy (the node itself is 1.34.0)
        'v1.35.0':dict(vex='vex_v1290',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True),  # v1.35.0: the Edit tab (Stamp-like real-time edits) and the Lookdev tab (materials, per-instance variation) -: Arraytron Stamp's selection and Edit mode for the generated instances
        'v1.36.0':dict(vex='vex_v1360',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True),
        'v1.37.0':dict(vex='vex_v1360',guide='guide_bounds_v052.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True),
        'v1.38.0':dict(vex='vex_v1360',guide='guide_bounds_v1380.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True,maskstage=True),
        'v1.38.1':dict(vex='vex_v1360',guide='guide_bounds_v1380.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True,maskstage=True),
        'v1.38.2':dict(vex='vex_v1360',guide='guide_bounds_v1382.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True,maskstage=True),
        'v1.38.3':dict(vex='vex_v1360',guide='guide_bounds_v1382.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True,maskstage=True),
        'v1.39.0':dict(vex='vex_v1360',guide='guide_bounds_v1382.py',circle=True,variation=True,physics=True,curve=True,surface=True,mask=True,overlap=True,grow=True,ui=True,paint=True,fields=True,cluster=True,camera=True,finish=True,imported=True,pick=True,lodgen=True,place=True,falloff=True,rows=True,biome=True,modepalette=True,library=True,staggerslider=True,biomex=True,biomemap=True,lodmat=True,noise=True,viewmode=True,stagwrap=True,copyset=True,proxyview=True,masknoise=True,testsetup=True,groundauto=True,maskpaint=True,maskfull=True,hpaint=True,groups=True,surfdir=True,gizmo=True,surfproxy=True,noplace=True,counter=True,fallmask=True,maskexport=True,scattertab=True,maskfade=True,fieldmask=True,blast=True,mirror=True,editmode=True,lookdev=True,paintengine=True,protoimport=True,maskstage=True,gallerydeploy=True)}  # v1.39.0: Deploy From Asset Gallery (Prototypes tab); v1.36.0: Paint Engine 2.0 (BrushCore shared with Arraytron Stamp: continuous strokes with density and scale falloff, the sculpt brushes, the HUD, the radial menu)
H205=False
MASKSTAGE=False                                                                                                    # v1.38.0: Save Mask and Upstream Mask (src/arraytron_maskstage.py)
GALLERYDEPLOY=False;PROTOIMPORT=False                                                                                                  # v1.37.0: Import Prototype Inputs (src/proto_import.py)
STAMP_VERSION='0.1.0'
TYPE=HDA=VEX=GUIDE=CIRCLE=VARIATION=PHYSICS=CURVE=SURFACE=MASK=OVERLAP=GROW=UI=PAINT=FIELDS=CLUSTER=CAMERA=FINISH=IMPORTED=PICK=LODGEN=PLACE=FALLOFF=ROWS=BIOME=MODEPAL=LIBRARY=STAGGER=BIOMEX=BIOMEMAP=LODMAT=NOISE=VIEWMODE=STAGWRAP=COPYSET=PROXYVIEW=MASKNOISE=TESTSETUP=GROUNDAUTO=MASKPAINT=MASKFULL=HPAINT=GROUPS=SURFDIR=GIZMO=SURFPROXY=NOPLACE=COUNTER=FALLMASK=MASKEXPORT=SCATTERTAB=MASKFADE=FIELDMASK=BLAST=MIRROR=EDITMODE=LOOKDEV=PAINTENG=STAMP=LABEL=PHYS_TAB=NEWTABS=None
def configure(version):
    """version: a new id (v0.3.5) or an old tag (v035). Type name and file location come from tools/versions.py."""
    global GALLERYDEPLOY,MASKSTAGE,PROTOIMPORT,H205,TYPE,HDA,VEX,GUIDE,CIRCLE,VARIATION,PHYSICS,CURVE,SURFACE,MASK,OVERLAP,GROW,UI,PAINT,FIELDS,CLUSTER,CAMERA,FINISH,IMPORTED,PICK,LODGEN,PLACE,FALLOFF,ROWS,BIOME,MODEPAL,LIBRARY,STAGGER,BIOMEX,BIOMEMAP,LODMAT,NOISE,VIEWMODE,STAGWRAP,COPYSET,PROXYVIEW,MASKNOISE,TESTSETUP,GROUNDAUTO,MASKPAINT,MASKFULL,HPAINT,GROUPS,SURFDIR,GIZMO,SURFPROXY,NOPLACE,COUNTER,FALLMASK,MASKEXPORT,SCATTERTAB,MASKFADE,FIELDMASK,BLAST,MIRROR,EDITMODE,LOOKDEV,PAINTENG,STAMP,LABEL,PHYS_TAB,NEWTABS
    vid=versions.resolve(version);c=CONFIG[vid];H205=versions.is_h205() and bool(versions.VERSIONS[vid].get('h205'))
    GALLERYDEPLOY=c.get('gallerydeploy',False)
    TYPE=versions.type_name(vid);HDA=versions.hda(vid);VEX=ROOT/'src'/c['vex'];GUIDE=c['guide'];CIRCLE=c['circle'];VARIATION=c['variation'];PHYSICS=c.get('physics',False);CURVE=c.get('curve',False);SURFACE=c.get('surface',False);MASK=c.get('mask',False);OVERLAP=c.get('overlap',False);GROW=c.get('grow',False);UI=c.get('ui',False);PAINT=c.get('paint',False);FIELDS=c.get('fields',False);CLUSTER=c.get('cluster',False);CAMERA=c.get('camera',False);FINISH=c.get('finish',False);IMPORTED=c.get('imported',False);PICK=c.get('pick',False);LODGEN=c.get('lodgen',False);PLACE=c.get('place',False);FALLOFF=c.get('falloff',False);ROWS=c.get('rows',False);BIOME=c.get('biome',False);MODEPAL=c.get('modepalette',False);LIBRARY=c.get('library',False);STAGGER=c.get('staggerslider',False);BIOMEX=c.get('biomex',False);BIOMEMAP=c.get('biomemap',False);LODMAT=c.get('lodmat',False);NOISE=c.get('noise',False);VIEWMODE=c.get('viewmode',False);STAGWRAP=c.get('stagwrap',False);COPYSET=c.get('copyset',False);PROXYVIEW=c.get('proxyview',False);MASKNOISE=c.get('masknoise',False);TESTSETUP=c.get('testsetup',False);GROUNDAUTO=c.get('groundauto',False);MASKPAINT=c.get('maskpaint',False);MASKFULL=c.get('maskfull',False);HPAINT=c.get('hpaint',False);GROUPS=c.get('groups',False);SURFDIR=c.get('surfdir',False);GIZMO=c.get('gizmo',False);SURFPROXY=c.get('surfproxy',False);NOPLACE=c.get('noplace',False);COUNTER=c.get('counter',False);FALLMASK=c.get('fallmask',False);MASKEXPORT=c.get('maskexport',False);SCATTERTAB=c.get('scattertab',False);MASKFADE=c.get('maskfade',False);FIELDMASK=c.get('fieldmask',False);BLAST=c.get('blast',False);MIRROR=c.get('mirror',False);EDITMODE=c.get('editmode',False);LOOKDEV=c.get('lookdev',False);PAINTENG=c.get('paintengine',False);PROTOIMPORT=c.get('protoimport',False);MASKSTAGE=c.get('maskstage',False);LABEL=vid
    NEWTABS=tuple(int(x) for x in vid[1:].split('.'))>=(1,13,0)                                                      # v1.13.0: Prototypes, Variation, Debugging and an Export tab
    PHYS_TAB='Physics' if tuple(int(x) for x in vid[1:].split('.'))>=(1,6,2) else 'Settle'                  # v1.6.2: the Settle tab is called Physics
    STAMP=bool(os.environ.get('ARRAYTRON_STAMP'))                                                                       # Arraytron Stamp: the same builder, a node that is only for placing by hand (tools/build_arraytron_stamp.py)
    if STAMP:
        TYPE='arraytron::stamp::%s'%STAMP_VERSION;MODEPAL=False;MIRROR=False;GALLERYDEPLOY=False;EDITMODE=False;LOOKDEV=False;PAINTENG=False;HDA=ROOT/('otls_h205' if H205 else 'dist')/('Arraytron_Stamp_v%s%s.hda'%(STAMP_VERSION,'_H205' if H205 else ''))
    HDA.parent.mkdir(parents=True,exist_ok=True)
configure(versions.CURRENT)
FIELD_TYPE_LABELS=('Height','Slope','Noise','Image','Distance','Exclusion')
BLAST_SELECT_LABELS=('Id Pattern','Random','Region','Prototype','Custom (Houdini selection)');BLAST_REGION_LABELS=('Sphere','Box','Triangle','Hexagon','Polygon','Star','Metaballs');BLAST_ACTION_LABELS=('Delete','Transform');BLAST_PIVOT_LABELS=('Selection Center','Each Instance','World Origin','Custom');BLAST_TOOL_LABELS=('Box','Lasso','Brush','Laser');BLAST_OP_LABELS=('Replace','Add','Remove','Toggle')
INPUT_LABELS=('Scene Stream: terrain, curve, models','Input 2: Prototype Socket (models, merges, node trees)','Input 3: Prototype Socket (more models)','Input 4: Prototype Socket (more models)')
SOP_SLOTS=4

def source_folder():
    tags=base.picker_tags()
    output=hou.StringParmTemplate('outputpath','Output Prim Path',1,default_value=('/World/Arraytron',),tags=tags,help='Absolute USD prim path outside every prototype hierarchy.')
    def t(template,**kw):
        if 'hide' in kw:template.setConditional(hou.parmCondType.HideWhen,kw['hide'])
        if 'disable' in kw:template.setConditional(hou.parmCondType.DisableWhen,kw['disable'])    # greyed out in Random and Cycle: they ignore weights
        return template
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    entry=(
        hou.ToggleParmTemplate('proto_on#','Enable',default_value=True,help='Disabled entries are ignored: they are not instanced and not counted in the selection.'),
        menu('proto_type#','Source Type',('Prim Path','Input Connection','USD File','SOP Geometry')+(('Group Children',) if GROUPS else ()),help='Where this prototype comes from. Prim Path: a prim path in the incoming stream, which also contains everything wired into Prototype Inputs 2-4 (they are merged in). Input Connection: wire any LOP (a Reference, a SOP Create, ...) into Prototype Input 2/3/4. USD File: a USD file on disk. SOP Geometry: a SOP network anywhere in the scene.'+(' Group Children: every child prim of a group in the incoming stream becomes its own prototype (Prim Path /Group/* or /Group; a name pattern such as /Group/rock* picks some of them); the Weight, Scale and Rotation of the row apply to each child.' if GROUPS else '')),
        t(hou.StringParmTemplate('proto_prim#','Prim Path',1,default_value=('/World/Props/Crate',),tags=tags,help='One exact prim in the incoming stream (the main input, or anything merged in from Prototype Inputs). Its own transform is kept; the transform of its parents is not.'+(' For Group Children: the group (/Group, or /Group/*), or a name pattern inside it (/Group/rock*): every active, drawable child prim becomes one prototype.' if GROUPS else '')),hide='{ proto_type# != 0 proto_type# != 4 }' if GROUPS else '{ proto_type# != 0 }'),
        t(menu('proto_input#','Input',('Input 2','Input 3','Input 4'),help='Which Prototype Input to take the prototype from.'),hide='{ proto_type# != 1 }'),
        t(hou.StringParmTemplate('proto_inprim#','Prim Path (optional)',1,default_value=('',),tags=tags,help='Leave empty to pick the prim automatically: the only top-level prim, followed down single-child chains to the first component or geometry. Type a path when the input holds several things.'),hide='{ proto_type# != 1 }'),
        t(hou.StringParmTemplate('proto_file#','USD File',1,default_value=('',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.usd,*.usda,*.usdc,*.usdz','filechooser_mode':'read'},help='USD file to reference as the prototype. It is staged as a hidden reference next to the output prim.'),hide='{ proto_type# != 2 }'),
        t(hou.StringParmTemplate('proto_fileprim#','Prim Path (optional)',1,default_value=('',),help='Prim inside the file. Empty uses the file default prim.'),hide='{ proto_type# != 2 }'),
        t(hou.StringParmTemplate('proto_sop#','SOP Path',1,default_value=('',),string_type=hou.stringParmType.NodeReference,tags={'opfilter':'!!SOP!!','oprelative':'/'},help='A SOP node whose geometry becomes the prototype (for example /obj/geo1/OUT). Up to 4 SOP Geometry entries per Arraytron.'),hide='{ proto_type# != 3 }'),
        t(hou.FloatParmTemplate('proto_weight#','Weight',1,default_value=(1,),min=0,max=10,min_is_strict=True,help='Relative weight; any positive numbers work (1 and 2 mean the same as 10 and 20). Weighted Random: the chance of being picked. Sequential: the size of this prototype block in id order. 0 never selects it. Random and Cycle ignore weights. If every weight is 0 the choice is uniform.'),disable='{ proto_mode == 0 } { proto_mode == 3 }'),
        hou.FloatParmTemplate('proto_scale#','Scale',1,default_value=(1,),min=0.0001,max=10,min_is_strict=True,help='Size multiplier for this prototype only, on top of Instance Transform > Scale.'),
        hou.FloatParmTemplate('proto_scalevar#','Scale Random',1,default_value=(0,),min=0,max=0.99,min_is_strict=True,max_is_strict=True,help='Extra random size variation for this prototype only, as a fraction: scale x (1 +/- amount).'),
        hou.FloatParmTemplate('proto_rot#','Rotation Offset (deg)',3,default_value=(0,0,0),min=-180,max=180,help='Turns this prototype itself (XYZ Euler degrees) FIRST, before Instance Transform > Rotation, Randomize and any Facing (Circle). Use it to correct a model authored facing the wrong way: a +X-authored model on the ground plane needs (0, -90, 0) to face along +Z.'))
    if CAMERA:
        entry=tuple(entry)+(
            hou.StringParmTemplate('proto_lod1#','LOD 1 Prim',1,default_value=('',),tags=tags,help='Optional lighter version of this prototype (a prim in the stream, like Prim Path). Used by the Camera section\'s LOD when an instance is farther than the LOD 1 distance (or smaller than the LOD 1 screen size).'),
            hou.StringParmTemplate('proto_lod2#','LOD 2 Prim',1,default_value=('',),tags=tags,help='Optional lighter version still, used beyond the LOD 2 distance.'),
            hou.StringParmTemplate('proto_proxy#','Proxy Prim',1,default_value=('',),tags=tags,help='Optional proxy (a box, a card ...), used beyond the Proxy distance. A missing level falls back to the next finer one that is defined.'))
    bank=hou.FolderParmTemplate('protos','Prototype Bank',folder_type=hou.folderType.MultiparmBlock,default_value=1,parm_templates=entry)
    mode=menu('proto_mode','Selection Mode',('Random','Weighted Random','Sequential','Cycle')+(('Even Percent',) if IMPORTED else ()),default_value=1,help='How each point picks a prototype. Random: uniform. Weighted Random: by Weight. Sequential: the points in id order, in blocks sized by Weight. Cycle: round robin in id order. Random draws are keyed on the stable point id, so changing a weight only moves the points that cross a boundary.')
    seed=hou.IntParmTemplate('proto_seed','Selection Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the prototype selection (and of the per-prototype scale random).')
    summary=hou.StringParmTemplate('proto_summary','Resolved Prototypes',1,default_value=('',),tags={'editor':'1','editorlines':'3-8'},help='Read only. The prim each enabled row resolved to, in selection order, with the Prototype Input it came from. An enabled row that cannot be resolved stops the cook with a row-numbered error, here and on the node; disable the row to skip it. Two prototypes with the same prim name are renamed by Houdini (Rock, Rock2) in bank order.')
    summary.setDefaultExpression(('hou.pwd().hdaModule().summary(hou.pwd())',))
    summary.setDefaultExpressionLanguage((hou.scriptLanguage.Python,))
    summary.setConditional(hou.parmCondType.DisableWhen,'{ protos >= 0 }')
    templates=[output,bank,mode,seed,summary]
    if PROTOIMPORT:
        templates[1:1]=[hou.ButtonParmTemplate('proto_import','Import Prototype Inputs',help='Read every prototype wired into the Prototype Inputs 2 - 4 (a merge, a node tree, a Reference, an Asset Reference ...): each one becomes a row of the Prototype Bank (an Input Connection row with its Prim Path set, so it stays live; Weight, Scale, Scale Random and Rotation Offset are on the row) and an asset of the Asset Library. Click again after wiring more: what is already a row is kept as it is. Undoable.',script_callback="kwargs['node'].hdaModule().proto_import_button(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python),
            hou.ToggleParmTemplate('proto_import_library','Also Add To The Asset Library',default_value=True,help='Import Prototype Inputs also adds every prototype to the Asset Library (category Imported): the original USD file when the prototype is a plain reference to one, else a standalone file written next to the library.'),
            hou.ToggleParmTemplate('proto_import_replace','Replace The Bank',default_value=False,help='Import Prototype Inputs rebuilds the Prototype Bank from the inputs only: the rows that were there are removed. Off: the rows stay, blank rows are reused and the new prototypes follow.')]
    if GALLERYDEPLOY:
        templates[1:1]=[hou.ButtonParmTemplate('proto_gallery','Deploy From Asset Gallery',help='Choose one or more assets of the Solaris Asset Gallery (Asset Catalog) and put them straight into the Prototype Bank as USD File rows, without the Asset Library. With Replace The Bank on, the old rows are removed first. Undoable.',script_callback="kwargs['node'].hdaModule().deploy_gallery(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python)]
    if IMPORTED:
        percent=hou.StringParmTemplate('proto_percent','Share Of The Points',1,default_value=('',),help='Read only. The share of the points each enabled prototype gets: its weight divided by the sum of the weights for Weighted Random and Even Percent, equal shares for Random and Cycle. Even Percent keeps the counts almost exactly on these percentages for any set of ids.')
        percent.setDefaultExpression(('hou.pwd().hdaModule().percent_text(hou.pwd())',));percent.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));percent.setConditional(hou.parmCondType.DisableWhen,'{ protos >= 0 }');templates.insert(3,percent)
    return hou.FolderParmTemplate('source','Source',folder_type=hou.folderType.Simple,parm_templates=tuple(templates))

def circle_folder():
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def readonly(template,expression):
        template.setDefaultExpression((expression,));template.setDefaultExpressionLanguage((hou.scriptLanguage.Hscript,))
        template.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }');return template
    step=readonly(hou.FloatParmTemplate('circle_step_out','Angle Step (deg)',1,default_value=(30,),help='Read only. Angle between neighbouring points: 360 / Count on a full circle (Count intervals), Arc / (Count - 1) on a partial arc (Count - 1 intervals). 0 for a single point.'),
        'if(ch("circle_count") < 2, 0, if(ch("circle_arc") >= 359.9999, 360 / ch("circle_count"), ch("circle_arc") / (ch("circle_count") - 1)))')
    spacing=readonly(hou.FloatParmTemplate('circle_spacing_out','Spacing (local)',1,default_value=(2.618,),help='Read only. Arc distance between neighbouring point centres before Bounds Scale: Radius x Angle Step in radians. It is not the gap between instances: that also depends on the prototype size.'),
        'ch("circle_radius") * rad(ch("circle_step_out"))')
    return hou.FolderParmTemplate('circle','Circle',folder_type=hou.folderType.Simple,parm_templates=(
        menu('circle_plane','Plane',('XZ (ground)','XY','YZ'),help='The plane the circle lies in: XZ is the ground (normal +Y), XY a wall facing +Z, YZ a wall facing +X. Angles run counter-clockwise looking down the normal and start at +X on XZ and XY (3 o\'clock on a wall: use Start Angle 90 for the top) and at +Y on YZ.'),
        hou.FloatParmTemplate('circle_radius','Radius',1,default_value=(5,),min=0,max=50,min_is_strict=True,help='Circle radius in the local space; 0 stacks every point at the centre.'),
        hou.IntParmTemplate('circle_count','Count',1,default_value=(12,),min=1,max=10000,min_is_strict=True,help='Number of points. A full circle (Arc 360) spaces them evenly with Count intervals and does not repeat the first point; a partial arc puts the first point at Start and the last at Start + Arc, with Count - 1 intervals, so spacing jumps when Arc drops just below 360. Count 1 sits at the Start angle.'),
        hou.FloatParmTemplate('circle_arc','Arc (deg)',1,default_value=(360,),min=0,max=360,min_is_strict=True,max_is_strict=True,help='Angular extent: 360 is the full circle, less is an arc. 0 stacks the points at the Start angle.'),
        hou.FloatParmTemplate('circle_start','Start Angle (deg)',1,default_value=(0,),min=-360,max=360,help='Angle of the first point.'),
        menu('circle_facing','Facing',('None','Outward','Center','Tangent'),help='Turns each instance about the plane normal so its forward axis points Outward from the centre, towards the Center, or along the Tangent (counter-clockwise). Forward is +Z on the ground (XZ) plane, +X on XY, +Y on YZ. None keeps the prototype orientation. Order of rotations on each instance: the prototype Rotation Offset first, then Instance Transform > Rotation and Randomize, then Facing last. A prototype authored facing +X on the ground plane needs a Prototype Bank Rotation Offset of (0, -90, 0). With Radius 0 the facing still follows each point angle.'),
        step,spacing))

def curve_folder():
    """Curve distribution (v0.4.5): points along BasisCurves read from the incoming stage."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('curve_info','Curve',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many curves were found, their total length and the number of points each gets.')
    info.setDefaultExpression(('hou.pwd().hdaModule().curve_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('curve','Curve',folder_type=hou.folderType.Simple,parm_templates=(
        hou.StringParmTemplate('curve_prim','Curve Prim',1,default_value=('/World/Curve',),tags=tags,help='A prim in the incoming stream: a BasisCurves prim, or any prim whose subtree holds BasisCurves (linear, or cubic bezier / bspline / catmullRom; nonperiodic, periodic or pinned). The curves are used at their world transform, so the points land where the curve is drawn; leave the Bounds Transform at its defaults to keep them there. NurbsCurves are not supported.'),
        hou.IntParmTemplate('curve_index','Curve Index',1,default_value=(-1,),min=-1,max=10000,min_is_strict=False,help='-1 uses every curve found under the prim; 0, 1, ... picks one curve (in stage traversal order, then in the order they are stored inside a BasisCurves prim).'),
        menu('curve_spacemode','Placement',('By Count','By Spacing','Random'),help='By Count: Count points per curve, evenly by arc length, the end points included (a closed curve does not repeat its start). By Spacing: a point every Spacing units from the start of each curve. Random: Count points per curve at random positions keyed on the stable point id and Seed.'),
        hide(hou.IntParmTemplate('curve_count','Count (per curve)',1,default_value=(10,),min=1,max=10000,min_is_strict=True,help='Number of points on each curve. The total is capped at 10000.'),'{ curve_spacemode == 1 }'),
        hide(hou.FloatParmTemplate('curve_spacing','Spacing',1,default_value=(1.0,),min=0.001,max=100,min_is_strict=True,help='Distance between neighbouring points along each curve (floor(Length / Spacing) + 1 points on an open curve).'),'{ curve_spacemode != 1 }'),
        hide(hou.IntParmTemplate('curve_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the random positions.'),'{ curve_spacemode != 2 }'),
        hou.ToggleParmTemplate('curve_reverse','Reverse',default_value=False,help='Walk each curve from its end to its start: the point order, the ids and the tangent direction flip.'),
        menu('curve_align','Alignment',('None','Tangent'),default_value=1,help='Tangent turns each instance so its forward axis (+Z, as in Circle Facing) follows the curve and its up axis (+Y) stays as close to the Up Vector as possible. None keeps the prototype orientation. Instance Transform, Randomize and the Prototype Bank rotation offset apply BEFORE the alignment, as with Circle Facing.'),
        hide(menu('curve_upmode','Up',('World Y','Custom'),help='The direction the instances keep as their up.'),'{ curve_align == 0 }'),
        hide(hou.FloatParmTemplate('curve_up','Up Vector',3,default_value=(0,1,0),min=-1,max=1,help='Custom up direction in world space. Only its direction matters; a zero vector falls back to +Y, and a curve running along it picks a stable side axis instead.'),'{ curve_align == 0 } { curve_upmode != 1 }'),
        hide(hou.FloatParmTemplate('curve_roll','Roll (deg)',1,default_value=(0,),min=-180,max=180,help='Extra turn of every instance about the curve tangent.'),'{ curve_align == 0 }'),
        info))

def surface_folder():
    """Surface Scatter (v0.4.6): stable random points on triangles read from the incoming stage."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('surface_info','Surface',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. Triangle count, total area, the area inside the slope limits and the number of points.')
    info.setDefaultExpression(('hou.pwd().hdaModule().surface_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('surface','Surface',folder_type=hou.folderType.Simple,parm_templates=(
        hou.StringParmTemplate('surface_prim','Surface Prim',1,default_value=('/World/Terrain',),tags=tags,help='A prim in the incoming stream: a Mesh, a Cube / Sphere / Cylinder / Cone / Capsule prim, or any prim whose subtree holds some. Every mesh under it is used at its world transform, so the points land on the surface as drawn; leave the Bounds Transform at its defaults to keep them there. The output prim itself is skipped.'),
        *((hou.ToggleParmTemplate('surface_proxy','Scatter On Reduced Proxy',default_value=False,help='For a very dense surface (millions of triangles, a scan or a sculpt): scatter on a poly reduced copy of it instead. The copy is made once (vertex clustering, about 3 seconds for 8 million triangles) and kept, so the node cooks fast and selecting it no longer waits. The amount of points follows the area of the ORIGINAL surface; the points lie within one cell of the real surface, which is fine for terrain and not for surfaces where a prop must sit exactly on the skin (raise Target Triangles then). The slope limits and Keep By Direction see the smoothed normals of the proxy.'),
           hide(hou.IntParmTemplate('surface_proxy_tris','Target Triangles',1,default_value=(100000,),min=1000,max=5000000,min_is_strict=True,help='About this many triangles for the proxy. More follows the surface more closely and costs a little more per cook; a flat plain needs far fewer than a mountain.'),'{ surface_proxy == 0 }'),
           hide(menu('surface_ghost','Ghost Proxy',('Hidden','Viewport Only','Viewport And Render'),default_value=1,help='How the reduced surface is shown. Hidden: nothing is drawn, in the viewport or in a render. Viewport Only: a translucent guide mesh next to the instancer (<output>_View/GhostProxy); a guide is never rendered. Viewport And Render: the same mesh with the default purpose, so Karma renders it too (translucent grey, for a check render).'),'{ surface_proxy == 0 }')) if SURFPROXY else ()),
        menu('surface_countmode','Amount',('By Count','By Density'),help='By Count: exactly Count points. By Density: Density points per unit of area (the world-space area of the allowed triangles, at most 10000 points).'),
        hide(hou.IntParmTemplate('surface_count','Count',1,default_value=(100,),min=1,max=5000000 if SURFPROXY else 10000,min_is_strict=True,help='Number of points, at most the Point Limit (10000 until you raise it).'),'{ surface_countmode != 0 }'),
        hide(hou.FloatParmTemplate('surface_density','Density (per area)',1,default_value=(100.0,),min=0,max=100000,help='Points per square unit of surface.'),'{ surface_countmode != 1 }'),
        *((hou.IntParmTemplate('surface_limit','Point Limit',1,default_value=(10000,),min=1,max=5000000,min_is_strict=True,help='The most points Surface mode makes, whatever Count or Density ask for (a safety limit: a Density of 1000 on a big surface asks for billions). The Scattered counter says when it cut the number. Raise it for a dense scatter; a million instances cook in about a second, the viewport is the limit.'),) if SURFPROXY else ()),
        hou.IntParmTemplate('surface_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the scatter. Point i depends only on its own id and the seed, so raising the Count adds points and never moves the earlier ones (while the surface and the slope limits stay the same).'),
        menu('surface_normal','Normal',('Face','Smooth'),help='Face: the flat normal of the triangle the point lies on. Smooth: the area-weighted vertex normals blended across the triangle (soft terrain). Used for Align to Normal and for the Offset.'),
        hou.FloatParmTemplate('surface_align','Align to Normal',1,default_value=(1.0,),min=0,max=1,help='0 keeps every instance upright, 1 tilts its up axis (+Y) fully onto the surface normal, in between blends. The tilt is applied AFTER Instance Transform and Randomize, so a Yaw Only variation turns the instances about the surface normal.'),
        hou.FloatParmTemplate('surface_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves every point along its normal, in scene units (a negative value sinks the instances into the surface).'),
        hou.FloatParmTemplate('surface_slope_min','Slope Min (deg)',1,default_value=(0.0,),min=0,max=90,help='Smallest slope, in degrees from horizontal (0 flat, 90 a wall), a triangle may have to receive points. Downward-facing triangles count as 90 to 180.'),
        hou.FloatParmTemplate('surface_slope_max','Slope Max (deg)',1,default_value=(90.0,),min=0,max=180,help='Largest slope a triangle may have to receive points. Triangles outside the range are excluded and the points go on the others, so the count stays exact.'),
        *((hou.ToggleParmTemplate('surface_dirsel','Keep By Direction',default_value=False,help='Scatter only on the triangles that face a direction, like Group Create > Keep By Normals: the triangles whose normal lies within Spread Angle of the Direction (a vector, or the way towards a light) receive the points, the others none. The Count stays exact (the points go on the kept triangles); By Density counts the kept area. Works together with the slope limits.'),
           hide(menu('surface_dirsrc','Direction From',('Vector','Light Prim'),help='Vector: a fixed direction you type. Light Prim: the way towards a light in the stream, so the points land on the faces the light shines on: a distant light gives one direction (it shines along its -Z axis, so the way towards it is its +Z axis), any other light (sphere, disk, rect ...) gives the direction from every triangle to the light\'s position. A dome light has no direction.'),'{ surface_dirsel == 0 }'),
           hide(hou.FloatParmTemplate('surface_dir','Direction',3,default_value=(0.0,1.0,0.0),min=-1,max=1,help='The direction the normals should point to, in world space (it need not be a unit vector). The default 0 1 0 is straight up: the tops of the surface.'),'{ surface_dirsel == 0 } { surface_dirsrc != 0 }'),
           hide(hou.StringParmTemplate('surface_light','Light Prim',1,default_value=('',),tags=tags,help='A light prim in the incoming stream (a Distant Light, or a Sphere / Disk / Rect / Cylinder Light). Its world transform at the default time is used.'),'{ surface_dirsel == 0 } { surface_dirsrc != 1 }'),
           hide(hou.FloatParmTemplate('surface_spread','Spread Angle',1,default_value=(45.0,),min=0,max=180,help='How far, in degrees, a triangle normal may turn away from the Direction and still be kept (the half angle of the cone). 90 keeps everything on the lit half; 180 keeps everything.'),'{ surface_dirsel == 0 }'),
           hide(hou.FloatParmTemplate('surface_soft','Soft Edge',1,default_value=(0.0,),min=0,max=1,help='0 is a hard cut at the Spread Angle. Above 0 the density is full up to Spread Angle x (1 - Soft Edge) and fades smoothly to nothing at the Spread Angle, so the scatter thins out towards the border of the selection instead of stopping.'),'{ surface_dirsel == 0 }'),
           hide(hou.ToggleParmTemplate('surface_opp','Include Opposite Direction',default_value=False,help='Also keep the triangles whose normal points the opposite way (the undersides, with an upward Direction).'),'{ surface_dirsel == 0 }')) if SURFDIR else ()),
        info))

def paint_folder():
    """Paint (v0.6.0): points painted with a viewport brush on the Paint Target. The strokes are stored as points in the hidden parm paint_data."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def callback(template,code):
        template.setScriptCallback(code);template.setScriptCallbackLanguage(hou.scriptLanguage.Python);return template
    info=hou.StringParmTemplate('paint_info','Paint',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many points are painted.')
    info.setDefaultExpression(('hou.pwd().hdaModule().paint_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    data=hou.StringParmTemplate('paint_data','Paint Data',1,default_value=('',),help='The painted points (compressed text). Written by the brush; Clear Paint empties it.')
    data.hide(True)
    if PAINTENG:return paint_folder_2(tags,menu,callback,info,data)
    return hou.FolderParmTemplate('paint','Paint',folder_type=hou.folderType.Simple,parm_templates=(
        callback(hou.ButtonParmTemplate('paint_start','Start Painting',help='Select this node and enter the Arraytron Paint viewport tool (you can also select the node and press Enter in the viewport). Drag over the Paint Target to add points, Ctrl-drag to erase, [ and ] change the radius, Esc or Enter to finish.'),"kwargs['node'].hdaModule().paint_start(kwargs['node'])"),
        hou.StringParmTemplate('paint_prim','Paint Target',1,default_value=('/World/Terrain',),tags=tags,help='The surface to paint on: a prim in the Scene Stream (first input), a Mesh or a basic shape, or any prim whose subtree holds some. Leave it EMPTY to paint on an invisible ground plane at Y = 0.'),
        menu('paint_op','Operation',('Add','Remove','Replace','Relax'),help='What a plain drag does. Add: paint new points. Remove: erase points. Replace: clear the points under the brush and paint new ones there. Relax: spread the points under the brush towards an even spacing (Min Spacing, or their own average spacing). Ctrl-drag erases (or paints when the Operation is Remove).'),
        hou.FloatParmTemplate('paint_radius','Brush Radius',1,default_value=(1.0,),min=0.01,max=100,help='Radius of the brush, in scene units. [ and ] change it while painting.'),
        hou.FloatParmTemplate('paint_strength','Brush Strength',1,default_value=(1.0,),min=0,max=1,help='Add: the chance that a candidate point inside the brush is kept. Remove: the chance that a point inside the brush is removed. Multiplied by the falloff.'),
        hou.FloatParmTemplate('paint_density','Density (per area)',1,default_value=(20.0,),min=0,max=1000,help='Candidate points per square unit under the brush for every dab (at most 2000 per dab).'),
        hou.FloatParmTemplate('paint_spacing','Min Spacing',1,default_value=(0.1,),min=0,max=10,help='No new point is placed closer than this to another painted point, so dragging back and forth does not pile points up. 0 allows overlapping points.'),
        menu('paint_falloff','Falloff',('Linear','Smooth','Gaussian','Hard'),help='How the brush weakens from the centre to the rim: Linear, Smooth (smoothstep), Gaussian, Hard (full strength to the rim).'),
        hou.IntParmTemplate('paint_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the random choices of the brush. The same strokes with the same seed always give the same points.'),
        hou.FloatParmTemplate('paint_align','Align to Normal',1,default_value=(1.0,),min=0,max=1,help='0 keeps every instance upright, 1 tilts its up axis (+Y) fully onto the surface normal. Applied after Instance Transform and Randomize.'),
        hou.FloatParmTemplate('paint_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves every painted point along its normal, in scene units (negative sinks the instances into the surface).'),
        info,
        callback(hou.ButtonParmTemplate('paint_clear','Clear Paint',help='Remove every painted point (undoable).'),"kwargs['node'].hdaModule().paint_clear(kwargs['node'])"),
        data))

BC_LABELS_OPS=('Add','Remove','Replace','Relax','Grow / Shrink','Push / Attract','Swap Prototype','Orient / Comb','Clone')            # the first four as in v0.6.0 (saved scenes and the menu tokens stay); Add is Paint, Remove is Erase, Replace is Repaint

def paint_folder_2(tags,menu,callback,info,data):
    """Paint (v1.36.0, Paint Engine 2.0): the parameters of Arraytron Stamp's Paint and Sculpt tabs (the same names, BrushCore's menus), the basic ones first, Advanced below."""
    sys.path.insert(0,str(ROOT/'src'));import brushcore as BC
    F=hou.FloatParmTemplate;T=hou.ToggleParmTemplate
    def m2(name,label,items,labels,default,help):return hou.MenuParmTemplate(name,label,menu_items=items,menu_labels=labels,default_value=default,help=help)
    def box(name,label,templates):return hou.FolderParmTemplate(name,label,folder_type=hou.folderType.Simple,parm_templates=tuple(templates))
    def dis(t,cond):t.setConditional(hou.parmCondType.DisableWhen,cond);return t
    def hid(t,cond):t.setConditional(hou.parmCondType.HideWhen,cond);return t
    def profile(p,label):
        on='{ paint_%s_on == 0 }'%p
        items=[dis(F('paint_%s_min'%p,'Edge Minimum (%)',1,default_value=(0.0 if p=='dens' else 25.0,),min=0,max=100,help="The density (a share of Density) or the scale (a share of the instance's scale) at the rim of the brush."),on)]
        if p=='scale':items.append(dis(F('paint_scale_max','Interior Scale (%)',1,default_value=(100.0,),min=0,max=300,help="The scale on the plateau of the brush (100 keeps the instance's own size)."),on))
        items+=[dis(F('paint_%s_width'%p,'Falloff Width (%)',1,default_value=(80.0 if p=='dens' else 55.0,),min=0,max=100,help='The share of the radius the fall takes, from the rim inwards: 100 starts at the centre, 0 is a hard edge.'),on),
                dis(F('paint_%s_strength'%p,'Falloff Strength (%)',1,default_value=(100.0,),min=0,max=100,help='How much of the fall is used: 0 none, 100 all of it.'),on),
                dis(m2('paint_%s_curve'%p,'Curve',BC.BC_CURVES,BC.BC_CURVE_LABELS,1 if p=='dens' else 2,'The shape of the fall (Smoothstep / Smootherstep look natural; Gaussian is a soft bell; Constant is a hard edge; Custom Ramp is yours).'),on),
                dis(hid(hou.RampParmTemplate('paint_%s_ramp'%p,'Custom Ramp',hou.rampParmType.Float,default_value=2,help='The fall by hand: left is the rim, right the inner edge of the fall.'),'{ paint_%s_curve != 5 }'%p),on)]
        return box('paint_f_%s'%p,label,items)
    classic='{ paint_engine == 0 }'
    basic=[callback(hou.ButtonParmTemplate('paint_start','Start Painting',help='Select this node and enter the Arraytron Paint viewport tool (also: select the node and press Enter in the viewport). C opens the brush menu, H cycles the hints, Esc during a stroke cancels it.'),"kwargs['node'].hdaModule().paint_start(kwargs['node'])"),
        hou.StringParmTemplate('paint_prim','Paint Target',1,default_value=('/World/Terrain',),tags=tags,help='The surface to paint on: a prim in the Scene Stream (first input), a Mesh or a basic shape, or any prim whose subtree holds some. Leave it EMPTY to paint on an invisible ground plane at Y = 0.'),
        menu('paint_op','Brush',BC_LABELS_OPS,help='What a plain drag does (1 - 9 in the viewport, C the radial menu). Paint adds points (Ctrl erases), Erase removes them (Shift: soft thinning), Repaint clears and paints again, Relax evens out the spacing, Grow / Shrink scales them (Ctrl shrinks, Shift smooths), Push / Attract moves them (Ctrl attracts, Shift drags along the stroke), Swap Prototype gives them another Prototype Bank row, Orient / Comb turns them along the stroke (Ctrl random, Shift back to the random rotation), Clone copies a group of painted points (Ctrl + click picks it).'),
        F('paint_radius','Brush Radius',1,default_value=(1.0,),min=0.01,max=100,help='Radius of every brush, in scene units ([ ] or Shift + wheel in the viewport).'),
        F('paint_strength','Brush Strength',1,default_value=(1.0,),min=0,max=1,help='Paint: the share of the Density that is painted. The other brushes: how strongly they act (- = or Ctrl + wheel).'),
        F('paint_density','Density (per unit area)',1,default_value=(20.0,),min=0,max=1000,help='Points per square scene unit in the middle of a Paint stroke (Ctrl + Shift + wheel). Not the spacing: Min Spacing only keeps two points apart.'),
        F('paint_spacing','Min Spacing',1,default_value=(0.1,),min=0,max=10,help='No new point closer than this to another painted point (also what Relax evens out to), so painting over the same place fills it up and stops. 0 allows overlaps.'),
        hou.IntParmTemplate('paint_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the random choices of the brush. The same strokes with the same seed always give the same points.'),
        F('paint_align','Align to Normal',1,default_value=(1.0,),min=0,max=1,help='0 keeps every instance upright, 1 tilts its up axis (+Y) fully onto the surface normal. Applied after Instance Transform and Randomize.'),
        F('paint_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves every painted point along its normal, in scene units (negative sinks the instances into the surface).'),
        dis(menu('paint_falloff','Classic Falloff',('Linear','Smooth','Gaussian','Hard'),help='Classic Dabs only: how a dab weakens from the centre to the rim.'),classic),
        box('paint_f_falloff','Falloff',[callback(m2('paint_preset','Preset',BC.BC_PRESETS,BC.BC_PRESET_LABELS,BC.BC_PRESETS.index('organic'),'Sets the falloff parameters below (F in the viewport cycles them): Uniform Scatter, Soft Natural, Sparse Edges, Growth, Dense Center, Hard Stamp, Edge Taper, Sparse Organic (the default). Edit any parameter to make your own.'),"kwargs['node'].hdaModule().paint_preset(kwargs['node'])"),
            T('paint_dens_on','Density Falloff',default_value=True,help='The number of painted points falls towards the edge of the stroke (measured from the whole stroke, not from dabs: no circles, the same at any mouse speed).'),
            T('paint_scale_on','Scale Falloff',default_value=True,help="The instances get smaller towards the edge of the stroke: their scale is multiplied (the Variation tab's scale and the bank's scale stay; nothing compounds).")]),
        profile('dens','Density Profile'),profile('scale','Scale Profile')]
    advanced=[m2('paint_engine','Brush Engine',('swept','classic'),('Continuous Stroke (Paint Engine 2.0)','Classic Dabs (v0.6.0)'),0,'Continuous Stroke: a stroke is one painted ribbon (density and scale falloff from the whole stroke, speed independent, the sculpt brushes). Classic Dabs: the brush of v0.6.0 to v1.35.0, exactly (Add, Remove, Replace, Relax, the Classic Falloff below).'),
        F('paint_noise','Density Randomness (Spatter)',1,default_value=(0.0,),min=0,max=1,help='0 paints an even spray; more makes the density patchy in clumps of about the brush size (the same Seed gives the same clumps).'),
        box('paint_f_sculpt','Sculpt Brushes',[F('brush_amount','Amount',1,default_value=(0.3,),min=0,max=2,help='How much a sculpt brush does per dab: Grow / Shrink scale change, Push distance (in radii), Orient turn, soft Erase thinning (Ctrl + Shift + wheel).'),
            m2('brush_curve','Brush Falloff',BC.BC_CURVES,BC.BC_CURVE_LABELS,1,'How the effect of the sculpt brushes falls from the Hardness ring to the rim.'),F('brush_hardness','Hardness',1,default_value=(0.2,),min=0,max=0.99,help='The share of the radius at full effect.'),
            T('erase_soft','Soft Erase',default_value=False,help='Erase thins the points (less at the rim, more with every pass) instead of removing all of them; Shift + drag with Erase does the other one.'),
            m2('scale_mode','Grow / Shrink Mode',BC.BC_SCALE_MODES,('Grow','Shrink','Set To Target','Smooth Sizes','Restore'),0,'What a plain drag does with Grow / Shrink. The edits are a separate multiplier (Restore takes them away; the falloff and the Variation scale stay).'),
            F('scale_target','Target Scale',1,default_value=(1.0,),min=0.01,max=10,help='Set To Target eases the scale edit towards this.'),
            m2('push_mode','Push Mode',BC.BC_PUSH_MODES,('Push Away','Attract','Drag Along The Stroke','Smooth (gather)'),0,'What a plain drag does with Push / Attract. Points stay on the Paint Target.'),
            m2('orient_mode','Orient Mode',BC.BC_ORIENT_MODES,('Comb Along The Stroke','Face The Brush','Face Away','Random Heading','Restore (random rotation)','Smooth Headings'),0,'What a plain drag does with Orient / Comb. A combed point keeps the heading it was given (its random yaw is dropped); Restore gives it back.'),
            hou.IntParmTemplate('paint_swap_row','Swap To Row',1,default_value=(0,),min=0,max=50,help='Swap Prototype: the Prototype Bank row the points take; 0 draws one of the enabled rows by Weight for every point.'),
            F('clone_yaw','Clone Rotate (deg)',1,default_value=(0.0,),min=-180,max=180,help='Turns every copy of the Clone brush about the surface normal.'),T('clone_random','Random Rotate Copies',default_value=True,help='Every copy also gets its own random turn (by the Seed).'),
            F('clone_scale','Clone Scale',1,default_value=(1.0,),min=0.05,max=10,help='Scales every copy (offsets and the scale edit).'),
            F('clone_spacing','Clone Spacing (x size)',1,default_value=(1.2,),min=0.2,max=10,help='Dragging the Clone brush stamps a copy every this many source sizes.')])]
    clone=hou.StringParmTemplate('paint_clone','Clone Source',1,default_value=('',),help='The painted points the Clone brush copies (JSON). Ctrl + click with the Clone brush sets it.');clone.hide(True)
    return hou.FolderParmTemplate('paint','Paint',folder_type=hou.folderType.Simple,parm_templates=tuple(basic)+(box('paint_f_adv','Advanced',advanced),info,
        callback(hou.ButtonParmTemplate('paint_clear','Clear Paint',help='Remove every painted point (undoable).'),"kwargs['node'].hdaModule().paint_clear(kwargs['node'])"),data,clone))

def place_folder():
    """Instance Place (v1.9.0): instances placed one at a time, like the transforms of a Copy and Transform SOP, by a table or by clicking a surface in the viewport."""
    tags=base.picker_tags()
    def callback(template,code):
        template.setScriptCallback(code);template.setScriptCallbackLanguage(hou.scriptLanguage.Python);return template
    hide=lambda template,condition:(template.setConditional(hou.parmCondType.HideWhen,condition),template)[1]
    row=(
        hou.ToggleParmTemplate('place_on#','On',default_value=True,help='Switch this instance off without deleting its row.'),
        hou.IntParmTemplate('place_id#','Id',1,default_value=(0,),min=0,max=100000000,help='The stable id of this instance (Variation, Mask, Instance Overrides, primvars and Grow key on it). 0 or a repeated id gets the next free number: press Fix Ids to write them into the table. The viewport tool fills it in.'),
        hou.FloatParmTemplate('place_pos#','Position',3,default_value=(0,0,0),min=-100000,max=100000,help='World position of the instance.'),
        hou.FloatParmTemplate('place_rot#','Rotate (deg)',3,default_value=(0,0,0),min=-360,max=360,help='Rotation in degrees about X, then Y, then Z (fixed axes), the same convention as the Instance Overrides. Applied before the Variation tab rotation.'),
        hou.FloatParmTemplate('place_scale#','Scale',3,default_value=(1,1,1),min=0.0001,max=1000,min_is_strict=True,help='Scale of the instance, multiplied by the Variation tab scale and the Prototype Bank scale.'),
        hou.IntParmTemplate('place_proto#','Prototype Row',1,default_value=(0,),min=0,max=1000,help='The Prototype Bank row this instance uses (its number in the bank). 0 lets the Selection Mode choose. A row that is not enabled is ignored.'),
        hou.IntParmTemplate('place_copies#','Copies',1,default_value=(1,),min=1,max=9999,help='Make an array like the Copy and Transform SOP: this many copies of the instance, each one moved by one more step (below). 1 is a single instance. The copies share the row: On, Prototype Row and the viewport Ctrl-click act on all of them; copy 0 keeps the row Id and the others get ids derived from it (a row that makes copies needs an Id below 100000).'),
        hide(hou.FloatParmTemplate('place_ctrans#','Step Translate',3,default_value=(0,0,0),min=-1000,max=1000,help='How far each copy moves from the one before: X, Y, Z in the Step Space.'),'{ place_copies# <= 1 }'),
        hide(hou.FloatParmTemplate('place_crot#','Step Rotate (deg)',3,default_value=(0,0,0),min=-360,max=360,help='How much each copy turns from the one before (degrees about X, then Y, then Z).'),'{ place_copies# <= 1 }'),
        hide(hou.FloatParmTemplate('place_cscale#','Step Scale',1,default_value=(1.0,),min=0.0001,max=1000,min_is_strict=True,help='Each copy is this many times the size of the one before (1 keeps the size, 0.9 shrinks every copy by ten percent).'),'{ place_copies# <= 1 }'),
        hide(hou.MenuParmTemplate('place_cspace#','Step Space',('0','1'),('Local (follows the copy)','World'),default_value=0,help='Local: every step is applied in the frame of the previous copy, like the Copy and Transform SOP, so a rotation makes spirals and fans and the translation turns and shrinks with the copy. World: the translation is along the world axes, the rotation turns the copy about its own position in world axes.'),'{ place_copies# <= 1 }'))
    table=hou.FolderParmTemplate('places','Placed Instances',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=row)
    info=hou.StringParmTemplate('place_info','Placed',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many instances are placed.')
    info.setDefaultExpression(('hou.pwd().hdaModule().place_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('place','Instance Place',folder_type=hou.folderType.Simple,parm_templates=(
        callback(hou.ButtonParmTemplate('place_start','Place Instances in Viewport',help='Switch to Instance Place and enter the viewport tool: click a surface to place one instance at a time (a row is added to the table). Press, drag and release: the drag turns and scales the new instance (Drag Sets Rotation And Scale). Ctrl-click deletes the placed instance under the mouse; the wheel with Shift changes the scale, with Ctrl the rotation; [ ] scale, comma and period rotate, 0 to 9 pick the Prototype Row (0 = automatic). Esc or Enter finishes.'),"kwargs['node'].hdaModule().place_start(kwargs['node'])"),
        hou.StringParmTemplate('place_target','Place On',1,default_value=('',),tags=tags,help='The surface the tool places on: a Mesh, a basic shape or a hierarchy of the Scene Stream (first input). Empty: the ground plane Y = 0.'),
        hou.FloatParmTemplate('place_align','Align To Surface',1,default_value=(0.0,),min=0,max=1,help='0 keeps new instances upright, 1 tilts their up axis (+Y) fully onto the surface normal.'),
        hou.FloatParmTemplate('place_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves a new instance along the surface normal (negative sinks it into the surface).'),
        hou.FloatParmTemplate('place_snap','Snap Position',1,default_value=(0.0,),min=0,max=1000,help='Snap new instances to a grid of this size (X and Z, in scene units; the point is put back on the surface). 0 = off.'),
        hou.FloatParmTemplate('place_snap_rot','Snap Rotation (deg)',1,default_value=(0.0,),min=0,max=180,help='Round the rotation of a new instance about the up axis to a multiple of this many degrees (15 gives 0, 15, 30 ...). 0 = off.'),
        hou.ToggleParmTemplate('place_dragset','Drag Sets Rotation And Scale',default_value=True,help='On: press the mouse button to set the position, drag to turn the new instance (sideways, half a degree per pixel) and scale it (up doubles its size every 150 pixels), release to place it. Off: a click places at once.'),
        hou.FloatParmTemplate('place_def_scale','New Scale',1,default_value=(1.0,),min=0.0001,max=1000,min_is_strict=True,help='The scale a new instance gets (the wheel with Shift and the [ ] keys change it in the viewport).'),
        hou.FloatParmTemplate('place_def_yaw','New Rotation (deg)',1,default_value=(0.0,),min=-360,max=360,help='The rotation about the up axis a new instance gets (the wheel with Ctrl and the comma and period keys change it in the viewport).'),
        hou.FloatParmTemplate('place_def_yawrand','Random Rotation (+/- deg)',1,default_value=(0.0,),min=0,max=180,help='A random extra rotation about the up axis for every new instance, from minus to plus this many degrees.'),
        hou.IntParmTemplate('place_def_proto','New Prototype Row',1,default_value=(0,),min=0,max=1000,help='The Prototype Bank row a new instance uses; 0 lets the Selection Mode choose (the keys 0 to 9 set it in the viewport).'),
        hou.IntParmTemplate('place_def_copies','New Copies',1,default_value=(1,),min=1,max=9999,help='Copies a new instance gets (1 = a single instance). More makes an array like the Copy and Transform SOP from every click.'),
        hou.FloatParmTemplate('place_def_ctrans','New Step Translate',3,default_value=(0,0,0),min=-1000,max=1000,help='The step translation of a new instance that makes copies.'),
        hou.FloatParmTemplate('place_def_crot','New Step Rotate (deg)',3,default_value=(0,0,0),min=-360,max=360,help='The step rotation of a new instance that makes copies.'),
        hou.FloatParmTemplate('place_def_cscale','New Step Scale',1,default_value=(1.0,),min=0.0001,max=1000,min_is_strict=True,help='The step scale of a new instance that makes copies.'),
        hou.MenuParmTemplate('place_def_cspace','New Step Space',('0','1'),('Local (follows the copy)','World'),default_value=0,help='Local or World steps for a new instance that makes copies.'),
        hou.IntParmTemplate('place_seed','Rotation Seed',1,default_value=(1,),min=0,max=10000,help='Seed of the random rotation of new instances.'),
        *((hou.FloatParmTemplate('place_def_scalerange','Random Scale (min / max)',2,default_value=(1.0,1.0),min=0.0001,max=1000,min_is_strict=True,help='Every stamp is scaled by a random number between these two (on top of New Scale and the drag). 1 and 1: no randomness. 0.8 and 1.3: from 20 percent smaller to 30 percent bigger. The result is written to the row, so you can still change any single instance.'),
           hou.FloatParmTemplate('place_def_tilt','Random Tilt (+/- deg)',1,default_value=(0.0,),min=0,max=90,help='A random lean off the up axis for every stamp, from minus to plus this many degrees (about X and about Z).'),
           hou.ToggleParmTemplate('place_def_protorand','Random Prototype',default_value=False,help='Every stamp takes a random enabled row of the Prototype Bank, by its Weight (instead of New Prototype Row). The row is written to the instance, so you can still change it.')) if STAMP else ()),
        hou.StringParmTemplate('place_curve','Along Curve Prim',1,default_value=('',),tags=tags,help='A BasisCurves prim (or a prim whose subtree holds curves) of the Scene Stream: the Place Along Curve button adds one instance per sample of it.'),
        hou.MenuParmTemplate('place_curve_mode','Along Curve By',('0','1'),('Count','Spacing'),default_value=0,help='Count: this many instances along every curve, the ends included. Spacing: one instance every so many scene units.'),
        hide(hou.IntParmTemplate('place_curve_count','Along Curve Count',1,default_value=(10,),min=1,max=100000,help='Instances along every curve.'),'{ place_curve_mode != 0 }'),
        hide(hou.FloatParmTemplate('place_curve_spacing','Along Curve Spacing',1,default_value=(1.0,),min=0.001,max=100000,help='Distance between instances along the curve.'),'{ place_curve_mode != 1 }'),
        hou.ToggleParmTemplate('place_curve_follow','Follow Curve',default_value=True,help='Turn every instance so that its +Z axis points along the curve (about the up axis); New Rotation is added.'),
        hou.ToggleParmTemplate('place_curve_project','Project On Surface',default_value=False,help='Put the instances on the Place On surface (straight down from the curve) and align them with Align To Surface.'),
        callback(hou.ButtonParmTemplate('place_curve_go','Place Along Curve',help='Append one instance per curve sample to the table (undoable). Scale, rotation offset and Prototype Row come from the New settings.'),"kwargs['node'].hdaModule().place_along_curve(kwargs['node'])"),
        info,
        callback(hou.ButtonParmTemplate('place_fix','Fix Ids',help='Write a unique id into every row that has none or a repeated one (undoable).'),"kwargs['node'].hdaModule().place_normalize(kwargs['node'])"),
        callback(hou.ButtonParmTemplate('place_clear','Clear Placed Instances',help='Remove every placed instance (undoable).'),"kwargs['node'].hdaModule().place_clear(kwargs['node'])"),
        *((callback(hou.ButtonParmTemplate('place_gallery','Open Stamp Gallery',help='A panel like the Layout tool\'s: the Place / Delete / Clear buttons, Transform / Asset / Advanced tabs and a grid of the prototypes to click. It can be docked next to the viewport.'),"kwargs['node'].hdaModule().gallery_open(kwargs['node'])"),) if STAMP else ()),
        table))

def noise_folder():
    """Position noise (v1.22.0): every Distribution Mode, any axis."""
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    return hou.FolderParmTemplate('noise','Noise',folder_type=hou.folderType.Simple,parm_templates=(
        hou.ToggleParmTemplate('noise_on',('Noise Positional Shift' if MASKNOISE else 'Noise') if PROXYVIEW else 'Position Noise',default_value=False,help='Move every point by a noise vector, for every Distribution Mode. Off: the points are exactly as the distribution made them. The noise runs before the Mask, the Field Stack and everything after, so those work on the moved points.'),
        hide(menu('noise_type','Noise Type',('Perlin','Simplex','Random (per point)','Curl (flowing)')+(('Value (smooth)','Alligator (irregular cells)','Worley / Cellular','Voronoi (cell borders)','Ridged Multifractal','Billow (puffy)','Turbulence','FBM (multiscale)','Domain Warp','Flow (evolving)','Periodic (tiling)') if PROXYVIEW else ()),help='Perlin and Simplex: smooth noise that moves neighbouring points alike (the pattern follows the position). Random: every point moves on its own (keyed on its stable id). Curl: swirling, divergence free noise.'+(' Value: smooth interpolated randomness, a gentle deformation. Alligator: irregular, cellular-looking noise, rocky organic displacement. Worley: organic cells and clusters. Voronoi: cell borders and distance fields, fractures. Ridged Multifractal: sharp crests and valleys, mountains and wrinkles. Billow: rounded puffy formations, clouds and terrain. Turbulence: layered chaotic patterns, erosion. FBM: multiscale natural variation, landscapes. Domain Warp: twisted swirling patterns, complex masks. Flow: smooth patterns that evolve as Pattern Offset X changes, animated distortion. Periodic: a pattern that repeats seamlessly every Period, modular geometry.' if PROXYVIEW else '')),'{ noise_on == 0 }'),
        hide(hou.FloatParmTemplate('noise_amp','Amount (X Y Z)',3,default_value=(0.5,0.0,0.5),min=0,max=10,help='How far a point may move on each axis, in the local units of the layout. Set an axis to 0 to leave it alone (the default moves points on the ground and keeps their height). A point never moves further than this on any axis.'),'{ noise_on == 0 }'),
        hide(hou.FloatParmTemplate('noise_freq','Frequency',1,default_value=(0.5,),min=0.001,max=20,help='Size of the pattern: 0.5 repeats about every 2 units, a higher value gives a finer pattern. Not used by Random.'),'{ noise_on == 0 } { noise_type == 2 }'),
        *((hide(hou.FloatParmTemplate('noise_period','Period',1,default_value=(4.0,),min=0.1,max=1000,help='Periodic only: the distance after which the pattern repeats. It is rounded to a whole number of noise cells (Period x Frequency) so the pattern tiles, and every Octave repeats with it.'),'{ noise_on == 0 } { noise_type != 14 }'),) if PROXYVIEW else ()),
        hide(hou.IntParmTemplate('noise_octaves','Octaves',1,default_value=(1,),min=1,max=8,min_is_strict=True,max_is_strict=True,help='Layers of finer noise added on top (turbulence). 1 is a plain pattern.'),'{ noise_on == 0 } { noise_type == 2 }'),
        hide(hou.FloatParmTemplate('noise_rough','Roughness',1,default_value=(0.5,),min=0,max=1,help='How strong every finer layer is compared to the one before it.'),'{ noise_on == 0 } { noise_type == 2 } { noise_octaves < 2 }'),
        hide(hou.FloatParmTemplate('noise_offset','Pattern Offset',3,default_value=(0.0,0.0,0.0),min=-100,max=100,help='Slide the pattern through space (animate it for moving noise). Not used by Random.'),'{ noise_on == 0 } { noise_type == 2 }'),
        hide(hou.IntParmTemplate('noise_seed','Noise Seed',1,default_value=(1,),min=0,max=10000,help='A different pattern for every seed.'),'{ noise_on == 0 }'),
        *((hide(menu('noise_viz','Visualize',('Off','On the Instances'),help='Colour the instances by how far the Noise moved them (blue 0 to yellow 1 of the Amount): a dot at every instance, or the colour of the Points Only / Boxes / Spheres display (Debugging tab). Guide purpose, never rendered.'),'{ noise_on == 0 }'),) if PROXYVIEW else ())))

def copy_folder():
    """Copy settings (v1.23.0): import the settings of another Arraytron node (any version)."""
    src=hou.StringParmTemplate('copy_source','Source Node',1,default_value=('',),string_type=hou.stringParmType.NodeReference,tags={'opfilter':'!!LOP!!','oprelative':'.'},help='The Arraytron node to copy the settings from, of any version. Empty: the button looks for another Arraytron node in this network (the one wired to the same input first, then the one with the most changed settings).')
    btn=hou.ButtonParmTemplate('copy_import','Import Settings',help='Copy the settings of the Source Node (or of the Arraytron node found automatically) onto this node. Parameters are matched by name; the single Prototype of the first releases becomes row 1 of the Prototype Bank. From code: hou.pwd().hdaModule().copy_settings(dst, src).')
    btn.setScriptCallback("kwargs['node'].hdaModule().import_settings(kwargs['node'])");btn.setScriptCallbackLanguage(hou.scriptLanguage.Python)
    info=hou.StringParmTemplate('copy_info','Last Import',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='Read only. What the last Import Settings copied.')
    info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('copyset','Copy Settings',folder_type=hou.folderType.Simple,parm_templates=(src,btn,info))

def rows_folder():
    """Rows (v1.14.0): the linear modes (Line, Circle, Curve) scatter in several parallel rows, optionally randomised."""
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('rows_info','Rows',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many rows and points the Rows stage made.')
    info.setDefaultExpression(('hou.pwd().hdaModule().rows_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('rows','Rows',folder_type=hou.folderType.Simple,parm_templates=(
        hou.IntParmTemplate('rows_count','Rows',1,default_value=(1,),min=1,max=50,help='How many parallel rows the path is laid out in. 1 is the path alone, exactly as before. Line: rows next to each other; Circle: concentric rings; Curve: copies of the curve pushed to the side. The Count / Spacing of the mode is the number of points of ONE row, so the total is Rows times that. Row 0 keeps its ids and every other row gets ids derived from them, so changing the number of rows never renames a point.'),
        hou.FloatParmTemplate('rows_spacing','Row Spacing',1,default_value=(0.5,),min=0,max=100000,help='The distance between two rows, sideways from the path (horizontal and perpendicular to it; for a Circle in its plane, radially).'),
        hou.ToggleParmTemplate('rows_center','Centre The Rows',default_value=True,help='On: the rows are spread around the path (the middle one is on it when the number of rows is odd). Off: the path is the first row and the others follow on one side (a Circle: outwards).'),
        hou.FloatParmTemplate('rows_random','Random Offset',1,default_value=(0.0,),min=0,max=1,help='Randomise the position of every point sideways by up to this fraction of half the Row Spacing, so the rows are not straight lines. 0 keeps them straight. Works with one row too (a rough band along the path).'),
        hou.FloatParmTemplate('rows_shift','Random Shift Along',1,default_value=(0.0,),min=0,max=1,help='Randomise the position of every point along the path by up to this fraction of half the gap between neighbours, so the points of the rows do not line up. 0 keeps them in step.'),
        (hou.FloatParmTemplate('rows_stagger','Stagger Rows',1,default_value=(0.0,),min=0.0,max=1.0,help='Shift every second row along the path by this fraction of the gap between neighbours: 0 is off, 0.5 a brick pattern, 1 a full gap (the points line up again).'+(' Above 1 it cycles (1.5 is 0.5). In a Circle the odd rings are turned about the centre, so they stay on their orbit.' if STAGWRAP else '')) if STAGGER else
         hou.ToggleParmTemplate('rows_stagger','Stagger Rows',default_value=False,help='Shift every second row along the path by half the gap between neighbours (a brick pattern).')),
        hou.IntParmTemplate('rows_seed','Rows Seed',1,default_value=(1,),min=0,max=10000,help='Seed of the random offsets. They are keyed on the id of every point, so a point keeps its offset when other rows come and go.'),
        info))

def biome_folder():
    """Biome (v1.15.0): rule based scatter on a terrain by elevation, slope, moisture and temperature, one row per biome."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    rng=lambda name,label,default,lo,hi,help_:hou.FloatParmTemplate(name,label,2,default_value=default,min=lo,max=hi,help=help_)
    edge=lambda name,label,help_:hou.FloatParmTemplate(name,label,1,default_value=(0.0,),min=0,max=1000000,help=help_)
    effect=lambda name,label,what:hou.FloatParmTemplate(name,label,1,default_value=(1.0,),min=0,max=1,help='How much %s counts for this biome: 1 is the condition as set, 0 ignores it completely (the weight is 1 everywhere), in between it only partly counts. Use it when this biome should follow some conditions and not others (a prototype that follows the elevation but not the temperature: effect 0 for the temperature).'%what)
    row=(
        hou.ToggleParmTemplate('biome_on#','On',default_value=True,help='Switch this biome off without deleting its row.'),
        hou.StringParmTemplate('biome_name#','Name',1,default_value=('Biome',),help='A name for the read-out.'),
        hou.FloatParmTemplate('biome_density#','Density (per 100 area)',1,default_value=(20.0,),min=0,max=100000,help='Candidates of this biome per 100 square scene units of terrain (at most 100,000 per biome). Where the conditions hold only partly the candidates are thinned out, so this is the density at full weight. A higher density only ever adds points.'),
        hou.StringParmTemplate('biome_mix#','Prototype Mix',1,default_value=('1',),help='Which Prototype Bank rows this biome plants: bank row numbers with optional weights, separated by spaces, for example 1 2:3 4:0.5 (row 2 three times as often as row 1, row 4 half as often). A row that is not enabled is ignored.'),
        rng('biome_hrange#','Elevation',(-100000.0,100000.0),-1000000,1000000,'The heights (world Y) where this biome grows: minimum and maximum. The defaults cover everything.'),
        edge('biome_hedge#','Elevation Edge','Over this distance outside the elevation range the weight falls smoothly from 1 to 0 (an ecotone). 0 is a hard edge.'),
        effect('biome_heffect#','Elevation Effect','the elevation'),
        rng('biome_srange#','Slope (deg)',(0.0,180.0),0,180,'The slopes where this biome grows, in degrees from flat (0) to a wall (90).'),
        edge('biome_sedge#','Slope Edge','Degrees outside the slope range over which the weight falls from 1 to 0. 0 is a hard edge.'),
        effect('biome_seffect#','Slope Effect','the slope'),
        rng('biome_mrange#','Moisture',(0.0,1.0),-1,2,'The moisture values (0 dry to 1 wet) where this biome grows.'),
        edge('biome_medge#','Moisture Edge','Moisture outside the range over which the weight falls from 1 to 0. 0 is a hard edge.'),
        effect('biome_meffect#','Moisture Effect','the moisture'),
        rng('biome_trange#','Temperature',(-100.0,100.0),-1000,1000,'The temperatures (degrees) where this biome grows.'),
        edge('biome_tedge#','Temperature Edge','Degrees outside the temperature range over which the weight falls from 1 to 0. 0 is a hard edge.'),
        effect('biome_teffect#','Temperature Effect','the temperature'),
        rng('biome_scale#','Scale Min / Max',(0.8,1.2),0.0001,1000,'Every instance gets a random scale between the two (keyed on its id). Multiplied with the Variation tab and Prototype Bank scales.'))+(
        (hou.IntParmTemplate('biome_layer#','Layer',1,default_value=(1,),min=1,max=4,help='Biomes on a LOWER layer (a bigger number: understory, ground cover) keep clear of the points of the layers above them (a smaller number: canopy), by the Clearance of the biome above. Biomes on the same layer do not affect each other, unless one lists the other in Excludes Rows. Layer 1 is the top.'),
         hou.FloatParmTemplate('biome_clear#','Clearance',1,default_value=(0.0,),min=0,max=1000,help='The radius around every point of this biome, multiplied by the point\'s own scale, where the biomes BELOW it (a bigger layer number) and the rows in Excludes Rows are not allowed to put points: the trunk of a tree, the footprint of a bush. 0 (the default) switches this off. Only the biomes above can remove points, so adding a lower layer never moves the ones above.'),
         hou.StringParmTemplate('biome_excl#','Excludes Rows',1,default_value=('',),help='Row numbers (for example 2 3) of biomes that must keep clear of this one, whatever their layer: a mutual exclusion at borders (a meadow that does not grow under the forest). The distance is this biome\'s Clearance. This biome is placed before the rows it excludes.')) if BIOMEX else ())+((hou.MenuParmTemplate('biome_map#','Painted Map',('0','1','2'),('Off','Add And Erase','Only Where Painted'),default_value=0,help='How the painted biome map (the Paint Biome Map tool) acts on this biome. Off: the paint is ignored, exactly as before. Add And Erase: the biome also grows where it was painted, even where the conditions say no, and is kept out where it was erased (Ctrl-drag). Only Where Painted: the biome grows only where the conditions hold AND it is painted.'),) if BIOMEMAP else ())
    table=hou.FolderParmTemplate('biomes','Biomes',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=row)
    info=hou.StringParmTemplate('biome_info','Biomes',1,default_value=('',),tags={'editor':'1','editorlines':'3-8'},help='Read only. The points every biome made in the last cook.')
    info.setDefaultExpression(('hou.pwd().hdaModule().biome_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    biome_map_data=hou.StringParmTemplate('biome_map_data','Biome Map',1,default_value=('',),help='The painted biome map (the stamps of the brush, JSON). Written by the Paint Biome Map tool; Clear All Paint empties it.');biome_map_data.hide(True)
    biome_map_info=hou.StringParmTemplate('biome_map_info','Painted Map',1,default_value=('',),tags={'editor':'1','editorlines':'3-8'},help='Read only. The stamps of every biome row and its Painted Map setting.')
    biome_map_info.setDefaultExpression(('hou.pwd().hdaModule().biomemap_info(hou.pwd())',));biome_map_info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));biome_map_info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    def button(name,label,call,help_,join=True):
        return hou.ButtonParmTemplate(name,label,help=help_,script_callback=call,script_callback_language=hou.scriptLanguage.Python,join_with_next=join)
    map_parms=(
        button('biome_paint_start','Paint Biome Map',"kwargs['node'].hdaModule().biomemap_start(kwargs['node'])",'Select this node and enter the biome painting tool: drag on the terrain to paint where the active biome row grows (keys 1 to 9 pick the row, or set Brush Row), Ctrl-drag keeps it out, [ and ] change the radius, Esc or Enter to finish. Then set the Painted Map of the row.'),
        button('biome_map_clear_row','Clear Row Paint',"kwargs['node'].hdaModule().biomemap_clear(kwargs['node'],kwargs['node'].evalParm('biome_brush_row'))",'Remove the paint of the Brush Row (undoable).'),
        button('biome_map_clear','Clear All Paint',"kwargs['node'].hdaModule().biomemap_clear(kwargs['node'])",'Remove all the painted biome map (undoable).',False),
        hou.IntParmTemplate('biome_brush_row','Brush Row',1,default_value=(1,),min=1,max=32,help='The biome row the brush paints (the keys 1 to 9 set it while painting).'),
        hou.FloatParmTemplate('biome_brush_radius','Brush Radius',1,default_value=(2.0,),min=0.01,max=100000,help='The radius of the brush in scene units ([ and ] or Shift + wheel while painting).'),
        hou.FloatParmTemplate('biome_brush_strength','Brush Strength',1,default_value=(1.0,),min=0,max=1,help='How strongly one dab paints or erases (the weight it reaches in the middle of the brush); 1 is full (- and = or Ctrl + wheel while painting).'),
        hou.MenuParmTemplate('biome_brush_falloff','Brush Falloff',('0','1','2','3'),('Linear','Smooth','Gaussian','Hard'),default_value=1,help='How the paint fades from the middle of the brush to its rim (F while painting).'),
        hou.IntParmTemplate('biome_map_res','Map Resolution',1,default_value=(256,),min=16,max=2048,help='The painted map is a grid of this many cells along X and along Z over the terrain: the finer, the sharper the borders of the painted areas (and the slower a cook with a lot of paint).'),
        biome_map_info,biome_map_data) if BIOMEMAP else ()
    preset_buttons=(hou.ButtonParmTemplate('biome_preset_load','Load Preset...',help='Replace the Biomes table with a ready-made one (Temperate Forest, Alpine, Coastal Wetland, Desert) or one of your own. Elevations are fitted to the height of the Terrain prim. Undoable.',script_callback="kwargs['node'].hdaModule().biome_preset_load(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python,join_with_next=True),
        hou.ButtonParmTemplate('biome_preset_save','Save Preset...',help='Save the current Biomes table as a preset of your own (elevations stored as fractions of the terrain height, so it fits other terrains). Stored next to the Asset Library.',script_callback="kwargs['node'].hdaModule().biome_preset_save(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python)) if BIOMEX else ()
    return hou.FolderParmTemplate('biome','Biome',folder_type=hou.folderType.Simple,parm_templates=(
        hou.StringParmTemplate('biome_prim','Terrain',1,default_value=('/World/Terrain',),tags=tags,help='The terrain to scatter on: a prim in the Scene Stream (first input), a Mesh or a basic shape, or any prim whose subtree holds some. Elevation is the height (world Y), slope the angle of the surface from flat.'),
        hou.IntParmTemplate('biome_seed','Seed',1,default_value=(1,),min=0,max=10000,help='Seed of the candidates and of every random choice (survival, prototype, scale, noise).'),
        menu('biome_normal','Normal',('Face','Smooth'),default_value=1,help='Face: the flat normal of the triangle. Smooth: the area-weighted vertex normals.'),
        hou.FloatParmTemplate('biome_align','Align to Normal',1,default_value=(1.0,),min=0,max=1,help='0 keeps every instance upright, 1 tilts its up axis (+Y) fully onto the terrain normal.'),
        hou.FloatParmTemplate('biome_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves every instance along the terrain normal (negative sinks it).'),
        menu('biome_moist_mode','Moisture From',('Constant','Noise','Distance To Water','Image'),default_value=1,help='Constant: one value everywhere. Noise: fractal noise. Distance To Water: 1 at a water mesh or curve prim, falling to 0 at the Reach. Image: a grey value image seen from above.'),
        hide(hou.FloatParmTemplate('biome_moist_const','Moisture',1,default_value=(0.5,),min=0,max=1,help='The moisture everywhere.'),'{ biome_moist_mode != 0 }'),
        hide(hou.StringParmTemplate('biome_water','Water Prim',1,default_value=('',),tags=tags,help='A mesh, shape or curve prim (or a hierarchy) of the Scene Stream that counts as water: a lake, a river.'),'{ biome_moist_mode != 2 }'),
        hide(hou.FloatParmTemplate('biome_water_reach','Water Reach',1,default_value=(10.0,),min=0.001,max=100000,help='The distance from the water (measured on the ground plane) where the moisture has fallen to 0.'),'{ biome_moist_mode != 2 }'),
        hide(hou.StringParmTemplate('biome_moist_image','Moisture Image',1,default_value=('',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.exr,*.png,*.jpg,*.tif,*.tiff,*.tga,*.hdr'},help='A grey value image (the luminance) projected from above onto the terrain.'),'{ biome_moist_mode != 3 }'),
        hide(hou.FloatParmTemplate('biome_moist_center','Image Centre (X, Z)',2,default_value=(0.0,0.0),min=-100000,max=100000,help='Where the middle of the image lies on the ground plane.'),'{ biome_moist_mode != 3 }'),
        hide(hou.FloatParmTemplate('biome_moist_size','Image Size (X, Z)',2,default_value=(20.0,20.0),min=0.001,max=1000000,help='The width and depth the image covers.'),'{ biome_moist_mode != 3 }'),
        hou.FloatParmTemplate('biome_moist_noise','Moisture Variation',1,default_value=(0.0,),min=0,max=1,help='Adds noise to the moisture (up to plus or minus this much), so the borders are not smooth contours.'),
        hou.FloatParmTemplate('biome_moist_bias','Moisture Bias',1,default_value=(0.0,),min=-1,max=1,help='Added to the moisture (a wetter or drier world); the result is kept in 0 to 1.'),
        hou.FloatParmTemplate('biome_temp','Temperature (base)',1,default_value=(15.0,),min=-1000,max=1000,help='The temperature in degrees at the Base Height.'),
        hou.FloatParmTemplate('biome_temp_h','Base Height',1,default_value=(0.0,),min=-1000000,max=1000000,help='The height (world Y) where the temperature is the base temperature.'),
        hou.FloatParmTemplate('biome_lapse','Lapse (deg per 100 units)',1,default_value=(10.0,),min=-1000,max=1000,help='How much colder it gets for every 100 scene units of height (the real atmosphere loses about 0.65 degrees per 100 metres; use more for a small stylised terrain).'),
        hou.FloatParmTemplate('biome_temp_noise','Temperature Noise',1,default_value=(0.0,),min=0,max=1000,help='Noise added to the temperature, plus or minus this many degrees.'),
        hou.FloatParmTemplate('biome_warm','Warm Facing (deg)',1,default_value=(0.0,),min=-1000,max=1000,help='Slopes that face the Warm Direction are warmer by up to this many degrees (and the opposite slopes colder), like a sunny and a shady hillside. 0 turns it off.'),
        hou.FloatParmTemplate('biome_warm_dir','Warm Direction (deg)',1,default_value=(180.0,),min=-360,max=360,help='The direction the warm slopes face, in degrees in the XZ plane from +X towards +Z.'),
        hide(hou.FloatParmTemplate('biome_noise_freq','Noise Frequency',1,default_value=(0.08,),min=0.0001,max=1000,help='Frequency of the noise used for moisture and temperature variation, in cycles per scene unit.'),'{ biome_moist_mode != 1 } { biome_moist_noise == 0 } { biome_temp_noise == 0 }'),
        info)+preset_buttons+map_parms+(table,))

def falloff_folder():
    """Falloff (v1.12.0): the scatter is full size and densest in the centre of its layout and fades towards the edges (scale and density)."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('fall_info','Falloff',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. The centre and reach of the falloff and how many points it kept.')
    info.setDefaultExpression(('hou.pwd().hdaModule().falloff_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('falloff','Falloff',folder_type=hou.folderType.Simple,parm_templates=(
        hou.ToggleParmTemplate('fall_on','Falloff',default_value=False,help='Off: one density and one scale all over, exactly as before. On: the scatter is full size and densest in the centre of its layout and fades towards the edges. It works with every Distribution Mode and after the Mask and the Field Stack (their results are kept).'),
        hide(menu('fall_region','Region',('Automatic (follows the mode)','Whole layout'),default_value=0,help='Automatic: Cluster mode fades every cluster to its own boundary (its centre and radius, not the box or circle around all of them); Paint mode fades across the width of every stroke (the distance to the nearest stroke path divided by its brush radius; scenes painted before v1.13.0 have no stroke paths and use the whole layout until they are painted again); Grid mode uses all three axes when the grid has layers in Y; every other mode the whole layout. Whole layout: always one centre and one reach for everything (the behaviour of v1.12.0).'),'{ fall_on == 0 }'),
        hide(menu('fall_shape','Shape',('Radial (circle)','Box (every edge)')+(('Mask Shape (edge of the Mask)',) if FALLMASK else ()),default_value=0,help='Radial: the distance from the centre divided by the reach, so the fade is circular. Box: every edge of the layout fades, not only the corners (the largest of the offsets along the axes divided by the half size of the layout; per cluster a square of the cluster radius). Along a paint stroke the distance to the path is used whatever the shape.'),'{ fall_on == 0 }'),
        hide(menu('fall_curve','Curve',('Linear','Smooth','Gaussian'),default_value=1,help='How the weight falls from 1 in the centre to 0 at the edge: Linear, Smooth (smoothstep) or Gaussian.'),'{ fall_on == 0 }'),
        hide(hou.FloatParmTemplate('fall_inner','Flat Centre (%)',1,default_value=(0.0,),min=0,max=95,help='The central part of the reach (in percent) that keeps full size and full density before the fade starts.'),'{ fall_on == 0 }'),
        hide(hou.FloatParmTemplate('fall_density','Edge Density (%)',1,default_value=(0.0,),min=0,max=100,help='The share of the points that is kept at the edge. 0: the density falls to nothing at the edge. 100: the density does not change (only the scale falls). A point is kept when its own random number (keyed on its id) is below this share plus the rest times the weight, so more weight or more edge density only ever adds points.'),'{ fall_on == 0 }'),
        hide(hou.FloatParmTemplate('fall_scale','Edge Scale',1,default_value=(0.2,),min=0,max=1,help='The scale at the edge as a fraction of the full size (the centre keeps the true scale). 1: the scale does not change (only the density falls). Multiplied with the Mask Scale and the Field Stack scale.'),'{ fall_on == 0 }'),
        hide(hou.MenuParmTemplate('fall_axes','Axes',('0','1'),('X and Z (ground plane)','X, Y and Z'),default_value=0,help='Which coordinates count for the distance. X and Z (the default) fades on the ground plane whatever the height; X, Y and Z fades in all directions (a vertical line or a volume). With Region Automatic a Grid that has layers in Y (a 3D matrix) always fades in all three axes, so its top and bottom boundaries are respected too.'),'{ fall_on == 0 }'),
        hide(menu('fall_center_mode','Centre',('Automatic (middle of the layout)','Custom'),default_value=0,help='Automatic: the middle of the bounding box of the generated points. Custom: the position below.'),'{ fall_on == 0 }'),
        hide(hou.FloatParmTemplate('fall_center','Centre Position',3,default_value=(0,0,0),min=-100000,max=100000,help='The centre of the falloff in the space the points are generated in (the layout space of Line, Area, Grid and Circle; world space of Surface, Cluster and Imported Points).'),'{ fall_on == 0 } { fall_center_mode == 0 }'),
        hide(menu('fall_radius_mode','Reach',('Automatic (to the farthest point)','Custom'),default_value=0,help='Automatic: the distance of the farthest generated point (the box shape: the half sizes of the layout). Custom: the radius below, which also keeps the falloff steady while you change the count.'),'{ fall_on == 0 }'),
        hide(hou.FloatParmTemplate('fall_radius','Reach Radius',1,default_value=(10.0,),min=0.001,max=100000,help='The distance from the centre where the weight reaches 0 (the box shape: the half size). Points farther away are at the edge density and the edge scale.'),'{ fall_on == 0 } { fall_radius_mode == 0 }'),
        *((hide(menu('fall_mask_depth','Fade Depth',('Whole shape (from its deepest point)','Fixed width'),default_value=0,help='Whole shape: the fade runs from the deepest point of the shape (the middle of every blob, strip or piece of it) to its edge, so the scale and the density grade smoothly across the whole shape, big and small pieces each over their own size, like a Radial falloff that follows the shape. Fixed width: only the Fade Width next to the edge fades; the rest of the shape stays at full size and density.'),'{ fall_on == 0 } { fall_shape != 2 }'),
           hide(menu('fall_mask_edge','Fade',('Inside the shape','Outside the shape','Both sides of the edge'),default_value=0,help='Mask Shape: where the fade is. Inside: full size deep inside the shape of the Mask, fading to nothing at its edge, none outside. Outside: full inside, feathering out beyond the edge. Both sides: half at the edge, full a Width inside, nothing a Width outside.'),'{ fall_on == 0 } { fall_shape != 2 }'),
           hide(hou.FloatParmTemplate('fall_mask_width','Fade Width',1,default_value=(2.0,),min=0.001,max=100000,help='The distance, in scene units, the fade takes from the edge of the Mask shape. A very wide fade makes the distance map coarser (it is looked at on a grid of at most 160 cells along the longer side). With Fade Depth Whole shape and Fade Inside the width is not used: the fade is as deep as the shape.'),'{ fall_on == 0 } { fall_shape != 2 } { fall_mask_depth == 0 fall_mask_edge == 0 }'),
           hide(hou.ToggleParmTemplate('fall_mask_keep','Keep Points Beyond The Fade',default_value=False,help='Off (the default): the points beyond the fade (outside the shape, or farther than the Fade Width outside it) are removed, so Edge Density can stay at 100 and only the SCALE falls towards the edge. On: they stay, at the edge density and the edge scale (a dust of tiny instances all over the layout when the density is high).'),'{ fall_on == 0 } { fall_shape != 2 }'),
           hide(hou.FloatParmTemplate('fall_mask_level','Mask Level',1,default_value=(0.5,),min=0.001,max=1,help='The shape is where the Mask weight (after Invert and the Low / High remap of the Mask section) is at least this. Works with every Mask Source: noise, image, mesh primvar, the painted mask and the Houdini paint.'),'{ fall_on == 0 } { fall_shape != 2 }')) if FALLMASK else ()),
        hide(hou.IntParmTemplate('fall_seed','Falloff Seed',1,default_value=(1,),min=0,max=10000,help='Seed of the random numbers that decide which points survive the density falloff.'),'{ fall_on == 0 }'),
        info))

def mask_folder():
    """Mask (v0.5.0): one 0..1 value per point from noise, an image or a mesh primvar, used to remove points and / or scale them."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('mask_info','Mask',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. The weight range of the mask over the generated points and how many points survived.')
    info.setDefaultExpression(('hou.pwd().hdaModule().mask_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    on_mesh='{ mask_source == 0 } { mask_source == 1 } { mask_source == 2 mask_proj != 2 }'+(' { mask_source == 4 }' if MASKPAINT else '')+(' { mask_source == 5 }' if HPAINT else '')
    fade_parms=()
    if MASKFADE:                                                                                   # v1.32.0: re-fade the edge of any mask with a width, grow / shrink and curve of your own; a Scale Response curve
        no_mask_='{ mask_source == 0 }';no_fade='{ mask_source == 0 } { mask_fade_on == 0 }'
        fade_parms=(
            hide(hou.ToggleParmTemplate('mask_fade_on','Edge Fade',default_value=False,help='Re-fade the EDGE of the mask with a fade you control, whatever softness it was painted, drawn or noised with. The shape is where the mask is at least Fade Level; the new weight is 1 deep inside it, 0 far outside and falls from one to the other over Fade Width centred on its edge, with the Fade Curve; Grow / Shrink moves the edge. Works with every Mask Source, the painted mask and the Houdini paint included. Off: the mask is used as it is.'),no_mask_),
            hide(hou.FloatParmTemplate('mask_fade_width','Fade Width',1,default_value=(2.0,),min=0.001,max=100000,help='The width, in scene units, of the transition from full weight to none, centred on the edge of the mask (half of it inside the edge, half outside). A narrow width is a hard edge, a wide one a long soft slope: independent of how softly the mask was painted. Looked at on a grid (Fade Resolution), so a width under about two cells is rounded to the cell.'),no_fade),
            hide(hou.FloatParmTemplate('mask_fade_grow','Grow / Shrink',1,default_value=(0.0,),min=-100000,max=100000,help='Moves the edge of the mask outwards (positive) or inwards (negative) by this distance in scene units before it is faded.'),no_fade),
            hide(hou.MenuParmTemplate('mask_fade_curve','Fade Curve',('0','1','2'),('Linear','Smooth','Gaussian'),default_value=1,help='The shape of the fade across its width: Linear, Smooth (smoothstep) or Gaussian.'),no_fade),
            hide(hou.FloatParmTemplate('mask_fade_level','Fade Level',1,default_value=(0.5,),min=0.001,max=1,help='Which mask value is the edge: the shape is where the mask the source gives is at least this. 0.5 for a mask painted 0 to 1; lower it to include the soft outer part of a brush, raise it to keep only the core.'),no_fade),
            hide(hou.IntParmTemplate('mask_fade_res','Max Grid Cells',1,default_value=(256,),min=16,max=1024,help='The edge is measured on a grid with about six cells across the Fade Width (a fixed lattice, so a point gets the same weight whatever the other points are). This is the most cells it may have along the longer side of the layout: a narrow fade on a big layout gets coarser cells than six per width when the cap is reached. More follows a narrow fade more closely and costs more per cook.'),no_fade),
            hou.ToggleParmTemplate('mask_scale_curve_on','Scale Response Curve',default_value=False,help='Give the SCALE its own curve of the mask weight (Mask Effect Scale or Density + Scale), so it can follow the mask differently from the density: the horizontal axis is the weight (after Invert, Low / High, Gamma and the Remap Curve), the vertical the weight the scale follows. The density keeps following the weight itself.'),
            hide(hou.RampParmTemplate('mask_scale_curve','Scale Response',hou.rampParmType.Float,default_value=2,default_basis=hou.rampBasis.Linear,help='The curve the scale follows: pull it down for smaller instances at partial weight, make it a plateau for a hard step, flip it for the opposite.'),'{ mask_scale_curve_on == 0 }'))
    export_parms=()
    if MASKEXPORT:                                                                                 # v1.32.0: write the mask out, bake it to an image, save and load the paint
        no_mask='{ mask_source == 0 }';not_saved='{ mask_source != 4 mask_source != 5 }' if HPAINT else '{ mask_source != 4 }'
        def xbutton(name,label,call,help_,condition,join=True):
            return hide(hou.ButtonParmTemplate(name,label,help=help_,script_callback=call,script_callback_language=hou.scriptLanguage.Python,join_with_next=join),condition)
        export_info=hou.StringParmTemplate('mask_export_info','Last Export',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. What the last Export, Bake, Save or Load did.');export_info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }');export_info.setConditional(hou.parmCondType.HideWhen,no_mask)
        export_parms=(
            hide(hou.StringParmTemplate('mask_export_path','Mask File',1,default_value=('$HIP/arraytron_mask.png',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.png,*.exr,*.tif,*.tiff,*.json','filechooser_mode':'read_and_write'},help='Where Export Mask Image, Bake To Image, Save Paint and Load Paint read and write: a .png (16 bit grey), .exr or .tif for the image, a .json for the saved paint (the extension is changed to .json for Save Paint).'),no_mask),
            hide(menu('mask_export_extent','Export Area',('Automatic (the paint, or the points)','Custom (the Image Center and Size)'),default_value=0,help='What the image covers, seen from above (X and Z). Automatic: the painted extent for the painted mask, the baked map for the Houdini paint, otherwise the generated points, plus a tenth of margin. Custom: the Center and Size of the Image source (Mask Details).'),no_mask),
            hide(hou.IntParmTemplate('mask_export_res','Image Size',1,default_value=(1024,),min=8,max=8192,help='Pixels along the longer side of the exported image.'),no_mask),
            xbutton('mask_export_go','Export Mask Image',"kwargs['node'].hdaModule().mask_export(kwargs['node'])",'Write the RAW mask weight (before Invert and the remap) as an image over the Export Area, seen from above: a 16 bit grey .png, or .exr / .tif. Use it as an Image mask, in a paint program, or in another scene.',no_mask),
            xbutton('mask_bake_go','Bake To Image',"kwargs['node'].hdaModule().mask_bake(kwargs['node'])",'Write the mask as an image (as Export Mask Image) and make that image the Mask Source, with the Top projection over the same area: the paint or the noise is no longer evaluated, the mask is a frozen, fast, shareable cache. Invert, Low / High and the rest of the remap keep working on it. Undoable.',no_mask),
            xbutton('mask_save_go','Save Paint',"kwargs['node'].hdaModule().mask_save(kwargs['node'])",'Save the painted mask (or the Houdini paint) to a .json file that Load Paint reads back, here or in another node or scene.',not_saved),
            xbutton('mask_load_go','Load Paint',"kwargs['node'].hdaModule().mask_load(kwargs['node'])",'Read a .json written by Save Paint: the paint, its Unpainted Value, Map Resolution and Map Feather come back and the Mask Source becomes Painted or Houdini Paint. Undoable.',not_saved,False),
            export_info)
    stage_parms=()
    if MASKSTAGE:                                                                                  # v1.38.0: save the mask in the stage as a grid and a primvar; use the masks of the Arraytron nodes above
        not_up='{ mask_source != 6 }';no_mask_s='{ mask_source == 0 }'
        def sbutton(name,label,call,help_,condition,join=False):
            return hide(hou.ButtonParmTemplate(name,label,help=help_,script_callback=call,script_callback_language=hou.scriptLanguage.Python,join_with_next=join),condition)
        sinfo=hou.StringParmTemplate('mstage_info','Saved Mask',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. What this node saves for the nodes below.');sinfo.setDefaultExpression(('hou.pwd().hdaModule().mstage_info(hou.pwd())',));sinfo.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));sinfo.setConditional(hou.parmCondType.DisableWhen,'{ mask_source >= 0 }')
        uinfo=hou.StringParmTemplate('mup_info','Saved Masks Above',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='Read only. The masks saved by the Arraytron nodes above this one (a star marks the ones this node uses).');uinfo.setDefaultExpression(('hou.pwd().hdaModule().mup_info(hou.pwd())',));uinfo.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));uinfo.setConditional(hou.parmCondType.DisableWhen,'{ mask_source >= 0 }');uinfo.setConditional(hou.parmCondType.HideWhen,not_up)
        stage_parms=(
            hou.ToggleParmTemplate('mstage_on','Save Mask For Other Arraytron Nodes',default_value=False,help='Save the final mask weight (what this node\'s Density and Scale used, after Invert, Low / High, Gamma, the curve and Edge Fade) in the stage: as a small grid on the output prim that every Arraytron node below can pick as its Mask Source (Upstream Mask, no paint or noise to evaluate again), and as a primvar on every instance (primvars:<Mask Name>) for shaders and other tools.'),
            hide(hou.StringParmTemplate('mstage_name','Mask Name',1,default_value=('',),help='The name of the saved mask and of its primvar. Empty: the name of this node plus _mask (arraytron1_mask). Letters, digits and underscores; other characters become underscores.'),'{ mstage_on == 0 }'),
            hide(hou.IntParmTemplate('mstage_res','Cache Resolution',1,default_value=(256,),min=8,max=2048,help='Cells along the longer side of the saved grid (it covers the Export Area, Automatic: the generated points plus a tenth of margin). A smooth mask needs 128 to 256; a sharp painted edge more.'),'{ mstage_on == 0 }'),
            hide(sinfo,'{ mstage_on == 0 }'),
            hou.StringParmTemplate('mup_name','Upstream Mask',1,default_value=('',),menu_items=(),menu_labels=(),menu_type=hou.menuType.StringToggle,item_generator_script='hou.pwd().hdaModule().mup_menu(hou.pwd())',item_generator_script_language=hou.scriptLanguage.Python,help='The mask(s) saved by Arraytron nodes above this one (their Save Mask switch). Tick several to combine them.'),
            hou.MenuParmTemplate('mup_combine','Combine',('0','1','2'),('Multiply (inside all)','Maximum (inside any)','Minimum'),default_value=0,help='How several upstream masks make one.'),
            hou.MenuParmTemplate('mup_outside','Outside The Saved Area',('0','1'),('Black (0)','Edge value'),default_value=0,help='What is read beyond the area the upstream node saved the mask over: black, or the value at its edge.'),
            uinfo,
            hou.ButtonParmTemplate('mup_find','Find Upstream Masks',help='Look for masks saved above this node and offer them (a window), also the ones you declined before.',script_callback="kwargs['node'].hdaModule().mup_find_button(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python,join_with_next=True),
            hou.ToggleParmTemplate('mup_ask','Offer Masks When Wired',default_value=True,help='When the first input changes and an Arraytron node above saved a mask, a window offers it as this node\'s Mask (once per mask).'))
        stage_parms=tuple(hide(t,no_mask_s) if t.name() in ('mstage_on',) else (hide(t,not_up) if t.name() in ('mup_name','mup_combine','mup_outside') else t) for t in stage_parms)
    extra=()
    if MASKPAINT:                                                                                  # v1.26.0: the painted mask and the full remap of the weight
        not_painted='{ mask_source != 4 }'
        not_shared='{ mask_source != 4 mask_source != 5 }' if HPAINT else not_painted                    # the settings the painted mask and the Houdini paint share (Unpainted Value, Map Feather, Map Resolution, Paint Surface)
        not_hpaint='{ mask_source != 5 }'
        mask_hpaint_data=hou.StringParmTemplate('mask_hpaint_data','Houdini Paint',1,default_value=('',),help='The mask painted with the Houdini brush, baked by Finish And Scatter (a compressed grid). Clear Houdini Paint empties it.');mask_hpaint_data.hide(True)
        mask_paint_data=hou.StringParmTemplate('mask_paint_data','Painted Mask',1,default_value=('',),help='The painted mask (the stamps of the brush, JSON). Written by the Paint Mask tool; Clear Mask Paint empties it.');mask_paint_data.hide(True)
        def pbutton(name,label,call,help_,join=True):
            return hide(hou.ButtonParmTemplate(name,label,help=help_,script_callback=call,script_callback_language=hou.scriptLanguage.Python,join_with_next=join),not_painted)
        OPS_ITEMS=('Paint','Erase','Add','Subtract')+(('Smooth','Multiply','Maximum','Minimum','Paint Background','Sample Foreground','Sample Background') if MASKFULL else ())
        OPS_HELP=('Operations (the mouse button is the left one; Ctrl and Shift use their own menus below): Paint moves the mask towards the Foreground value, Paint Background towards the Background value, Smooth blurs it under the brush, Multiply, Maximum and Minimum combine it with the Foreground value, and the two Sample entries read the mask under the brush into Foreground or Background instead of painting. Keys 1 to 8. ' if MASKFULL else '')
        def hbutton(name,label,call,help_,join=True):
            return hide(hou.ButtonParmTemplate(name,label,help=help_,script_callback=call,script_callback_language=hou.scriptLanguage.Python,join_with_next=join),not_hpaint)
        hparms=(
            hbutton('mask_hpaint_start','Paint Mask With Houdini Brush',"kwargs['node'].hdaModule().hpaint_start(kwargs['node'])",'Build a paint helper (a geometry object in /obj named after this node: the scattering surface as a dense mesh with a mask attribute and an Attribute Paint SOP) and enter Houdini\'s own Attribute Paint brush with its heat map: every operation, Smooth, Sample, symmetry, pressure, soft edge, opacity. Paint as long as you like (nothing is scattered while you paint), then press Finish And Scatter. The brush starts with this node\'s Foreground, Background, radius, feather and strength. Press the button again to continue the same strokes.'),
            hbutton('mask_hpaint_finish','Finish And Scatter',"kwargs['node'].hdaModule().hpaint_finish(kwargs['node'])",'Read the painted mask back from the paint helper, leave the brush and show this node again: the points are scattered with the painted mask (Mask Effect Density keeps the points where the mask is high, Scale scales them). Undoable.'),
            hbutton('mask_hpaint_clear','Clear Houdini Paint',"kwargs['node'].hdaModule().hpaint_clear(kwargs['node'])",'Forget the baked Houdini paint and delete the paint helper (with its strokes).',False),
            hide(hou.IntParmTemplate('mask_hpaint_detail','Paint Detail',1,default_value=(150,),min=20,max=600,help='How finely the helper surface is cut for Attribute Paint: this many points along the longer side of the surface (a cap of about 200000 triangles applies). A finer mesh paints sharper detail and is slower. Rebuilt the next time the helper cooks.'),not_hpaint),
            hide(hou.FloatParmTemplate('mask_hpaint_plane','Plane Size',1,default_value=(20.0,),min=0.1,max=100000,help='Distribution Modes without a surface (Line, Area, Grid, Circle ...): the helper is a flat square of this size around the origin at Y 0. With a surface (Surface Prim, the Paint Target, the Biome terrain, or a Paint Surface) it is the surface itself.'),not_hpaint),
            mask_hpaint_data) if HPAINT else ()
        extra=(
            pbutton('mask_paint_start','Paint Mask',"kwargs['node'].hdaModule().maskpaint_start(kwargs['node'])",'Select this node and enter the mask brush: drag on the surface to paint the mask and the scatter follows the brush live (Ctrl-drag does the opposite, 1 to 4 pick Paint / Erase / Add / Subtract, [ and ] change the radius, , and . the feather, Esc or Enter to finish). Where the mask is high the scatter is dense, where it is low it is empty.'),
            pbutton('mask_paint_clear','Clear Mask Paint',"kwargs['node'].hdaModule().maskpaint_clear(kwargs['node'])",'Remove all the painted mask (undoable). The mask goes back to the Unpainted Value everywhere.',False),
            hide(menu('mask_brush_op','Brush Operation',OPS_ITEMS,help=OPS_HELP+'Paint: the mask moves towards the Brush Value (a weak brush builds up over several passes, like an airbrush). Erase: towards 0. Add: raises the mask by the brush weight x Brush Value. Subtract: lowers it. Ctrl while dragging does the opposite (Paint and Erase, Add and Subtract). Keys 1 to 4.'),not_painted),
            hide(hou.FloatParmTemplate('mask_brush_radius','Brush Radius',1,default_value=(2.0,),min=0.01,max=100000,help='The radius of the brush in scene units ([ and ] or Shift + wheel while painting).'),not_painted),
            hide(hou.FloatParmTemplate('mask_brush_strength','Brush Strength',1,default_value=(1.0,),min=0,max=1,help='How strongly one pass of the brush acts: 1 reaches the Brush Value in one pass, 0.2 needs several (- and = or Ctrl + wheel while painting).'),not_painted),
            hide(hou.FloatParmTemplate('mask_brush_feather','Brush Feather',1,default_value=(0.5,),min=0,max=1,help='How soft the edge of the brush is. 0 is a hard disc; 1 fades from the very middle to the rim. In between the brush is at full strength inside radius x (1 - Feather) and fades out to the rim (the white inner ring in the viewport). , and . or Ctrl + Shift + wheel while painting.'),not_painted),
            *((hide(menu('mask_brush_op_shift','Shift Operation',OPS_ITEMS+('Opposite',),default_value=4,help='What the brush does while Shift is held (default Smooth). Opposite flips Paint and Erase, Add and Subtract.'),not_painted),
               hide(menu('mask_brush_op_ctrl','Ctrl Operation',OPS_ITEMS+('Opposite',),default_value=11,help='What the brush does while Ctrl is held (default Opposite: Paint becomes Erase, Add becomes Subtract). Pick Sample Foreground to read a value off the mask, or Paint Background.'),not_painted),
               hide(hou.FloatParmTemplate('mask_brush_bg','Background Value',1,default_value=(0.0,),min=0,max=1,help='The second brush value (default 0): painted by Paint Background, sampled by Sample Background, swapped with the Foreground by X while painting.'),not_painted),
               hide(hou.ToggleParmTemplate('mask_sym_x','Symmetry X',default_value=False,help='Repeat every dab mirrored across the plane X = Symmetry Center X.'),not_painted),
               hide(hou.ToggleParmTemplate('mask_sym_z','Symmetry Z',default_value=False,help='Repeat every dab mirrored across the plane Z = Symmetry Center Z (switch both on for four-way symmetry).'),not_painted),
               hide(hou.FloatParmTemplate('mask_sym_center','Symmetry Center',2,default_value=(0.0,0.0),min=-1000,max=1000,help='The X and Z of the mirror planes, in the space the points are generated in.'),'{ mask_source != 4 } { mask_sym_x == 0 mask_sym_z == 0 }'),
               pbutton('mask_paint_fill','Fill Mask',"kwargs['node'].hdaModule().maskpaint_fill(kwargs['node'])",'Forget the paint and make the mask the Foreground value everywhere (undoable): fill with 1 to start from a full scatter, then Erase what you do not want.',False)) if MASKFULL else ()),
            hide(hou.FloatParmTemplate('mask_brush_value','Foreground Value' if MASKFULL else 'Brush Value',1,default_value=(1.0,),min=0,max=1,help='The mask value the Paint brush paints (0 to 1): paint 0.5 for a thinner scatter, 1 for the full one. Add and Subtract change the mask by this much. Keys 9 and 0.'),not_painted),
            hide(menu('mask_brush_curve','Feather Curve',('Linear','Smooth','Gaussian'),default_value=1,help='The shape of the fall-off across the feather zone (F while painting). Smooth is a smooth-step; Gaussian is a bell that still reaches 0 at the rim.'),not_painted),
            hide(hou.FloatParmTemplate('mask_paint_base','Unpainted Value',1,default_value=(0.0,),min=0,max=1,help='The mask where nothing is painted. 0: the scatter is empty until you paint it in. 1: the scatter is full everywhere and you paint it away (Erase) - for example a path through a forest.'),not_shared),
            hide(hou.FloatParmTemplate('mask_paint_blur','Map Feather',1,default_value=(0.0,),min=0,max=1000,help='Blurs the whole painted map by this many scene units (a Gaussian). Soft edges everywhere, whatever the brush: the quickest way to turn a rough painting into a gentle gradient.'),not_shared),
            hide(hou.IntParmTemplate('mask_paint_res','Map Resolution',1,default_value=(512,),min=16,max=2048,help='The painted map is a grid of at most this many cells along its longer side (it covers the painted area only): the finer, the sharper the edges of the paint and the slower a cook with a lot of paint.'),not_shared),
            hide(hou.ToggleParmTemplate('mask_paint_live','Live Update',default_value=True,help='Update the scatter while the stroke is still going on (about ten times a second). Switch it off for a heavy scatter: the stroke is then applied when you release the mouse.'+(' The full operations (Smooth, Multiply, Maximum, Minimum) are always applied when you release the mouse.' if MASKFULL else '')),not_painted),
            hide(hou.ToggleParmTemplate('mask_paint_show','Show Mask While Painting',default_value=True,help='While the brush is active, show the mask on the scattering surface (Mask > Visualize) and switch it off again when you finish. Does nothing when Visualize is already on.'),not_painted),
            hide(hou.StringParmTemplate('mask_paint_prim','Paint Surface',1,default_value=('',),tags=tags,help='The surface the brush paints on: a prim in the Scene Stream (first input). Empty: the surface of the Distribution Mode (Surface Prim, the Paint Target, the Biome terrain), or a flat ground plane at Y 0 for the other modes. The mask itself is a map over X and Z, so it also works for modes without a surface.'),not_shared),
            mask_paint_data,
            hou.FloatParmTemplate('mask_gamma','Gamma',1,default_value=(1.0,),min=0.1,max=10,help='Bends the weight after Low / High: above 1 lifts the middle values (more points at partial weight), below 1 lowers them. 1 leaves the weight alone.'),
            hou.ToggleParmTemplate('mask_curve_on','Use Remap Curve',default_value=False,help='Shape the weight with the Remap Curve below (after Gamma). Off: the weight is left as it is.'),
            hide(hou.RampParmTemplate('mask_curve','Remap Curve',hou.rampParmType.Float,default_value=2,default_basis=hou.rampBasis.Linear,help='A curve for the weight: the horizontal axis is the weight going in (0 to 1), the vertical the weight coming out. Pull it down to thin the scatter in the middle, make it a plateau for a hard threshold, flip it to invert.'),'{ mask_curve_on == 0 }'),
            hou.FloatParmTemplate('mask_outrange','Output Range',2,default_value=(0.0,1.0),min=0,max=1,help='The final weight is squeezed into this range: the first number is the weight where the mask is 0, the second where it is 1. 0.2 to 0.8 keeps a thin scatter everywhere and never a full one; 1 to 0 flips the mask.'))+hparms
    return hou.FolderParmTemplate('mask','Mask',folder_type=hou.folderType.Simple,parm_templates=(
        menu('mask_source','Mask Source',('None','Noise','Image','Mesh Primvar')+(('Painted',) if MASKPAINT else ())+(('Houdini Paint',) if HPAINT else ())+(('Upstream Mask',) if MASKSTAGE else ()),help='Where the 0 to 1 mask value of each point comes from. Upstream Mask: a mask saved by an Arraytron node above this one (its Save Mask switch). None: no mask (the points are exactly as generated). Noise: procedural fractal noise of the point position. Image: an image file, projected from above or the front, or through a mesh\'s UVs. Mesh Primvar: a float primvar painted on a mesh (for example a vertex-colour or opacity map). The value is read at the point\'s position in the space the points are generated in (before the Bounds Transform).'+(' Painted: a mask you paint yourself with a viewport brush (the Paint Mask button); the scatter follows the brush live. Feather, strength and value shape the brush; Map Feather blurs the finished paint.' if MASKPAINT else '')),
        menu('mask_effect','Mask Effect',('Density','Scale','Density + Scale')+(('None (shape only)',) if FIELDMASK else ()),help='Density: a point survives with a probability equal to the mask weight (weight 1 always, 0 never). Each point has its own fixed random number keyed on its id, so raising the weight only ever adds points and the survivors keep their ids. Scale: every point stays and is scaled between Min Scale (weight 0) and 1 (weight 1). Density + Scale does both.'),
        hou.ToggleParmTemplate('mask_invert','Invert',default_value=False,help='Use 1 - mask.'),
        hou.FloatParmTemplate('mask_low','Low',1,default_value=(0.0,),min=0,max=1,help='Mask values at or below Low give weight 0. Together with High this is the contrast control: raise Low and lower High to make the mask harder-edged.'),
        hou.FloatParmTemplate('mask_high','High',1,default_value=(1.0,),min=0,max=1,help='Mask values at or above High give weight 1; in between the weight rises linearly.'),
        hide(hou.FloatParmTemplate('mask_minscale','Min Scale',1,default_value=(0.2,),min=0,max=1,help='Scale at weight 0 (Scale effects only). Multiplies the instance scale after Randomize and the Prototype Bank scale.'),'{ mask_effect == 0 }'),
        hou.IntParmTemplate('mask_seed','Mask Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the noise and of the per-point random numbers of the Density effect.'),
        *((hide(menu('mask_noise_type','Noise Type',('Perlin','Simplex','Random (per point)','Curl (flowing)','Value (smooth)','Alligator (irregular cells)','Worley / Cellular','Voronoi (cell borders)','Ridged Multifractal','Billow (puffy)','Turbulence','FBM (multiscale)','Domain Warp','Flow (evolving)','Periodic (tiling)'),default_value=4,help='Which noise makes the mask. Value is the original mask noise. Perlin, Simplex: smooth gradient noise. Random: every point gets its own random number (keyed on its id). Curl: the size of a swirling field. Alligator: thin irregular veins. Worley: cells, bright in the middle. Voronoi: bright cell borders (fractures). Ridged: sharp crests. Billow: rounded puffy shapes. Turbulence: layered chaotic patterns. FBM: multiscale variation. Domain Warp: twisted swirls. Flow: Noise Offset X turns the pattern. Periodic: repeats every Period. The noise settings below (Frequency, Octaves, Roughness, Contrast, Offset, Seed) work for all of them.'),'{ mask_source != 1 }'),
          hide(hou.FloatParmTemplate('mask_noise_period','Period',1,default_value=(4.0,),min=0.1,max=1000,help='Periodic only: the distance after which the pattern repeats (rounded to a whole number of noise cells, Period x Frequency).'),'{ mask_source != 1 } { mask_noise_type != 14 }')) if MASKNOISE else ()),
        hide(hou.FloatParmTemplate('mask_noise_freq','Noise Frequency',1,default_value=(1.0,),min=0.001,max=100,min_is_strict=True,help='Noise features per scene unit.'),'{ mask_source != 1 }'),
        hide(hou.FloatParmTemplate('mask_noise_offset','Noise Offset',3,default_value=(0,0,0),min=-100,max=100,help='Slides the noise through space (in noise units, after Frequency).'),'{ mask_source != 1 }'),
        hide(hou.IntParmTemplate('mask_noise_octaves','Octaves',1,default_value=(3,),min=1,max=6,min_is_strict=True,max_is_strict=True,help='Layers of noise, each twice as fine as the one before.'),'{ mask_source != 1 }'),
        hide(hou.FloatParmTemplate('mask_noise_rough','Roughness',1,default_value=(0.5,),min=0,max=1,help='How strong each finer layer is compared with the one before.'),'{ mask_source != 1 }'),
        hide(hou.FloatParmTemplate('mask_noise_contrast','Contrast',1,default_value=(2.5,),min=0.1,max=10,help='Fractal noise clusters around 0.5; Contrast stretches it around 0.5 to use the whole 0 to 1 range before Low / High.'),'{ mask_source != 1 }'),
        hide(hou.StringParmTemplate('mask_image','Image',1,default_value=('',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.png,*.jpg,*.jpeg,*.tif,*.tiff,*.exr,*.tx,*.hdr','filechooser_mode':'read'},help='Image file read with OpenImageIO. Pixel values are used as stored (no colour transform): a black to white 8-bit map gives 0 to 1.'),'{ mask_source != 2 }'),
        hide(menu('mask_channel','Channel',('Luminance','Red','Green','Blue','Alpha'),help='Which channel becomes the mask.'),'{ mask_source != 2 }'),
        hide(menu('mask_proj','Projection',('Top (XZ)','Front (XY)','Mesh UV'),help='Top: the image is laid over the XZ plane seen from above (X to the right, the image top is -Z). Front: laid over XY (the image top is +Y). Mesh UV: the image is read through the UV (st primvar) of the Mask Prim mesh, found by looking down from above at each point.'),'{ mask_source != 2 }'),
        hide(hou.FloatParmTemplate('mask_center','Image Center',2,default_value=(0,0),min=-100,max=100,help='Center of the projected image: (X, Z) for Top, (X, Y) for Front, in the space the points are generated in.'),'{ mask_source != 2 } { mask_proj == 2 }'),
        hide(hou.FloatParmTemplate('mask_size','Image Size',2,default_value=(10,10),min=0.001,max=1000,min_is_strict=True,help='Width and depth (Top) or height (Front) the image covers.'),'{ mask_source != 2 } { mask_proj == 2 }'),
        hide(menu('mask_outside','Outside The Image',('Black (0)','Repeat','Clamp'),help='What is read beyond the image edge (or beyond the UV 0 to 1 square).'),'{ mask_source != 2 }'),
        hide(hou.StringParmTemplate('mask_uvname','UV Primvar',1,default_value=('st',),help='Name of the UV primvar of the Mask Prim mesh (two floats).'),'{ mask_source != 2 } { mask_proj != 2 }'),
        hide(hou.StringParmTemplate('mask_prim','Mask Prim',1,default_value=('/World/Terrain',),tags=tags,help='The mesh (or a prim whose subtree holds meshes) the primvar or UVs are read from, at its world transform. Each point is looked up by looking down from +Y onto the triangles; the highest triangle wins. Points outside every triangle get the outside value.'),on_mesh),
        hide(hou.StringParmTemplate('mask_primvar','Primvar',1,default_value=('mask',),help='Name of a float primvar of the Mask Prim meshes (vertex, faceVarying, uniform or constant interpolation), e.g. mask, displayOpacity.'),'{ mask_source != 3 }'),
        hide(hou.FloatParmTemplate('mask_mesh_outside','Outside The Mesh',1,default_value=(0.0,),min=0,max=1,help='Mask value for points that are not above any triangle of the Mask Prim.'),'{ mask_source != 3 }'),
        info)+extra+export_parms+stage_parms+fade_parms)

def cluster_folder():
    """Cluster (v0.8.0): groups of instances around centres scattered over a surface."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    info=hou.StringParmTemplate('cluster_info','Clusters',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many clusters and instances come out.')
    info.setDefaultExpression(('hou.pwd().hdaModule().cluster_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    area=hou.FloatParmTemplate('cluster_area','Ground Size',2,default_value=(10.0,10.0),min=0.01,max=10000,help='Width and depth (X, Z) of the flat ground at Y = 0, centred on the origin, that the clusters are spread over. Used when the Cluster Surface is empty.')
    area.setConditional(hou.parmCondType.HideWhen,'{ cluster_prim != "" }')
    return hou.FolderParmTemplate('cluster','Cluster',folder_type=hou.folderType.Simple,parm_templates=(
        hou.StringParmTemplate('cluster_prim','Cluster Surface',1,default_value=('/World/Terrain',),tags=tags,help='The surface to scatter the clusters over: a prim in the Scene Stream (a mesh or basic shape, or any prim whose subtree holds some), at its world transform. Leave it EMPTY for a flat ground rectangle (Ground Size).'),
        area,
        hou.IntParmTemplate('cluster_count','Cluster Count',1,default_value=(8,),min=1,max=500,min_is_strict=True,help='Number of clusters. Cluster c depends only on its own number and the seed, so raising the count adds clusters and never moves the earlier ones.'),
        hou.IntParmTemplate('cluster_per','Instances Per Cluster',1,default_value=(20,),min=1,max=999,min_is_strict=True,help='Average number of instances in a cluster (at most 999; the total is at most 20000).'),
        hou.FloatParmTemplate('cluster_radius','Cluster Radius',1,default_value=(1.0,),min=0.01,max=1000,help='Radius of a cluster, in scene units.'),
        hou.FloatParmTemplate('cluster_falloff','Cluster Falloff',1,default_value=(0.5,),min=0,max=1,help='0 spreads the instances evenly over the disc, 1 packs them towards the centre.'),
        hou.FloatParmTemplate('cluster_jitter','Cluster Jitter',1,default_value=(0.3,),min=0,max=1,help='Random variation of every cluster\'s size and of its number of instances, as a fraction (0.3 = +/- 30%).'),
        hou.IntParmTemplate('cluster_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the cluster centres and of the placement inside the clusters.'),
        menu('cluster_normal','Normal',('Face','Smooth'),default_value=1,help='Face: the flat normal of the triangle. Smooth: the area-weighted vertex normals blended across the triangle.'),
        hou.FloatParmTemplate('cluster_align','Align to Normal',1,default_value=(1.0,),min=0,max=1,help='0 keeps every instance upright, 1 tilts its up axis (+Y) fully onto the surface normal. Applied after Instance Transform and Randomize.'),
        hou.FloatParmTemplate('cluster_offset','Offset',1,default_value=(0.0,),min=-10,max=10,help='Moves every instance along its normal, in scene units.'),
        info))

def optimize_folder():
    """Optimize (v0.9.0): camera-aware culling, density and LOD (Python LOP camera_optimize) and the extended primvars."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('cam_info','Camera',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. What the camera section did at the current frame.')
    info.setDefaultExpression(('hou.pwd().hdaModule().camera_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    frame=hou.FloatParmTemplate('cam_frame','Frame',1,default_value=(1,),help='Internal: the current frame, which makes the node depend on time while Camera is on.');frame.setDefaultExpression(('$FF',));frame.setDefaultExpressionLanguage((hou.scriptLanguage.Hscript,));frame.hide(True)
    off='{ cam_on == 0 }'
    fold=hou.FolderParmTemplate('optimize','Optimize',folder_type=hou.folderType.Simple,parm_templates=(
        hou.ToggleParmTemplate('cam_on','Camera Optimisation',default_value=False,help='Hide or simplify instances by their distance to a camera. Nothing is deleted: instances are hidden through the PointInstancer\'s invisibleIds and level of detail switches protoIndices to the LOD prototypes, so turning this off brings everything back. The camera is read at the current frame (animated cameras work).'),
        hide(hou.StringParmTemplate('cam_prim','Camera Prim',1,default_value=('/cameras/camera1',),tags=tags,help='A USD camera in the stream: wire a Camera LOP into the first input (before Arraytron) and pick it.'),off),
        hide(hou.ToggleParmTemplate('cam_frustum','Frustum Culling',default_value=False,help='Hide instances that lie completely outside the camera\'s view (their bounding sphere is tested against the field of view and the clipping range). The camera aperture decides the aspect ratio, not the render resolution.'),off),
        hide(hou.FloatParmTemplate('cam_margin','Frustum Margin',1,default_value=(0.1,),min=0,max=2,help='Widens the field of view by this fraction before culling, so instances just outside the frame stay (shadows, motion, camera moves).'),'{ cam_on == 0 } { cam_frustum == 0 }'),
        hide(menu('cam_behind','Behind Camera',('Keep All','Reduce','Hide'),help='What happens to instances behind the camera plane. Reduce keeps only the fraction below; Hide hides them all.'),off),
        hide(hou.FloatParmTemplate('cam_behind_keep','Behind Keep',1,default_value=(0.25,),min=0,max=1,help='Fraction of the instances behind the camera that stay visible (Reduce).'),'{ cam_on == 0 } { cam_behind != 1 }'),
        hide(hou.ToggleParmTemplate('cam_distcull','Distance Culling',default_value=False,help='Hide instances farther than the Max Distance.'),off),
        hide(hou.FloatParmTemplate('cam_maxdist','Max Distance',1,default_value=(100.0,),min=0,max=100000,help='Instances whose bounding sphere starts farther than this from the camera are hidden.'),'{ cam_on == 0 } { cam_distcull == 0 }'),
        hide(hou.ToggleParmTemplate('cam_densityon','Density By Distance',default_value=False,help='Thin the instances with distance: all of them up to Near Distance, falling to the Minimum fraction at Far Distance. Each instance has its own fixed random number keyed on its id, so a nearer camera only ever adds instances back.'),off),
        hide(hou.FloatParmTemplate('cam_dnear','Near Distance',1,default_value=(10.0,),min=0,max=100000,help='Full density up to this distance.'),'{ cam_on == 0 } { cam_densityon == 0 }'),
        hide(hou.FloatParmTemplate('cam_dfar','Far Distance',1,default_value=(60.0,),min=0,max=100000,help='Minimum density from this distance on.'),'{ cam_on == 0 } { cam_densityon == 0 }'),
        hide(hou.FloatParmTemplate('cam_dmin','Minimum Density',1,default_value=(0.1,),min=0,max=1,help='Fraction of instances kept at and beyond Far Distance.'),'{ cam_on == 0 } { cam_densityon == 0 }'),
        hide(hou.IntParmTemplate('cam_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the per-id random numbers used for Density By Distance and Behind Camera.'),off),
        hide(hou.ToggleParmTemplate('cam_lod','Level Of Detail',default_value=False,help='Switch instances to the LOD 1 / LOD 2 / Proxy prims of their Prototype Bank row by distance or screen size. A row without LOD prims keeps its prototype.'),off),
        hide(menu('lod_by','Switch By',('Distance','Screen Size'),help='Distance: the camera distance. Screen Size: the percentage of the image height covered by the instance\'s bounding sphere (the aperture ratio decides the height).'),'{ cam_on == 0 } { cam_lod == 0 }'),
        hide(hou.FloatParmTemplate('lod_d1','LOD 1 Distance',1,default_value=(20.0,),min=0,max=100000,help='From this distance on the LOD 1 prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 0 }'),
        hide(hou.FloatParmTemplate('lod_d2','LOD 2 Distance',1,default_value=(50.0,),min=0,max=100000,help='From this distance on the LOD 2 prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 0 }'),
        hide(hou.FloatParmTemplate('lod_d3','Proxy Distance',1,default_value=(100.0,),min=0,max=100000,help='From this distance on the Proxy prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 0 }'),
        hide(hou.FloatParmTemplate('lod_s1','LOD 1 Size (%)',1,default_value=(10.0,),min=0,max=1000,help='Below this screen size (percent of the image height) the LOD 1 prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 1 }'),
        hide(hou.FloatParmTemplate('lod_s2','LOD 2 Size (%)',1,default_value=(4.0,),min=0,max=1000,help='Below this screen size the LOD 2 prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 1 }'),
        hide(hou.FloatParmTemplate('lod_s3','Proxy Size (%)',1,default_value=(1.5,),min=0,max=1000,help='Below this screen size the Proxy prim is used.'),'{ cam_on == 0 } { cam_lod == 0 } { lod_by != 1 }'),
        info,frame,
        hou.ToggleParmTemplate('pv_id','Primvar: arraytron_id',default_value=False,help='Write primvars:arraytron_id, the stable id of every instance.'),
        hou.ToggleParmTemplate('pv_proto','Primvar: prototype_id',default_value=False,help='Write primvars:prototype_id, the Prototype Bank row of every instance.'),
        hou.ToggleParmTemplate('pv_random','Primvar: random',default_value=False,help='Write primvars:random, a stable random number in [0, 1) per instance (for colour or shader variation).'),
        hou.ToggleParmTemplate('pv_mask','Primvar: mask',default_value=False,help='Write primvars:mask, the Mask weight of every instance (1 without a mask).'),
        hou.ToggleParmTemplate('pv_density','Primvar: density',default_value=False,help='Write primvars:density, the Field Stack weight of every instance (1 without a stack).'),
        hou.ToggleParmTemplate('pv_cluster','Primvar: cluster',default_value=False,help='Write primvars:cluster, the cluster number of every instance (Cluster mode).'),
        *((hou.ToggleParmTemplate('pv_biome','Primvar: biome',default_value=False,help='Write primvars:biome, the row of the Biome table every instance belongs to (Biome mode), for shaders, filtering and the like.'),) if BIOME else ()),
        *((hou.ToggleParmTemplate('pv_srcid','Primvar: source_id',default_value=False,help='Write primvars:source_id, the id the instance had in the imported source (Imported Points; its own id attribute, or the point number when it had none), for AOVs and matte ids.'),
          hou.StringParmTemplate('pv_copy','Copy Attributes As Primvars',1,default_value=('',),help='Imported Points: names of the source attributes (separated by spaces) that are written as primvars, for example Cd age temperature. They are copied by name; vectors and floats are supported.')) if IMPORTED else ()),
        hide(hou.ToggleParmTemplate('pv_lod','Primvar: arraytron_lod',default_value=False,help='Write primvars:arraytron_lod, the level of detail every instance uses (0 hero, 1 LOD 1, 2 LOD 2, 3 proxy). Needs Camera Optimisation.'),off),
        hou.IntParmTemplate('pv_seed','Primvar Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of primvars:random.')))
    if LODGEN:
        gen=lambda template,cond='{ lodg_on == 0 }':hide(template,cond)
        fold.addParmTemplate(hou.ToggleParmTemplate('lodg_on','Generate LODs',default_value=False,help='Write reduced copies of every Prototype Bank row and use them as its LOD 1, LOD 2 and Proxy levels. A level that has a prim of its own in the bank keeps it. The hero prims are never changed. The levels are switched by distance or screen size in the LEVEL OF DETAIL section (Camera Optimisation and Level Of Detail on).'))
        fold.addParmTemplate(gen(hou.FloatParmTemplate('lodg_1','LOD 1 Triangles (%)',1,default_value=(50.0,),min=1,max=100,min_is_strict=True,help='Triangles kept for LOD 1, as a percentage of the hero (all meshes of the prototype are reduced by the same fraction).')))
        fold.addParmTemplate(gen(hou.FloatParmTemplate('lodg_2','LOD 2 Triangles (%)',1,default_value=(20.0,),min=1,max=100,min_is_strict=True,help='Triangles kept for LOD 2, as a percentage of the hero.')))
        fold.addParmTemplate(gen(hou.FloatParmTemplate('lodg_3','Proxy Triangles (%)',1,default_value=(5.0,),min=0.1,max=100,min_is_strict=True,help='Triangles kept for the Proxy, as a percentage of the hero (see Minimum Triangles).')))
        fold.addParmTemplate(gen(hou.IntParmTemplate('lodg_min','Minimum Triangles',1,default_value=(12,),min=4,max=100000,min_is_strict=True,help='No generated mesh gets fewer triangles than this (a mesh that already has fewer is copied as it is).')))
        info=hou.StringParmTemplate('lodg_info','Generated LODs',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='Read only. The triangle count of every prototype and of its generated levels (after the node has cooked).')
        info.setDefaultExpression(('hou.pwd().hdaModule().lodgen_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
        fold.addParmTemplate(info)
    return fold


def finish_folder():
    """Finish (v1.0.0): manual instance overrides, debug views and the USD export."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    def callback(template,code):
        template.setScriptCallback(code);template.setScriptCallbackLanguage(hou.scriptLanguage.Python);return template
    row=(
        hou.IntParmTemplate('ovr_id#','Instance Id',1,default_value=(0,),min=0,max=100000000,help='The id of the instance to edit (the stable id: primvars:arraytron_id, or the Id debug colours). A row whose id does not exist is ignored.'),
        hou.ToggleParmTemplate('ovr_delete#','Delete',default_value=False,help='Remove this instance. The other instances keep their ids.'),
        hide(hou.FloatParmTemplate('ovr_move#','Move',3,default_value=(0,0,0),min=-1000,max=1000,help='Offset added to the position, in the space the points are generated in (before the Bounds Transform).'),'{ ovr_delete# == 1 }'),
        hide(hou.FloatParmTemplate('ovr_rot#','Rotate (deg)',3,default_value=(0,0,0),min=-360,max=360,help='Extra rotation in the instance\'s own frame: degrees about X, then Y, then Z.'),'{ ovr_delete# == 1 }'),
        hide(hou.FloatParmTemplate('ovr_scale#','Scale',1,default_value=(1,),min=0.0001,max=1000,min_is_strict=True,help='Multiplies the instance scale.'),'{ ovr_delete# == 1 }'),
        hide(hou.IntParmTemplate('ovr_proto#','Prototype Row',1,default_value=(0,),min=0,max=1000,help='Switch the instance to the prototype of this Prototype Bank row number (0 keeps the one it has). The row must be enabled.'),'{ ovr_delete# == 1 }'))
    table=hou.FolderParmTemplate('overrides','Instance Overrides',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=row)
    info=hou.StringParmTemplate('ovr_info','Overrides',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. What the override rows did.')
    info.setDefaultExpression(('hou.pwd().hdaModule().override_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    clear=callback(hou.ButtonParmTemplate('ovr_clear','Clear Overrides',help='Remove every override row (undoable). The generated instances come back unchanged.'),"kwargs['node'].hdaModule().override_clear(kwargs['node'])")
    cinfo=hou.StringParmTemplate('cache_info','Stored On This Node',1,default_value=('',),tags={'editor':'1','editorlines':'3-6'},help='Read only. What this node stores or caches: the Physics Settle cache, the painted points, the override rows and the export file.')
    cinfo.setDefaultExpression(('hou.pwd().hdaModule().cache_overview(hou.pwd())',));cinfo.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));cinfo.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    export=callback(hou.ButtonParmTemplate('export_usd','Export USD',help='Write the final instances of this node (positions, orientations, scales, ids, prototype indices, hidden ids, primvars and the prototypes) to a self-contained USD file, for a cache, a hand-over or a reference. The debug guides are not exported.'),"n=kwargs['node']\npath,count=n.hdaModule().export_instances(n)\nprint('Arraytron: wrote %d instances to %s' % (count,path))")
    path=hou.StringParmTemplate('export_path','Export File',1,default_value=('$HIP/arraytron_export/$OS.usd',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.usd,*.usda,*.usdc','filechooser_mode':'write'},help='Where Export USD writes. $OS is the node name.')
    dbg=lambda name,label,default,help_:hide(hou.ToggleParmTemplate(name,label,default_value=default,help=help_),'{ dbg_on == 0 }')
    fold=hou.FolderParmTemplate('finish','Finish',folder_type=hou.folderType.Simple,parm_templates=(table,info,clear,
        *((menu('view_mode','Display',('Instances','Points Only')+(('Boxes','Spheres') if PROXYVIEW else ()),help='Instances: the normal result. Points Only: the instances are hidden in the stream and the points that scatter them are drawn as guide points (purpose guide, never rendered), so you see the layout without the models.'+(' Boxes / Spheres: the same, but every instance is drawn as a box (the bound of its prototype, turned and scaled like the instance) or as a sphere around it, coloured by prototype: a cheap proxy of the whole scatter.' if PROXYVIEW else '')+' The render shows nothing while this is on. Colour and size of the points come from the Debug options.'),) if VIEWMODE else ()),
        *((menu('viz_target','Visualize On',('Off','Scattering Surface','Instances','Both'),help='Show a value as colour (blue 0 to yellow 1) on dots over the scattering surface (Surface, Paint, Cluster and Area modes) and / or on the instances (a dot at every instance, or the colour of the Points Only / Boxes / Spheres display). Guide purpose: viewport only, never rendered.'),
          hide(menu('viz_what','Visualize',('Mask','Field Stack','Mask x Field Stack','Position Noise'),help='Mask: the weight of the Mask stage (its noise, image or primvar after Invert and Low / High). Field Stack: the combined weight of the rows. Mask x Field Stack: both. Position Noise: how far the Noise stage moved each instance (0 to its Amount); instances only.'),'{ viz_target == 0 }'),
          hide(menu('viz_style','Surface Style',('Vertex Colours','Dots','Both'),help='Vertex Colours: a copy of the scattering surface, cut into small triangles, with the value as a colour on every corner (like a projected colour map). Dots: coloured dots on the surface. Both.'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }'),
          hide(hou.IntParmTemplate('viz_res','Surface Resolution',1,default_value=(20000,),min=200,max=200000,help='Vertex Colours: how many small triangles the surface copy is cut into at most (the surface is split in fours until this is reached).'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }'),
          hide(hou.IntParmTemplate('viz_count','Surface Samples',1,default_value=(5000,),min=100,max=20000,help='Dots: how many dots are put on the scattering surface (up to 20000).'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 } { viz_style == 0 }'),
          hide(menu('viz_palette','Palette',('Blue to Yellow','Heat','Viridis','Magma','Rainbow','Grayscale','Red Yellow Green','Cool to Warm','Terrain','Custom Gradient'),help='The colours of the value, 0 first to 1 last. Custom Gradient uses the ramp below.'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }'),
          hide(hou.RampParmTemplate('viz_ramp','Custom Gradient',hou.rampParmType.Color,default_value=2,default_basis=hou.rampBasis.Linear,help='Your own gradient from value 0 (left) to 1 (right). Used when Palette is Custom Gradient.'),'{ viz_palette != 9 } '+'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }'),
          hide(hou.FloatParmTemplate('viz_range','Range',2,default_value=(0.0,1.0),min=0,max=1,help='Values at or below the first number get the first colour of the palette, values at or above the second the last colour; in between it is stretched. Narrow it to see small differences.'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }'),
          hide(hou.FloatParmTemplate('viz_opacity','Surface Opacity',1,default_value=(1.0,),min=0.05,max=1,help='How opaque the coloured surface copy is (Vertex Colours). Lower it to see the ground through it.'),'{ viz_target == 0 mask_viz == 0 noise_viz == 0 }')) if PROXYVIEW else ()),
        hou.ToggleParmTemplate('dbg_on','Debug Views',default_value=False,help='Show debug guides under the output prim (Debug). They are guide purpose: visible in the viewport, never rendered. Off by default.'),
        dbg('dbg_generated','Generated Points',True,'The points as the distribution generated them (white), before the Mask, Field Stack, Separation and Avoid Geometry.'),
        dbg('dbg_rejected','Rejected Points',True,'Generated points that are gone at the end: masked, thinned, separated or avoided (red).'),
        hide(menu('dbg_color','Colour Final Points By',('Off','Prototype','Id','Weight')+(('Biome',) if BIOME else ()),help='Colour the final instance points: by prototype index, by a colour per id, by weight (Mask x Field Stack: red 0 to green 1) or by biome (Biome mode: one colour per row of the table).'),('{ dbg_on == 0 view_mode == 0 viz_target == 0 mask_viz == 0 noise_viz == 0 }' if PROXYVIEW else '{ dbg_on == 0 view_mode == 0 }') if VIEWMODE else '{ dbg_on == 0 }'),
        dbg('dbg_axes','Axes',False,'The up (green) and forward (blue) axis of every instance.'),
        dbg('dbg_radius','Collision Radius',False,'The Separation sphere of every instance (a ring in the XZ plane).'),
        dbg('dbg_centres','Cluster Centres',False,'The cluster centres (Cluster mode).'),
        hide(hou.FloatParmTemplate('dbg_size','Debug Size',1,default_value=(0.05,),min=0.001,max=100,help='Size of the debug points and axes (and of the points in Points Only).'),('{ dbg_on == 0 view_mode == 0 viz_target == 0 mask_viz == 0 noise_viz == 0 }' if PROXYVIEW else '{ dbg_on == 0 view_mode == 0 }') if VIEWMODE else '{ dbg_on == 0 }'),
        path,export,cinfo))
    if PICK:fold.addParmTemplate(callback(hou.ButtonParmTemplate('ovr_pick','Pick Instance in Viewport',help='Click an instance in the viewport to create its override row (its stable id is filled in for you). Ctrl-click ticks Delete as well. The marker shows the instance under the mouse and the prompt its id. Esc or Enter finishes. The instances come from the node output, so hidden or deleted ones cannot be picked.'),"kwargs['node'].hdaModule().pick_start(kwargs['node'])"))
    if EDITMODE:
        ids=hou.StringParmTemplate('edit_ids','Selected Instance Ids',1,default_value=('',),help='The ids of the selected instances (kept by the Edit tool).');ids.hide(True)
        data=hou.StringParmTemplate('edit_data','Edits',1,default_value=('',),tags={'editor':'1','editorlines':'4-12'},help='The edits, one line per instance: id, move x y z, rotation quaternion x y z w, scale x y z, on (0 = deleted). Written by the Edit tool.');data.hide(True)
        einfo=hou.StringParmTemplate('edit_info','Edits',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many instances are selected, edited and deleted.')
        einfo.setDefaultExpression(('hou.pwd().hdaModule().edit_info(hou.pwd())',));einfo.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));einfo.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
        b=lambda name,label,call,help_:callback(hou.ButtonParmTemplate(name,label,help=help_),"kwargs['node'].hdaModule().%s(kwargs['node'])"%call)
        go=b('edit_go','Edit Instances','edit_start','Enter the viewport Edit tool, like the Edit mode of Arraytron Stamp: click an instance to select it (Shift adds or removes), drag a box to select many, then move, rotate or scale the selection with the handle (the instances follow live); Del deletes it. Esc or Enter finishes.')
        for t in (ids,data,einfo,go,hou.ToggleParmTemplate('edit_on','Apply Edits',default_value=True,help='Use the edits. Off shows the instances as generated (the edits are kept).'),
                  hou.ToggleParmTemplate('edit_live','Live While Dragging',default_value=True,help='The instances follow the handle while you drag (the node cooks while you drag). Off: only the boxes follow and the instances move when you release.'),
                  b('edit_all','Select All','edit_select_all','Select every instance.'),b('edit_none','Select None','edit_select_none','Clear the selection.'),b('edit_invert','Invert Selection','edit_select_invert','Select the instances that are not selected.'),
                  b('edit_delete','Delete Selected','edit_delete_selected','Delete the selected instances (undoable).'),b('edit_reset','Reset Selected','edit_reset_selected','The selected instances come back as generated (undoable).'),
                  b('edit_restore','Restore Deleted','edit_restore_deleted','Bring every deleted instance back (their moves are kept).'),b('edit_clear','Reset All Edits','edit_clear','Remove every edit (undoable).')):fold.addParmTemplate(t)
    return fold

def imported_folder():
    """Imported Points (v1.5.0): scatter on points from a SOP (an FX simulation, a scatter ...) or on a USD Points / PointInstancer prim."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('imp_info','Imported Points',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many points the source has, how many are used and where the ids come from.')
    info.setDefaultExpression(('hou.pwd().hdaModule().imported_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    frame=hou.FloatParmTemplate('imp_frame','Frame',1,default_value=(1,),help='Internal: the current frame, so the node follows the source over time.');frame.setDefaultExpression(('$FF',));frame.setDefaultExpressionLanguage((hou.scriptLanguage.Hscript,));frame.hide(True)
    sop=hou.StringParmTemplate('imp_sop','Source SOP',1,default_value=('',),string_type=hou.stringParmType.NodeReference,tags={'opfilter':'!!SOP!!','oprelative':'.'},help='The SOP node whose points are used, for example the output of a POP / Vellum / FLIP simulation or any point cloud: /obj/sim/OUT_POINTS. The points are used as they are stored (no object transform is applied). The source is cooked at the current frame, so an animated simulation drives the instances.')
    return hou.FolderParmTemplate('imported','Imported Points',folder_type=hou.folderType.Simple,parm_templates=(
        menu('imp_source','Source',('SOP Node','USD Prim'),help='Where the points come from. SOP Node: any SOP in the scene. USD Prim: a Points or PointInstancer prim of the Scene Stream (first input), for example an FX cache imported as USD; it is read at the current frame in world space.'),
        hide(sop,'{ imp_source != 0 }'),
        hide(hou.StringParmTemplate('imp_prim','Source Prim',1,default_value=('/World/Sim',),tags=tags,help='A UsdGeomPoints or UsdGeomPointInstancer prim in the Scene Stream. Points: points, widths (pscale = width / 2), ids, velocities, normals. PointInstancer: positions, orientations, scales, ids, velocities. Its primvars with one value per point become point attributes of the same name.'),'{ imp_source != 1 }'),
        hide(hou.FloatParmTemplate('imp_offset','Time Offset',1,default_value=(0.0,),min=-100000,max=100000,help='Frames added to the current frame when the USD prim is read (to start the source later or earlier).'),'{ imp_source != 1 }'),
        hou.FloatParmTemplate('imp_percent','Use Percent Of Points',1,default_value=(100.0,),min=0,max=100,help='Use only this percentage of the source points. Every point has its own fixed random number keyed on its id, so a higher percentage only ever adds points and the others keep their prototype and look.'),
        hou.IntParmTemplate('imp_seed','Percent Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the per-id numbers of Use Percent Of Points.'),
        menu('imp_idmode','Instance Ids',('From Source Attribute','Point Number'),help='From Source Attribute: the integer attribute named below (a simulation keeps it for a point over time, so the instance keeps its prototype, random variation and overrides from frame to frame). It must be unique, otherwise the point number is used and a warning says so. Point Number: the order of the points (changes when the source count changes).'),
        hide(hou.StringParmTemplate('imp_idattr','Id Attribute',1,default_value=('id',),help='Name of the integer point attribute that holds the id (id for a POP simulation, for example).'),'{ imp_idmode != 0 }'),
        menu('imp_scale','Scale',('Off','From Attribute'),help='Off: the scale of the source is ignored (the Variation tab scale applies). From Attribute: the instance scale is multiplied by the attribute below times the multiplier.'),
        hide(hou.StringParmTemplate('imp_scale_attr','Scale Attribute',1,default_value=('pscale',),help='A float attribute (pscale, a radius) or a vector attribute (scale).'),'{ imp_scale == 0 }'),
        hou.FloatParmTemplate('imp_scale_mult','Scale Multiplier',1,default_value=(1.0,),min=0.0001,max=10000,help='Multiplies the source scale (or, with Scale Off, every instance). Applied on top of Look > Randomize.'),
        menu('imp_orient','Orientation',('Upright','From Orient Attribute','Along Velocity','From Normal'),help='Upright: no tilt. From Orient Attribute: the source quaternion. Along Velocity: the instance +Z follows the velocity (a point that is not moving stays upright). From Normal: the instance +Y follows the normal. Look > Randomize still turns the instance in its own frame.'),
        hide(hou.StringParmTemplate('imp_orient_attr','Orient Attribute',1,default_value=('orient',),help='A 4-float quaternion attribute (x, y, z, w).'),'{ imp_orient != 1 }'),
        hide(hou.StringParmTemplate('imp_vel_attr','Velocity Attribute',1,default_value=('v',),help='A vector attribute (v for a simulation).'),'{ imp_orient != 2 }'),
        hide(hou.StringParmTemplate('imp_normal_attr','Normal Attribute',1,default_value=('N',),help='A vector attribute.'),'{ imp_orient != 3 }'),
        hou.StringParmTemplate('imp_copy','Copy Attributes',1,default_value=('',),help='Names of source attributes (separated by spaces) to keep on the instance points, for example Cd age. Tick Primvar: ... in the Optimize tab or use Copy Attributes As Primvars to write them as primvars (AOVs).'),
        info,frame))

def blast_folder():
    """Blast (v1.33.0): an overall selection of instances, with Invert, that is deleted or transformed all together."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def callback(template,code):
        template.setScriptCallback(code);template.setScriptCallbackLanguage(hou.scriptLanguage.Python);return template
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('blast_info','Blast',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many instances the selection holds and what was done to them.')
    info.setDefaultExpression(('hou.pwd().hdaModule().blast_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    off='{ blast_on == 0 }';tr='{ blast_on == 0 } { blast_action != 1 }'
    return hou.FolderParmTemplate('blast','Blast',folder_type=hou.folderType.Simple,parm_templates=(
        hou.ToggleParmTemplate('blast_on','Blast',default_value=False,help='Off: every instance is kept as it is. On: the instances the selection below picks are deleted, or moved, rotated and scaled all together. It runs after the scatter is finished (Mask, Field Stack, Falloff, Variation, prototypes, Separation, Physics) and before the Override Database, on the instances that are really there; the ids never change.'),
        hide(menu('blast_select','Select By',BLAST_SELECT_LABELS,help='Id Pattern: the ids you type (7, 10-20, 0-100:5 for every fifth, * for all). Random: a fraction of all instances, the same ones every time (keyed on the id). Region: the instances inside a shape (sphere, box, triangle, hexagon, polygon with your own number of sides, star, metaballs). Prototype: the instances of one Prototype Bank row. Custom: pick them by hand with the native Houdini selection tools (box, lasso, brush, laser).'),off),
        hide(hou.StringParmTemplate('blast_ids','Ids',1,default_value=('0-9',),help='Instance ids separated by spaces: 7, 10-20, 0-100:5 (every fifth of 0 to 100), * (all). The ids are the stable numbers the instancer uses (see the Scattered counter and the Geometry Spreadsheet).'),'{ blast_on == 0 } { blast_select != 0 }'),
        hide(hou.FloatParmTemplate('blast_random','Percent',1,default_value=(20.0,),min=0,max=100,help='The share of all instances that are selected, in percent. The same instances are selected every cook and when more instances are added the earlier ones keep their choice.'),'{ blast_on == 0 } { blast_select != 1 }'),
        hide(hou.IntParmTemplate('blast_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Changes which instances the random selection picks.'),'{ blast_on == 0 } { blast_select != 1 }'),
        hide(menu('blast_shape','Region',BLAST_REGION_LABELS,help='The shape that selects the instances inside it (in the space the instances are generated in, before the Bounds Transform). Sphere and Box; Triangle, Hexagon and Polygon (a regular polygon with as many Sides as you like) and Star (Points tips) are flat shapes in the XZ plane that stand Height tall; Metaballs is a blob of several balls that melt into each other.'),'{ blast_on == 0 } { blast_select != 2 }'),
        hide(hou.FloatParmTemplate('blast_center','Center',3,default_value=(0,0,0),min=-1000,max=1000,help='The centre of the region.'),'{ blast_on == 0 } { blast_select != 2 }'),
        hide(hou.FloatParmTemplate('blast_radius','Radius',1,default_value=(3.0,),min=0,max=100000,help='Sphere: its radius. Triangle, Hexagon, Polygon and Star: the distance from the centre to the corners (the outer tips of the star). Metaballs: the radius of the balls.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape == 1 }'),
        hide(hou.FloatParmTemplate('blast_size','Size',3,default_value=(4.0,4.0,4.0),min=0,max=100000,help='The width, height and depth of the box.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 1 }'),
        hide(hou.FloatParmTemplate('blast_rotate','Rotate',1,default_value=(0.0,),min=-360,max=360,help='Turns the Box, Triangle, Hexagon, Polygon or Star about the vertical axis, in degrees (the first corner points along +X at 0).'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape == 0 } { blast_shape == 6 }'),
        hide(hou.FloatParmTemplate('blast_height','Height',1,default_value=(100.0,),min=0,max=100000,help='How tall the flat shapes stand (centred on the Center), so they select a column of instances. The default is tall enough for any scatter.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape < 2 } { blast_shape == 6 }'),
        hide(hou.IntParmTemplate('blast_sides','Sides',1,default_value=(5,),min=3,max=64,help='The number of corners of the Polygon: 3 is a triangle, 4 a square, 6 a hexagon ...'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 4 }'),
        hide(hou.IntParmTemplate('blast_points','Points',1,default_value=(5,),min=3,max=64,help='The number of tips of the Star.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 5 }'),
        hide(hou.FloatParmTemplate('blast_inner','Inner Radius',1,default_value=(0.45,),min=0.01,max=1,help='How deep the star is cut between its tips: the inner corners are this fraction of the Radius from the centre (1 is a plain polygon with twice the corners).'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 5 }'),
        hide(hou.IntParmTemplate('blast_blobs','Blobs',1,default_value=(5,),min=1,max=64,help='The number of metaballs: the first sits on the Center, the others are scattered around it.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 6 }'),
        hide(hou.FloatParmTemplate('blast_spread','Spread',1,default_value=(2.5,),min=0,max=100000,help='How far from the Center the other balls can be.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 6 }'),
        hide(hou.FloatParmTemplate('blast_threshold','Threshold',1,default_value=(0.3,),min=0.01,max=1,help='Where the surface of the blob is in the field of the balls: lower makes the blob fatter and joins balls that are further apart, higher shrinks it towards the balls.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 6 }'),
        hide(hou.IntParmTemplate('blast_blobseed','Blob Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Changes where the balls are.'),'{ blast_on == 0 } { blast_select != 2 } { blast_shape != 6 }'),
        hide(hou.IntParmTemplate('blast_proto','Prototype Row',1,default_value=(1,),min=1,max=1000,help='The number of the Prototype Bank row whose instances are selected (the same number as the Override Database uses).'),'{ blast_on == 0 } { blast_select != 3 }'),
        callback(hide(hou.ButtonParmTemplate('blast_pick_go','Select In Houdini',help="Select instances by hand with Houdini's own selection tools. A helper geometry (one point per instance) is shown and Houdini's point selection starts: the Box, Lasso, Brush and Laser tools of the select toolbar with all their modifiers (Shift adds, Ctrl removes ...). Press Enter to finish (Esc cancels): the selected instances join the list by the Operation menu. The list is kept as ids in Selected Ids."),'{ blast_on == 0 } { blast_select != 4 }'),"kwargs['node'].hdaModule().blast_pick_start(kwargs['node'])"),
        hide(menu('blast_pick_op','Operation',BLAST_OP_LABELS,help='How the next Select In Houdini joins the list: Replace (the new selection replaces the old one), Add, Remove or Toggle.'),'{ blast_on == 0 } { blast_select != 4 }'),
        hide(hou.StringParmTemplate('blast_picked','Selected Ids',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='The ids picked in the viewport, as a pattern (3 7-10 15). You can edit it by hand too: the same patterns as Id Pattern.'),'{ blast_on == 0 } { blast_select != 4 }'),
        callback(hide(hou.ButtonParmTemplate('blast_pick_all','Select All',help='Select every instance.'),'{ blast_on == 0 } { blast_select != 4 }'),"kwargs['node'].hdaModule().blast_pick_all(kwargs['node'])"),
        callback(hide(hou.ButtonParmTemplate('blast_pick_clear','Clear Selection',help='Empty the selection.'),'{ blast_on == 0 } { blast_select != 4 }'),"kwargs['node'].hdaModule().blast_pick_clear(kwargs['node'])"),
        hide(hou.ToggleParmTemplate('blast_invert','Invert Selection',default_value=False,help='Act on every instance that is NOT selected instead.'),off),
        hide(menu('blast_action','Action',BLAST_ACTION_LABELS,help='Delete: the selected instances are removed. Transform: the selected instances are moved, rotated and scaled all together, as one group.'),off),
        hide(hou.FloatParmTemplate('blast_move','Move',3,default_value=(0,0,0),min=-1000,max=1000,help='Moves every selected instance by this amount (after the rotation and the scale), in the space the instances are generated in.'),tr),
        hide(hou.FloatParmTemplate('blast_rot','Rotate',3,default_value=(0,0,0),min=-360,max=360,help='Rotation in degrees about X, then Y, then Z (fixed axes) of the selection about its Pivot; every instance also turns by it.'),tr),
        hide(hou.FloatParmTemplate('blast_scale','Scale',1,default_value=(1.0,),min=0,max=1000,help='Uniform scale about the Pivot: the instances grow or shrink and the spaces between them with them.'),tr),
        hide(menu('blast_pivot','Pivot',BLAST_PIVOT_LABELS,help='Selection Center: the centre of the selected instances, so the group turns and grows as one body. Each Instance: every instance turns and scales about its own position (the Move is still shared). World Origin: about the origin of the generated space. Custom: about the position below.'),tr),
        hide(hou.FloatParmTemplate('blast_pivotpos','Pivot Position',3,default_value=(0,0,0),min=-1000,max=1000,help='The pivot used by Pivot Custom.'),'{ blast_on == 0 } { blast_action != 1 } { blast_pivot != 3 }'),
        info))

def lookdev_folder():
    """Lookdev (v1.35.0): materials on the prototypes of the finished scatter and values that vary per instance in the material network."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    def matpath(name,help_):
        return hou.StringParmTemplate(name,'Material',1,default_value=('',),string_type=hou.stringParmType.Regular,item_generator_script="kwargs['node'].hdaModule().lookdev_materials(kwargs['node'])",item_generator_script_language=hou.scriptLanguage.Python,menu_type=hou.menuType.StringReplace,help=help_)
    mats=hou.FolderParmTemplate('lk_mats','Material Assignments',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=(
        hou.ToggleParmTemplate('lk_mon#','Enable',default_value=True,help='Switch this assignment off to leave it out without deleting it.'),
        menu('lk_target#','Apply To',('All Prototypes','Prototype Row'),help='All Prototypes: every instance of every prototype gets the material. Prototype Row: only the instances of the prototypes of one Prototype Bank row (its LODs too). Rows further down win over rows above.'),
        hide(hou.IntParmTemplate('lk_row#','Prototype Row',1,default_value=(1,),min=1,max=100,help='The Prototype Bank row number (1 is the first prototype).'),'{ lk_target# == 0 }'),
        matpath('lk_mat#','A Material prim of the stream (wire your material library into the first input), for example /materials/rock. The material is bound to the prototypes, stronger than the bindings inside them.')))
    vars_=hou.FolderParmTemplate('lk_vars','Per-Instance Variation',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=(
        hou.ToggleParmTemplate('lk_von#','Enable',default_value=True,help='Switch this variation off to leave it out without deleting it.'),
        menu('lk_vwire#','Connect',('Connect Automatically','Primvar Only'),help='Connect Automatically: a primvar reader (MaterialX geompropvalue, or UsdPrimvarReader for USD Preview materials) is added to the material and wired into the input below. Primvar Only: only the primvar arraytron_lk<row number> is written on the instancer; read it yourself in the shader.'),
        hide(matpath('lk_vmat#','The material that holds the shader.'),'{ lk_vwire# == 1 }'),
        hide(hou.StringParmTemplate('lk_vshader#','Shader',1,default_value=('',),help='The shader node inside the material, by name (for example hsvadjust1 or colorcorrect1) or full path.'),'{ lk_vwire# == 1 }'),
        hide(hou.StringParmTemplate('lk_vinput#','Input',1,default_value=('',),help='The input of the shader that varies, for example amount (the hue, saturation and value of a MaterialX hsvadjust), hue, base_color or specular_roughness.'),'{ lk_vwire# == 1 }'),
        hide(menu('lk_vop#','Operation',('Replace','Multiply','Add'),help='Replace: the input takes the random value (what was connected to it is cut off). Multiply / Add (MaterialX): what fed the input is kept (a texture, a constant colour) and multiplied by the value or added to it, so a ready-made asset keeps its textures and only gets a tint per instance.'),'{ lk_vwire# == 1 }'),
        menu('lk_vtype#','Type',('Float','Vector3','Color3'),help='How the random value is made (the primvar takes the type of the input it is wired to). Float: one number. Vector3: every component random on its own (random colours on a colour input). A Color3 is a colour between Min and Max (one random number, so the colours stay in that family); a Vector3 varies per component (a component with Min = Max stays fixed: for an hsvadjust amount give Min -0.1 1 1 and Max 0.1 1 1 to vary the hue only).'),
        hou.FloatParmTemplate('lk_vmin#','Min',3,default_value=(0.0,0.0,0.0),min=-1,max=1,help='The lowest value. Float uses the first number.'),
        hou.FloatParmTemplate('lk_vmax#','Max',3,default_value=(1.0,1.0,1.0),min=-1,max=1,help='The highest value. Float uses the first number.'),
        menu('lk_vby#','Random Per',('Instance Id','Prototype'),help='Instance Id: every instance gets its own value, kept by its stable id (it does not change when other settings change). Prototype: every prototype gets one value.'),
        hou.IntParmTemplate('lk_vseed#','Seed',1,default_value=(0,),min=0,max=1000,help='Another seed gives other values.')))
    info=hou.StringParmTemplate('lk_info','Lookdev',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='Read only. What the Lookdev tab did, or why it could not.')
    info.setDefaultExpression(('hou.pwd().hdaModule().lookdev_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('lookdev','Lookdev',folder_type=hou.folderType.Simple,parm_templates=(hou.ToggleParmTemplate('lk_on','Enable Lookdev',default_value=True,help='Use the material assignments and variations below.'),mats,vars_,info))

def mirror_folder():
    """Mirror (v1.34.0): a list of mirror operations (planes, custom planes, radial / kaleidoscope) that work one after the other on the finished scatter."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    radial='{ mirror_type# != 4 }'
    row=(
        hou.ToggleParmTemplate('mirror_en#','Enable',default_value=True,help='Switch this operation off to leave it out without deleting it.'),
        menu('mirror_type#','Type',('Plane X (the YZ plane)','Plane Y (the XZ plane)','Plane Z (the XY plane)','Custom Plane','Radial'),help='Plane X / Y / Z: a mirror plane through the Center, standing across that axis (Plane X mirrors left to right). Custom Plane: any plane, the Normal says which way it faces. Radial: the scatter is repeated Count times turned about an axis through the Center (with a mirror in every slice if you ask for it). Every operation works on everything the operations above it made, so two planes give four copies of the scatter, three give eight.'),
        hide(menu('mirror_axis#','Axis',('X','Y','Z','Custom (the Normal below)'),default_value=1,help='The axis the Radial copies turn about.'),radial),
        hide(hou.FloatParmTemplate('mirror_normal#','Normal',3,default_value=(1.0,0.0,0.0),min=-1,max=1,help='Custom Plane: the direction the plane faces (it does not need to be unit length). Radial with Axis Custom: the axis.'),'{ mirror_type# < 3 } { mirror_type# == 4 mirror_axis# != 3 }'),
        hou.FloatParmTemplate('mirror_center#','Center',3,default_value=(0.0,0.0,0.0),min=-1000,max=1000,help='A point on the mirror plane, or the point the Radial axis passes through. In the space the instances are generated in, before the Bounds Transform. Move it to mirror about an edge of the scatter.'),
        hide(hou.IntParmTemplate('mirror_count#','Count',1,default_value=(6,),min=1,max=360,help='How many copies of the scatter the Radial operation makes about the axis, the original one included (6 is a hexagon, 2 turns the scatter half a turn).'),radial),
        hide(hou.FloatParmTemplate('mirror_span#','Angle Span',1,default_value=(360.0,),min=-3600,max=3600,help='The angle the copies are spread over, in degrees. 360 makes them even around a full circle. A smaller angle makes a fan (Count copies, Span / Count degrees apart).'),radial),
        hide(hou.ToggleParmTemplate('mirror_slice#','Mirror Each Slice',default_value=False,help='Also put a mirror image next to every copy, like a kaleidoscope: every slice is the mirror image of its neighbour. Makes twice as many copies.'),radial),
        hide(hou.FloatParmTemplate('mirror_angle#','Mirror Plane Angle',1,default_value=(0.0,),min=-360,max=360,help='Turns the mirror planes of the kaleidoscope slices about the axis, in degrees.'),'{ mirror_type# != 4 } { mirror_slice# == 0 }'),
        hou.ToggleParmTemplate('mirror_flip#','Mirror The Instances Too',default_value=True,help='On: the instances themselves are mirrored (a true mirror image: the shape is flipped, using a negative scale). Off: only the places and the turning are mirrored, every instance keeps its own handedness (use it for things that must not be flipped).'),
        hou.ToggleParmTemplate('mirror_keep#','Keep Original',default_value=True,help='On: the scatter stays and the mirror image is added. Off: the scatter is replaced by its mirror image (a flip).'))
    ops=hou.FolderParmTemplate('mirror_ops','Mirror Operations',folder_type=hou.folderType.MultiparmBlock,default_value=1,parm_templates=row)
    on=hou.ToggleParmTemplate('mirror_on','Mirror',default_value=False,help='Off: the scatter is kept as it is. On: the operations below mirror the finished scatter (every distribution mode, the Mask, Field Stack, Falloff, variation, Separation, Physics, Blast and the Override Database are done first). The copies get new ids (the originals keep theirs).')
    mx=hou.IntParmTemplate('mirror_max','Max Instances',1,default_value=(20000000,),min=1,max=1000000000,min_is_strict=True,help='Safety limit: no operation is run that would make more instances than this.')
    info=hou.StringParmTemplate('mirror_info','Mirror',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many instances the mirror made.')
    info.setDefaultExpression(('hou.pwd().hdaModule().mirror_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('mirror','Mirror',folder_type=hou.folderType.Simple,parm_templates=(on,ops,mx,info))

def fields_folder():
    """Field Stack (v0.7.0): rows of fields (Height, Slope, Noise, Image, Distance, Exclusion) combined into one 0..1 weight per point."""
    tags=base.picker_tags()
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    field_menu=hou.MenuParmTemplate('field_type#','Field',('0','4','5','6'),('Height','Distance','Exclusion','Mask'),default_value=0,menu_use_token=True,help='Height: the Y position of the point (a band of heights). Distance: how far the point is from a prim (a road curve, a wall). Exclusion: keeps points out of a closed mesh (and a margin around it). Mask: follows the shape of the Mask above (any Mask Source, the painted and Houdini paint included): keep points off the mask, scatter only on it, or scatter in a ring around it. Scenes made before 1.33.0 that use a Slope, Noise or Image field keep working; they are no longer offered.')
    row=(
        hou.ToggleParmTemplate('field_on#','Enable',default_value=True,help='Switch this field off to leave it out without deleting it.'),
        field_menu if FIELDMASK else menu('field_type#','Field',FIELD_TYPE_LABELS,help='Height: the Y position of the point. Slope: how steep the surface under the point is (read from a prim). Noise: fractal noise of the position. Image: an image laid over the layout. Distance: how far the point is from a prim (a road curve, a wall). Exclusion: keeps points out of a closed mesh (and a margin around it).'),
        menu('field_op#','Combine',('Multiply','Add','Subtract','Min','Max'),help='How this field joins the result of the rows above it: Multiply (both must be high), Add, Subtract, Min, Max. The first row ignores it. The running result is kept between 0 and 1 after every row.'),
        hou.ToggleParmTemplate('field_invert#','Invert',default_value=False,help='Use 1 - value for this field.'),
        hide(hou.FloatParmTemplate('field_hmin#','Min Height',1,default_value=(0.0,),min=-1000,max=1000,help='Lowest Y that gets weight 1, in the space the points are generated in.'),'{ field_type# != 0 }'),
        hide(hou.FloatParmTemplate('field_hmax#','Max Height',1,default_value=(10.0,),min=-1000,max=1000,help='Highest Y that gets weight 1.'),'{ field_type# != 0 }'),
        hide(hou.FloatParmTemplate('field_hfall#','Falloff',1,default_value=(1.0,),min=0,max=1000,help='Distance beyond Min / Max over which the weight falls from 1 to 0 (smoothly). 0 is a hard edge.'),'{ field_type# != 0 }'),
        hide(hou.StringParmTemplate('field_prim#','Prim',1,default_value=('/World/Terrain',),tags=tags,help='A prim in the Scene Stream (first input). Slope: the surface that is judged (the triangle under each point, looking down from +Y; points not above it are not judged). Distance: a mesh, shape or curve to measure to. Exclusion: a CLOSED mesh or shape. Read at its world transform.'),'{ field_type# < 1 } { field_type# == 2 } { field_type# == 3 }'),
        hide(hou.FloatParmTemplate('field_smin#','Min Slope (deg)',1,default_value=(0.0,),min=0,max=180,help='Smallest slope that gets weight 1 (0 flat, 90 a wall; downward faces are 90 to 180).'),'{ field_type# != 1 }'),
        hide(hou.FloatParmTemplate('field_smax#','Max Slope (deg)',1,default_value=(30.0,),min=0,max=180,help='Largest slope that gets weight 1.'),'{ field_type# != 1 }'),
        hide(hou.FloatParmTemplate('field_sfall#','Falloff (deg)',1,default_value=(10.0,),min=0,max=180,help='Degrees beyond Min / Max over which the weight falls from 1 to 0. 0 is a hard edge.'),'{ field_type# != 1 }'),
        hide(hou.FloatParmTemplate('field_nfreq#','Frequency',1,default_value=(1.0,),min=0.001,max=100,min_is_strict=True,help='Noise features per scene unit.'),'{ field_type# != 2 }'),
        hide(hou.FloatParmTemplate('field_noffset#','Offset',3,default_value=(0,0,0),min=-100,max=100,help='Slides the noise through space (after Frequency).'),'{ field_type# != 2 }'),
        hide(hou.IntParmTemplate('field_noct#','Octaves',1,default_value=(3,),min=1,max=6,min_is_strict=True,max_is_strict=True,help='Layers of noise, each twice as fine as the one before.'),'{ field_type# != 2 }'),
        hide(hou.FloatParmTemplate('field_nrough#','Roughness',1,default_value=(0.5,),min=0,max=1,help='How strong each finer layer is compared with the one before.'),'{ field_type# != 2 }'),
        hide(hou.FloatParmTemplate('field_ncontrast#','Contrast',1,default_value=(2.5,),min=0.1,max=10,help='Fractal noise clusters around 0.5; Contrast stretches it around 0.5.'),'{ field_type# != 2 }'),
        hide(hou.IntParmTemplate('field_nseed#','Noise Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the noise.'),'{ field_type# != 2 }'),
        hide(hou.StringParmTemplate('field_image#','Image',1,default_value=('',),string_type=hou.stringParmType.FileReference,tags={'filechooser_pattern':'*.png,*.jpg,*.jpeg,*.tif,*.tiff,*.exr,*.tx,*.hdr','filechooser_mode':'read'},help='Image file read with OpenImageIO; pixel values as stored.'),'{ field_type# != 3 }'),
        hide(menu('field_channel#','Channel',('Luminance','Red','Green','Blue','Alpha'),help='Which channel is the field.'),'{ field_type# != 3 }'),
        hide(menu('field_proj#','Projection',('Top (XZ)','Front (XY)'),help='Top: laid over the XZ plane seen from above (X to the right, the image top is -Z). Front: laid over XY (the image top is +Y).'),'{ field_type# != 3 }'),
        hide(hou.FloatParmTemplate('field_icenter#','Image Center',2,default_value=(0,0),min=-100,max=100,help='Center of the projected image: (X, Z) for Top, (X, Y) for Front.'),'{ field_type# != 3 }'),
        hide(hou.FloatParmTemplate('field_isize#','Image Size',2,default_value=(10,10),min=0.001,max=1000,min_is_strict=True,help='Width and depth (Top) or height (Front) the image covers.'),'{ field_type# != 3 }'),
        hide(menu('field_ioutside#','Outside The Image',('Black (0)','Repeat','Clamp'),help='What is read beyond the image edge.'),'{ field_type# != 3 }'),
        hide(hou.FloatParmTemplate('field_dnear#','Near Distance',1,default_value=(1.0,),min=0,max=1000,help='At or closer than this to the Prim the weight is 0.'),'{ field_type# != 4 }'),
        hide(hou.FloatParmTemplate('field_dfar#','Far Distance',1,default_value=(3.0,),min=0,max=1000,help='At or farther than this from the Prim the weight is 1; in between it rises smoothly.'),'{ field_type# != 4 }'),
        hide(menu('field_daxes#','Measure In',('XZ (ignore height)','XYZ'),default_value=1,help='XZ measures along the ground only (a road clears everything above and below it too); XYZ measures in 3D.'),'{ field_type# != 4 }'),
        hide(hou.FloatParmTemplate('field_xmargin#','Margin',1,default_value=(0.2,),min=0,max=1000,help='Points inside the mesh, or closer than this to it, get weight 0.'),'{ field_type# != 5 }'),
        hide(hou.FloatParmTemplate('field_xfall#','Falloff',1,default_value=(0.0,),min=0,max=1000,help='Distance beyond the margin over which the weight rises from 0 to 1. 0 is a hard edge.'),'{ field_type# != 5 }'))
    if FIELDMASK:
        mnot='{ field_type# != 6 }';mnot2='{ field_type# != 6 } { field_mmode# == 2 }'
        row=row+(
            hide(menu('field_mmode#','Mask Mode',('Scatter On The Mask','Keep Off The Mask (Exclude)','Scatter Around The Mask'),default_value=1,help='Scatter On The Mask: points stay only where the Mask is. Keep Off The Mask: the points on the mask (and within the Margin of it) are removed, so the mask is a hole in the scatter. Scatter Around The Mask: points stay only in a ring around the mask, a Gap off its edge and Ring Width wide, never on the mask itself. The Mask Source and its settings (the painted mask, Houdini paint, an image, noise) are in the Mask section; set its Mask Effect to None so the mask only gives the shape here.'),mnot),
            hide(hou.FloatParmTemplate('field_mgrow#','Margin',1,default_value=(0.0,),min=-100000,max=100000,help='Moves the edge of the mask outwards (positive) or inwards (negative) by this distance in scene units, so a Keep Off The Mask also clears a margin around it. With Margin 0 and Softness 0 the mask weight itself is used, soft where the mask is soft.'),mnot2),
            hide(hou.FloatParmTemplate('field_mgap#','Gap',1,default_value=(0.5,),min=0,max=100000,help='How far outside the edge of the mask the ring starts.'),'{ field_type# != 6 } { field_mmode# != 2 }'),
            hide(hou.FloatParmTemplate('field_mring#','Ring Width',1,default_value=(2.0,),min=0.001,max=100000,help='How wide the ring of points around the mask is.'),'{ field_type# != 6 } { field_mmode# != 2 }'),
            hide(hou.FloatParmTemplate('field_msoft#','Softness',1,default_value=(0.0,),min=0,max=100000,help='Width of the smooth transition at every edge of the result: 0 is a hard edge (a clean cut, the points are kept or removed), more fades the density over that distance.'),mnot),
            hide(hou.FloatParmTemplate('field_mlevel#','Edge Level',1,default_value=(0.5,),min=0.001,max=1,help='Which mask weight is the edge of the shape: the shape is where the mask (after its own Invert and remap) is at least this.'),mnot))
    stack=hou.FolderParmTemplate('fields','Field Stack',folder_type=hou.folderType.MultiparmBlock,default_value=0,parm_templates=row)
    effect=menu('field_effect','Stack Effect',('Density','Scale','Density + Scale'),help='Density: a point survives with a probability equal to the combined weight (each point has its own fixed random number keyed on its id, so a higher weight only ever adds points). Scale: the instance is scaled between Min Scale (weight 0) and 1 (weight 1). Multiplies the Mask Scale when both are used.')
    minscale=hide(hou.FloatParmTemplate('field_minscale','Min Scale',1,default_value=(0.2,),min=0,max=1,help='Scale at weight 0 (Scale effects only).'),'{ field_effect == 0 }')
    seed=hou.IntParmTemplate('field_seed','Stack Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the per-point random numbers of the Density effect.')
    info=hou.StringParmTemplate('field_info','Field Stack',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. The weight range of the stack over the generated points and how many points survived.')
    info.setDefaultExpression(('hou.pwd().hdaModule().field_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('fieldstack','Field Stack',folder_type=hou.folderType.Simple,parm_templates=(stack,effect,minscale,seed,info))

def overlap_folder():
    """No Overlap (v0.5.1): remove or push apart instances whose bounding spheres overlap."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    info=hou.StringParmTemplate('overlap_info','Separation',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many points were removed or moved and how much overlap or violation is left.')
    info.setDefaultExpression(('hou.pwd().hdaModule().overlap_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    return hou.FolderParmTemplate('overlap','Separation & Collision',folder_type=hou.folderType.Simple,parm_templates=(
        menu('overlap_mode','Separation',('Off','Remove Overlapping','Push Apart'),help='Off: points stay exactly as generated. Remove Overlapping: visiting the points in id order, a point is deleted when an earlier surviving point overlaps it (the first points always survive, the survivors keep their ids and positions, and adding points at the end never changes earlier survivors). Push Apart: keeps every point and moves overlapping pairs apart along the line between them, repeatedly, until they no longer overlap or the iterations run out (a crowded area may stay partly overlapping: the read-out says how much).'),
        menu('overlap_size','Size From',('Prototype Bounds','Fixed Radius'),help='Prototype Bounds: each instance counts as the bounding sphere of its prototype (from the prototype geometry, at the instance scale, centred where the geometry is). Fixed Radius: every instance counts as a sphere of the Radius below at the instance scale.'),
        hide(menu('overlap_priority','Priority',('Id Order','Biggest First','Smallest First','Random'),help='Which of two overlapping instances survives Remove Overlapping. Id Order: the earlier point (the default, and what every earlier version did). Biggest First: the larger instance wins. Smallest First: the smaller wins. Random: a fixed random order keyed on the id. Ties go to the earlier point, so the result is stable.'),'{ overlap_mode != 1 }'),
        hide(hou.FloatParmTemplate('overlap_radius','Radius',1,default_value=(0.5,),min=0.0001,max=100,min_is_strict=True,help='Sphere radius of an instance at scale 1.'),'{ overlap_size != 1 }'),
        hou.FloatParmTemplate('overlap_tolerance','Spacing',1,default_value=(1.0,),min=0.05,max=4,help='The distance two instances must keep, as a multiple of the sum of their radii: 1 means the bounding spheres just touch, 0.7 allows them to sink into each other by 30%, 1.5 leaves a gap of half a radius. Tweak it to make the layout tighter or looser.'),
        menu('overlap_axes','Measure In',('XZ (ground plane)','XYZ (3D)'),default_value=1,help='XZ ignores height: two points above each other count as overlapping (use for one layer on a ground, and Push Apart then only slides points sideways). XYZ uses the true 3D distance (use for Grid layers, Circle on a wall, Curve in the air).'),
        hide(hou.IntParmTemplate('overlap_iterations','Iterations',1,default_value=(30,),min=1,max=500,min_is_strict=True,help='Push Apart passes. More passes resolve more crowding.'),'{ overlap_mode != 2 }'),
        menu('avoid_mode','Avoid Geometry',('Off','Remove','Push Out'),help='Keeps instances out of scene geometry. Each instance counts as a sphere (see Size From) and collides when its centre is inside a closed mesh or closer than its radius plus the Margin to the geometry. Remove: colliding instances are deleted. Push Out: they are moved away from the nearest surface point until clear (when both this and Separation push, a last pass puts geometry first).'),
        hide(hou.StringParmTemplate('avoid_prim','Avoid Prim',1,default_value=('/World/Hero',),tags=base.picker_tags(),help='A prim in the Scene Stream (first input): a mesh, shape or curve (or a prim whose subtree holds some) at its world transform. Inside / outside needs a closed mesh; open meshes and curves use distance only.'),'{ avoid_mode == 0 }'),
        hide(hou.FloatParmTemplate('avoid_margin','Margin',1,default_value=(0.1,),min=0,max=100,help='Extra clearance beyond the instance radius, in scene units.'),'{ avoid_mode == 0 }'),
        hide(menu('avoid_axes','Measure In',('XZ (ground plane)','XYZ (3D)'),default_value=1,help='XZ ignores height: the geometry clears everything above and below it too (a building footprint). XYZ is the true 3D distance and also tests inside a closed mesh.'),'{ avoid_mode == 0 }'),
        hide(hou.IntParmTemplate('avoid_iterations','Iterations',1,default_value=(20,),min=1,max=200,min_is_strict=True,help='Push Out passes.'),'{ avoid_mode != 2 }'),
        hide(hou.FloatParmTemplate('overlap_strength','Strength',1,default_value=(0.5,),min=0.05,max=1,help='Fraction of each pair\'s overlap that is corrected per pass (half by each point). 0.5 is stable; 1 resolves a pair at once but can overshoot in crowds.'),'{ overlap_mode != 2 }'),
        info))

def randomize_folder():
    """Randomize with the shared variation extras (master plan section 16): Rotation Variation and Scale Variation modes, Non-Uniform scale."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    seed=hou.IntParmTemplate('random_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the random draws below. Each draw is keyed on the stable point id, so adding points never reshuffles earlier ones.')
    position=hou.FloatParmTemplate('position_random','Position',3,default_value=(0,0,0),min=0,max=5,help='Symmetric +/- jitter after distribution, per axis, in local units. 0 on an axis locks it. Nonzero Y explicitly moves points off the ground plane.')
    keep=hide(hou.ToggleParmTemplate('area_keepinside','Keep Inside Area',default_value=False,help='Area only. Reflect Position jitter back at the Area rectangle edges so no point leaves the bounds (X and Z; Y jitter is unaffected). Reflecting, not clamping, so points do not pile up on the edge.'),'{ mode != 1 }')
    rotmode=menu('rotation_random_mode','Rotation Variation',('Euler XYZ','Yaw Only'),help='Euler XYZ: each axis varies by its own +/- amount (0 locks that axis). Yaw Only: only the Y Euler angle varies, by one +/- Yaw range. Either way the variation is ADDED to Instance Transform > Rotation, so a tilted Instance Rotation or Bounds Rotation still tilts the result: Yaw Only keeps the random part level, it does not force the instance upright.')
    euler=hide(hou.FloatParmTemplate('rotation_random','Rotation (deg)',3,default_value=(0,0,0),min=0,max=180,help='Maximum +/- Euler rotation per axis, in degrees. 0 on an axis locks it. For tumbling debris use (180, 180, 180).'),'{ rotation_random_mode != 0 }')
    yaw=hide(hou.FloatParmTemplate('yaw_random','Yaw (deg)',1,default_value=(0,),min=0,max=180,help='Maximum +/- rotation around the up (Y) axis, in degrees, added to the Y Euler angle of Instance Transform > Rotation. 180 gives every heading. X and Z stay as set in Instance Transform.'),'{ rotation_random_mode != 1 }')
    scalemode=menu('scale_random_mode','Scale Variation',('Fraction +/-','Min / Max'),help='Fraction +/-: Base Scale x (1 +/- Amount). Min / Max: Base Scale x a uniform random number between Minimum and Maximum. Both are uniform on every axis; use Non-Uniform for per-axis variation.')
    amount=hide(hou.FloatParmTemplate('scale_random','Amount (+/-)',1,default_value=(0,),min=0,max=0.99,min_is_strict=True,max_is_strict=True,help='Fractional variation around Base Scale, from 0 to 0.99. 0.25 gives 0.75 to 1.25 times Base Scale. Always positive.'),'{ scale_random_mode != 0 }')
    smin=hide(hou.FloatParmTemplate('scale_min','Minimum Multiplier',1,default_value=(0.8,),min=0.0001,max=5,min_is_strict=True,help='Smallest random multiplier applied to Base Scale (not a final size: per-prototype Scale, Non-Uniform and Bounds Scale multiply on top). If it is larger than the Maximum Multiplier the two are swapped.'),'{ scale_random_mode != 1 }')
    smax=hide(hou.FloatParmTemplate('scale_max','Maximum Multiplier',1,default_value=(1.2,),min=0.0001,max=5,min_is_strict=True,help='Largest random multiplier applied to Base Scale (not a final size: per-prototype Scale, Non-Uniform and Bounds Scale multiply on top).'),'{ scale_random_mode != 1 }')
    warn=hide(hou.LabelParmTemplate('scale_range_warn','',column_labels=('Minimum is larger than Maximum: the two are swapped.',)),'{ scale_random_mode != 1 } { scale_min <= scale_max }')
    nonuniform=hou.FloatParmTemplate('scale_nonuniform','Non-Uniform (0 = locked)',3,default_value=(0,0,0),min=0,max=0.99,min_is_strict=True,max_is_strict=True,help='Extra independent +/- variation per axis (a fraction, 0 to 0.99), on top of the uniform variation above. 0 on an axis locks that axis. For crates that vary in height only use (0, 0.3, 0). Per-prototype Scale in the Prototype Bank multiplies on top.')
    return hou.FolderParmTemplate('randomize','Randomize',folder_type=hou.folderType.Simple,parm_templates=(seed,position,keep,rotmode,euler,yaw,scalemode,amount,smin,smax,warn,nonuniform))

def physics_folder():
    """Physics Settle (v0.4.0): optional rigid-body settle of the distribution, simulated once (Simulate & Cache) and frozen."""
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    on=hou.ToggleParmTemplate('phys_on','Settle Instances',default_value=False,help='Off: Arraytron behaves exactly as without this folder. On: the distribution (Line, Area, Grid or Circle, with all Randomize and Prototype Bank settings) is the SPAWN state of a rigid-body simulation. Press Simulate & Cache; the settled positions and orientations replace the spawn state in the PointInstancer. While on, the Bounds Transform is applied to the points in world space (Scale moves the stones apart, it never stretches them) so the stones can meet world-space colliders; changing it needs a new Simulate & Cache.')
    status=hou.StringParmTemplate('phys_status','Status',1,default_value=('',),tags={'editor':'1','editorlines':'3-6'},help='Read only. Whether a cached simulation exists for the current settings, and how it ended.')
    status.setDefaultExpression(('hou.pwd().hdaModule().physics_status(hou.pwd())',));status.setDefaultExpressionLanguage((hou.scriptLanguage.Python,))
    status.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    spawn=hou.StringParmTemplate('phys_spawn','Spawn',1,default_value=('',),tags={'editor':'1','editorlines':'2-4'},help='Read only. The spawn region and the count are the Distribution settings (Line, Area, Grid or Circle); Randomize and the Prototype Bank apply to the spawn state as usual.')
    spawn.setDefaultExpression(('hou.pwd().hdaModule().spawn_text(hou.pwd())',));spawn.setDefaultExpressionLanguage((hou.scriptLanguage.Python,))
    spawn.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    bake=hou.ButtonParmTemplate('phys_bake','Simulate & Cache',help='Run the rigid-body simulation (Houdini Bullet) from the current spawn state until everything is at rest, then freeze the last frame in a cache file. The count, the spawn region and the shape of the pile come from the Distribution folder above (for example Area: Size and Count).')
    bake.setScriptCallback("n=kwargs['node']\ntry:\n    r=n.hdaModule().bake(n)\nexcept hou.OperationInterrupted:\n    print('Arraytron: simulation cancelled, nothing was cached')\nelse:\n    msg='Arraytron: %d stones, %d frames, %s, %.1fs' % (r['count'],r['frames'],'at rest' if r['settled'] else 'NOT at rest (%d stones still moving: raise Duration)' % r['active'],r['seconds'])\n    print(msg)\n    hou.ui.setStatusMessage(msg) if hou.isUIAvailable() else None")
    bake.setScriptCallbackLanguage(hou.scriptLanguage.Python)
    clear=hou.ButtonParmTemplate('phys_clear','Clear Cache',help='Delete this node\'s cache files in the Cache Folder. The pile goes back to the unsettled spawn state until you simulate again.')
    clear.setScriptCallback("n=kwargs['node']\nprint('Arraytron: removed %d cache file(s)' % n.hdaModule().clear_cache(n))")
    clear.setScriptCallbackLanguage(hou.scriptLanguage.Python)
    rev=hou.IntParmTemplate('phys_cache_rev','Cache Revision',1,default_value=(0,),help='Internal counter that makes the node recook after a simulation or Clear Cache.');rev.hide(True)
    def f(name,label,default,lo,hi,help,strict=False):
        return hou.FloatParmTemplate(name,label,1,default_value=(default,),min=lo,max=hi,min_is_strict=strict,help=help)
    templates=(
        on,status,spawn,bake,clear,
        f('phys_drop','Drop Height',0.3,0,20,'Height above the distribution plane where the lowest stones start, in scene units. The spawn region and the count are the Distribution settings; Position jitter in Y (Randomize) adds to this.'),
        hou.ToggleParmTemplate('phys_stack','Avoid Overlap At Spawn',default_value=True,help='Lift stones that would overlap another one at spawn just above it (bounding spheres, in a random but stable order), so the solver never starts with interpenetrating stones. Off: every stone starts at the drop height, which is only safe for sparse spawns.'),
        hou.IntParmTemplate('phys_seed','Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the spawn stacking order, i.e. which stones end up on top. Positions, rotations and scales still come from Randomize and the Distribution seeds.'),
        f('phys_gravity','Gravity',9.80665,0.01,100,'Acceleration along -Y in scene units per second squared (the scene is assumed to be in meters).',True),
        f('phys_density','Density',2600,10,20000,'Mass density of the stones in kg/m3. Only the ratio between differently sized stones matters for the pile shape; 2600 is granite.',True),
        f('phys_friction','Friction',0.9,0,2,'Friction of the stones. The ground and colliders are fixed at 1, so this is the combined value: 0.9 gives the stable, interlocked piles of loose stone; low values slide.'),
        f('phys_bounce','Bounce',0.1,0,1,'Restitution of the stones: 0 absorbs impacts, 1 is perfectly elastic. Gravel is dead, keep it low.'),
        f('phys_drag','Air Drag',5,0,100,'Slows falling stones the way air or a damp medium would: the fall speed levels off at about sqrt(Gravity / Air Drag) (1.4 m/s at the default, 0 is a vacuum). It calms the impacts, so the stones land where they were dropped and stack into a tighter pile instead of bouncing and scattering; it also makes the fall cheaper to simulate. Lower it for a violent, scattered pour.'),
        f('phys_duration','Maximum Sim Time (s)',10,0.1,60,'Longest time to simulate, in seconds at the scene frame rate. The simulation stops earlier once at most 2% of the stones still move more than 8% of a stone size (or 0.15 rad) per half second, three checks (0.75 s) in a row. If the time runs out first the status says how many stones were still moving.',True),
        menu('phys_quality','Collision Quality',('Draft','Standard','High'),default_value=1,help='Draft: hull proxies of at most 24 vertices, a wide collision margin (4% of the thinnest stone), coarse substeps and 4 solver iterations: about a third of the cost per frame, contacts a few percent of a stone loose: fast, small gaps and slight sinking are possible. Standard: 96 vertices. High: 256 vertices (the whole hull of nearly every stone), tiny margin, twice the substeps and iterations: slowest and the tightest contacts. Every proxy is the convex hull of the real prototype geometry at the stone\'s scale. Concave prototypes rest on their hull.'),
        hou.ToggleParmTemplate('phys_ground','Ground Plane',default_value=True,help='Infinite static ground plane at the Ground Height. Off: stones only meet the Collider Prims (and fall forever without any).'),
        f('phys_ground_height','Ground Height',0,-1000,1000,'World height (Y) of the ground plane.'),
        hou.StringParmTemplate('phys_colliders','Collider Prims',1,default_value=('',),help='Space separated prim path patterns (with * wildcards) of meshes in the incoming stream that the stones collide with, e.g. /World/Ground /World/Rocks*. They are used as static triangle meshes at their world transform. Prototype and output prims are skipped.'),
        hou.ToggleParmTemplate('phys_strict','Error If Not Simulated',default_value=False,help='Turn the node into an error (instead of showing the unsettled or stale pile with a warning) when there is no simulation for the current settings. Use it for farm and hand-off scenes so a missing cache can never render silently.'),
        hou.StringParmTemplate('phys_cachedir','Cache Folder',1,default_value=('$HIP/arraytron_cache',),string_type=hou.stringParmType.FileReference,file_type=hou.fileType.Directory,tags={'filechooser_mode':'write'},help='Folder for the frozen simulation results. The file name carries a fingerprint of everything that affects the result: only a file with the matching fingerprint is shown as settled. After a change of settings the newest older result of this node stays visible, marked STALE, until you simulate again. Ship this folder with the scene: it is not inside the HIP.'),
        rev)
    for template in templates:
        if template.name() not in ('phys_on','phys_status','phys_spawn','phys_cache_rev'):template.setConditional(hou.parmCondType.DisableWhen,'{ phys_on == 0 }')    # greyed out while the system is off
    return hou.FolderParmTemplate('physics','Physics Settle',folder_type=hou.folderType.Simple,parm_templates=templates)

def grow_templates():
    """Grow animation (v0.5.2): the parameters of the Animate tab (a list, not a folder)."""
    def menu(name,label,items,**kw):
        return hou.MenuParmTemplate(name,label,tuple(str(i) for i in range(len(items))),tuple(items),**kw)
    def hide(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    on=hou.ToggleParmTemplate('grow_on','Grow Animation',default_value=False,help='Off: nothing changes and the node does not depend on time. On: the instances are revealed over the timeline in a sweep across the layout: each one starts at a frame that depends on where it lies along the Direction and grows (or climbs out of the ground) over Grow Time frames. Instances that have not started yet are hidden (PointInstancer invisibleIds and a vanishing scale); finished ones are exactly the normal result. It animates the final (cached) transforms, so Physics Settle does not run again.')
    info=hou.StringParmTemplate('grow_info','Timing',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. When the first instance starts, when the last one is full size, and the current frame.')
    info.setDefaultExpression(('hou.pwd().hdaModule().grow_info(hou.pwd())',));info.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));info.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
    start=hou.FloatParmTemplate('grow_start','Start Frame',1,default_value=(1,),min=-10000,max=100000,help='Frame at which the first instance starts to grow. New nodes start at the start of the playback range.')
    start.setDefaultExpression(('$FSTART',));start.setDefaultExpressionLanguage((hou.scriptLanguage.Hscript,))
    frame=hou.FloatParmTemplate('grow_frame','Frame',1,default_value=(1,),help='Internal: the current frame, which makes the node depend on time while Grow is on.');frame.setDefaultExpression(('$FF',));frame.setDefaultExpressionLanguage((hou.scriptLanguage.Hscript,));frame.hide(True)
    items=(on,info,
        menu('grow_direction','Sweep Direction',('Along X','Along Y (upward)','Along Z','Custom Vector','Outward From Centre','By Point Order'),help='Where the growth starts and where it ends. Along X: from the lowest X to the highest. Custom Vector: along the vector below. Outward From Centre: from the middle of the layout (distance in XZ). By Point Order: in id order, which follows a curve or a Line from its start to its end. The position of every instance along the sweep is measured once from its final position in the space of the generated points (before the Bounds Transform; world space with Physics Settle), so it never changes while the instances move.'),
        hide(hou.FloatParmTemplate('grow_vector','Custom Vector',3,default_value=(1,0,0),min=-1,max=1,help='Direction of the sweep. Only its direction matters.'),'{ grow_direction != 3 }'),
        hou.ToggleParmTemplate('grow_reverse','Reverse',default_value=False,help='Start at the other end of the sweep.'),
        start,
        hou.FloatParmTemplate('grow_sweep','Sweep Duration',1,default_value=(48,),min=0,max=10000,help='Frames the start of the growth takes to travel from the first instance to the last: the last instance starts this many frames after the first. 0 starts everything together.'),
        hou.FloatParmTemplate('grow_time','Grow Time',1,default_value=(12,),min=1,max=10000,help='Frames each instance takes to go from nothing to full size.'),
        hou.FloatParmTemplate('grow_delay','Random Delay',1,default_value=(0.0,),min=0,max=1,help='Adds a stable random extra delay to every instance, up to this fraction of Sweep Duration + Grow Time, so the wave front looks organic instead of a clean line.'),
        hide(hou.IntParmTemplate('grow_seed','Delay Seed',1,default_value=(1,),min=0,max=10000,min_is_strict=True,help='Seed of the random delay (keyed on the stable id).'),'{ grow_delay == 0 }'),
        menu('grow_style','Style',('Grow (scale up)','Plant (taller first, wider later)','Rise (climb out of the ground)'),help='Grow: the whole instance scales from nothing to full size about its origin. Plant: the height (Y scale) leads, finishing at 70% of the time, and the width (X and Z) follows from 20%. Rise: the instance keeps its size, starts Rise Distance below its final position and climbs up, scaling in over the first 30% of the time so it does not show under the surface. Instances grow about their prototype origin: author plants with the origin at the base.'),
        menu('grow_ease','Easing',('Linear','Smooth','Overshoot (pop)','Bounce'),default_value=1,help='How the growth speeds up and slows down. Overshoot pops slightly past full size and settles back; Bounce lands like a ball. Every curve ends exactly at the normal transform.'),
        hide(hou.FloatParmTemplate('grow_rise','Rise Distance',1,default_value=(0.5,),min=0,max=1000,help='How far below its final position a Rise instance starts, in scene units.'),'{ grow_style != 2 }'),
        frame)
    for template in items:
        if template.name() not in ('grow_on','grow_info','grow_frame'):
            cond=template.conditionals().get(hou.parmCondType.DisableWhen) if template.conditionals() else None
            template.setConditional(hou.parmCondType.DisableWhen,'{ grow_on == 0 }')
    return items

def ui_layout(g):
    """Regroup the flat parameter group into six workflow tabs: Source, Layout, Look, Spacing, Settle, Animate. Parameter NAMES, defaults and conditionals
    do not change (scenes, scripts and the viewport handle keep working); only containers, order and headings do. Mode panels become headings with
    the parameters directly beneath, shown by the same `mode` conditional, so no tab row changes under the artist's hands; specialist settings sit in
    collapsible '... Details' sections."""
    folders={e.name():e for e in g.entries()};count=[0]
    def uid(prefix):
        count[0]+=1;return 'ui_%s%d'%(prefix,count[0])
    def also_hide(template,condition):
        existing=template.conditionals().get(hou.parmCondType.HideWhen,'') if template.conditionals() else ''
        template.setConditional(hou.parmCondType.HideWhen,(existing+' '+condition).strip());return template
    def heading(title,condition=None):
        items=[hou.SeparatorParmTemplate(uid('sep')),hou.LabelParmTemplate(uid('head'),'',column_labels=(title,),is_label_hidden=True)]
        if condition:
            for item in items:also_hide(item,condition)
        return items
    def hide_when(template,condition):
        template.setConditional(hou.parmCondType.HideWhen,condition);return template
    def hint(text):return [hou.LabelParmTemplate(uid('hint'),'',column_labels=(text,),is_label_hidden=True)]
    def details(name,label,items,condition=None):
        folder=hou.FolderParmTemplate(name,label,folder_type=hou.folderType.Collapsible,parm_templates=tuple(items))
        if condition:folder.setConditional(hou.parmCondType.HideWhen,condition)
        return folder
    def tab(name,label,items):
        return hou.FolderParmTemplate(name,label,folder_type=hou.folderType.Tabs,parm_templates=tuple(items))
    def content(folder):return {t.name():t for t in folders[folder].parmTemplates()}
    def pick(folder,*names):
        c=content(folder);return [c[n] for n in names]
    # ---- Source
    src=content('source')
    source=hint('Choose what to scatter. Wire the scene (terrain, curve) into the first input, extra models into inputs 2 to 4.')+([src['proto_import'],src['proto_import_library'],src['proto_import_replace']] if 'proto_import' in src else [])+([src['proto_gallery']] if 'proto_gallery' in src else [])+[src['protos'],src['proto_mode']]+([src['proto_percent']] if 'proto_percent' in src else [])+[src['proto_summary'],details('ui_selection','Selection Details',[src['proto_seed']]),
        *heading('OUTPUT'),src['outputpath']]+((heading('COPY SETTINGS')+[folders['copyset'].parmTemplates()[i] for i in range(3)]) if 'copyset' in folders else [])+(heading('TEST SETUP')+[hou.ToggleParmTemplate('copy_test_ground','Built-in Test Ground',default_value=False,help='Add a flat 10 x 10 ground plane (/World/TestGround) to the stream, to scatter on before a real surface is plugged in. The Start From Test Setup button and a new node switch it on and point Surface Prim at it.'+(' The plane is only added while Surface Prim names it: point Surface Prim at your own surface and it is left out; wiring a source into the node switches this toggle off.' if GROUNDAUTO else '')),hou.ButtonParmTemplate('copy_test_start','Start From Test Setup',help='Make this node a test run: Prototype 1 becomes the built-in sphere and the node scatters 30 of them on the built-in test ground (Surface mode), whatever it was set to. Undoable. A new node does this by itself when nothing is wired in.',script_callback="kwargs['node'].hdaModule().test_setup_button(kwargs['node'])",script_callback_language=hou.scriptLanguage.Python)] if TESTSETUP else [])
    # ---- Layout
    dist=list(folders['distribution'].parmTemplates())
    if COUNTER:                                                                          # v1.31.0: how much was scattered, right under the Distribution Mode
        counter=hou.StringParmTemplate('scatter_info','Scattered',1,default_value=('',),tags={'editor':'1','editorlines':'2-3'},help='Read only. How many instances the node makes, how many points were generated before Mask, Falloff, Thin, Separation or Avoid removed some, and how many instances use each prototype. It shows the last count (marked old) while the node has changed and not cooked yet.')
        counter.setDefaultExpression(('hou.pwd().hdaModule().scatter_info(hou.pwd())',));counter.setDefaultExpressionLanguage((hou.scriptLanguage.Python,));counter.setConditional(hou.parmCondType.DisableWhen,'{ mode >= 0 }')
        dist.insert(1,counter)
    layout=hint('Choose how the points are laid out, then move the whole layout.')+dist
    for index,(name,title) in enumerate((('line','LINE SETTINGS'),('area','AREA SETTINGS'),('grid','GRID SETTINGS'),('circle','CIRCLE SETTINGS'),('curve','CURVE SETTINGS'),('surface','SURFACE SETTINGS'),('paint','PAINT SETTINGS'),('cluster','CLUSTER SETTINGS'),('imported','IMPORTED POINTS'),('place','INSTANCE PLACE'),('biome','BIOME'))):
        if name not in folders:continue
        condition='{ mode != %d }'%index
        if STAMP and name=='place':                                                      # Arraytron Stamp: the Layout tool's order (the button, Transform, Asset, Snapping), then the rest
            pm={t.name():t for t in folders['place'].parmTemplates()};used=set()
            def group(label,names):
                ts=[pm[n] for n in names if n in pm];used.update(n for n in names if n in pm);return (heading(label,condition) if ts else [])+[also_hide(t,condition) for t in ts]
            layout+=group('STAMP',['place_start','place_gallery','place_target'])+group('TRANSFORM',['place_align','place_offset','place_def_scale','place_def_scalerange','place_def_yaw','place_def_yawrand','place_def_tilt','place_seed','place_dragset'])+group('ASSET',['place_def_proto','place_def_protorand'])+group('SNAPPING',['place_snap','place_snap_rot'])
            layout+=heading('MORE',condition)+[also_hide(t,condition) for t in folders['place'].parmTemplates() if t.name() not in used and t.type()!=hou.parmTemplateType.Label and not t.name().startswith('ui_')]
            continue
        layout+=heading(title,condition)+[also_hide(t,condition) for t in folders[name].parmTemplates()]
    if 'rows' in folders:
        r=content('rows');rcond='{ mode != 0 mode != 3 mode != 4 }';layout+=heading('ROWS',rcond)+[also_hide(r[n],rcond) for n in ('rows_count','rows_spacing','rows_center','rows_random','rows_shift','rows_stagger','rows_seed','rows_info')]
    if 'noise' in folders and not PROXYVIEW:layout+=heading('NOISE')+list(folders['noise'].parmTemplates())
    bounds=content('bounds')
    gizmo=[hou.ToggleParmTemplate('bound_gizmo','Show Gizmo',default_value=False,help='Show the transform gizmo of the Position, Rotation and Scale in the viewport (it is hidden while Paint, Place, Mask Paint or Biome Paint is active). Off: the gizmo is not drawn, the parameters still work.')] if GIZMO else []
    layout+=heading('MOVE THE LAYOUT')+gizmo+pick('bounds','bound_t','bound_r','bound_s','bound_scale_instances')+[bounds['reset_bounds'],details('ui_pivot','Pivot & Guide',[bounds['bound_p'],bounds['show_bounds']])]
    falloff_block=[]
    if 'falloff' in folders:
        f=content('falloff');shape_only=('fall_region','fall_axes','fall_center_mode','fall_center','fall_radius_mode','fall_radius')
        if FALLMASK:
            for n_ in shape_only:also_hide(f[n_],'{ fall_shape == 2 }')                                  # the Mask shape has no centre, reach or region of its own
        falloff_block=heading('FALLOFF')+[f[n] for n in ('fall_on','fall_region','fall_shape')+(('fall_mask_depth','fall_mask_edge','fall_mask_width','fall_mask_level','fall_mask_keep') if FALLMASK else ())+('fall_curve','fall_inner','fall_density','fall_scale')]+[details('ui_falloff','Falloff Details',[f[n] for n in ('fall_axes','fall_center_mode','fall_center','fall_radius_mode','fall_radius','fall_seed')],'{ fall_on == 0 }'),f['fall_info']]
        if not SCATTERTAB:layout+=falloff_block
    # ---- Look
    transform=content('transform');rnd=content('randomize')
    look=heading('INDIVIDUAL INSTANCES')+[transform['base_rotation'],transform['base_scale']]+heading('VARIATION')+[t for n,t in rnd.items() if n!='scale_nonuniform']+[details('ui_variation','Variation Details',[rnd['scale_nonuniform']])]
    if 'noise' in folders and PROXYVIEW:look+=heading('NOISE POSITIONAL SHIFT' if MASKNOISE else 'NOISE')+list(folders['noise'].parmTemplates())                                  # v1.24.0 (before: the Layout tab, after the Rows)
    if 'mask' in folders:
        stage_names=['mstage_on','mstage_name','mstage_res','mstage_info'] if MASKSTAGE else [];up_names=['mup_name','mup_combine','mup_outside','mup_info','mup_find','mup_ask'] if MASKSTAGE else []
        m=content('mask');main=['mask_source']+(['mask_noise_type'] if MASKNOISE else [])+['mask_effect']+(['mask_paint_start','mask_paint_clear']+(['mask_paint_fill'] if MASKFULL else [])+(['mask_hpaint_start','mask_hpaint_finish','mask_hpaint_clear'] if HPAINT else [])+['mask_brush_op','mask_brush_radius','mask_brush_strength','mask_brush_feather','mask_brush_value']+(['mask_brush_bg'] if MASKFULL else []) if MASKPAINT else [])+['mask_noise_freq','mask_image','mask_prim','mask_primvar']+up_names+['mask_invert','mask_low','mask_high']+(['mask_gamma'] if MASKPAINT else [])+(['mask_fade_on','mask_fade_width','mask_fade_grow','mask_fade_curve'] if MASKFADE else [])+['mask_minscale']+(['mask_scale_curve_on','mask_scale_curve'] if MASKFADE else [])+['mask_seed','mask_info']
        export_names=['mask_export_path','mask_export_extent','mask_export_res','mask_export_go','mask_bake_go','mask_save_go','mask_load_go'] if MASKEXPORT else []
        detail=[n for n in m if n not in main and n not in export_names+['mask_export_info']+stage_names+up_names]
        mviz=[hide_when(hou.MenuParmTemplate('mask_viz','Visualize',('0','1','2','3'),('Off','On the Scattering Surface','On the Instances','Both'),help='Show the mask weight (after Invert and Low / High) as colour, blue 0 to yellow 1: on dots over the scattering surface (Surface, Paint, Cluster and Area modes) and / or on the instances. Guide purpose, never rendered. More choices (Field Stack, Position Noise) in the Debugging tab.'),'{ mask_source == 0 }')] if PROXYVIEW else []
        mask_block=heading('MASK')+[m[n] for n in main[:-1]]+mviz+[details('ui_mask','Mask Details',[m[n] for n in detail],'{ mask_source == 0 }')]+([details('ui_maskexport','Save, Cache And Export',[m[n] for n in export_names]+[m['mask_export_info']]+[m[n] for n in stage_names],'{ mask_source == 0 }')] if MASKEXPORT else [])+[m['mask_info']]
    else:mask_block=[]
    if 'fieldstack' in folders:
        f=content('fieldstack');field_block=heading('FIELD STACK')+[f['fields'],f['field_effect'],f['field_minscale'],f['field_seed'],f['field_info']]
    else:field_block=[]
    blast_block=[]
    if 'blast' in folders:
        b=content('blast');blast_block=heading('BLAST')+[b[n] for n in ('blast_on','blast_select','blast_ids','blast_random','blast_seed','blast_shape','blast_center','blast_radius','blast_size','blast_rotate','blast_height','blast_sides','blast_points','blast_inner','blast_blobs','blast_spread','blast_threshold','blast_blobseed','blast_proto','blast_pick_go','blast_pick_op','blast_picked','blast_pick_all','blast_pick_clear','blast_invert','blast_action','blast_move','blast_rot','blast_scale','blast_pivot','blast_pivotpos','blast_info')]
    if SCATTERTAB:layout+=mask_block+field_block+falloff_block+blast_block                                          # v1.32.0: the Scatter tab holds the Mask, the Field Stack and the Falloff (in the order they work)
    else:look+=mask_block+field_block
    # ---- Spacing
    spacing=[]
    if 'overlap' in folders:
        o=content('overlap');hint_text='Keep instances apart from each other and out of geometry.'
        spacing=hint(hint_text)+heading('SEPARATION')+[o['overlap_mode'],o['overlap_priority'] if 'overlap_priority' in o else None,o['overlap_size'],o['overlap_radius'],o['overlap_tolerance'],o['overlap_axes'],
            details('ui_solver','Solver Settings',[o['overlap_iterations'],o['overlap_strength']],'{ overlap_mode != 2 }')]
        spacing=[t for t in spacing if t is not None]
        if 'avoid_mode' in o:spacing+=heading('AVOID GEOMETRY')+[o['avoid_mode'],o['avoid_prim'],o['avoid_margin'],o['avoid_axes'],o['avoid_iterations']]
        spacing+=[o['overlap_info']]
    # ---- Settle
    settle=[]
    if 'physics' in folders:
        p=content('physics')
        settle=hint('Let the instances fall into place with real physics, then freeze the result.')+pick('physics','phys_on','phys_status','phys_spawn','phys_bake','phys_drop','phys_stack','phys_seed','phys_duration','phys_quality')+[
            details('ui_forces','Material & Forces',pick('physics','phys_gravity','phys_density','phys_friction','phys_bounce','phys_drag')),
            details('ui_collision','Collision Settings',pick('physics','phys_ground','phys_ground_height','phys_colliders')),
            details('ui_cache','Cache Settings',pick('physics','phys_cachedir','phys_strict','phys_clear','phys_cache_rev'))]
    # ---- Animate
    animate=(hint('Reveal the instances over time: they grow or rise in a sweep across the layout.')+list(grow_templates())) if GROW else []
    optimize=[]
    if CAMERA:
        o2=content('optimize');optimize=hint('Hide or simplify instances by camera distance, and write extra data for shaders.')+heading('CAMERA')+[o2[n] for n in ('cam_on','cam_prim','cam_frustum','cam_margin','cam_behind','cam_behind_keep','cam_distcull','cam_maxdist','cam_densityon','cam_dnear','cam_dfar','cam_dmin','cam_seed')]
        optimize+=heading('LEVEL OF DETAIL')+[o2[n] for n in ('cam_lod','lod_by','lod_d1','lod_d2','lod_d3','lod_s1','lod_s2','lod_s3')]+[o2['cam_info'],o2['cam_frame']]
        if LODGEN:optimize+=heading('LOD GENERATOR')+[o2[n] for n in ('lodg_on','lodg_1','lodg_2','lodg_3','lodg_min','lodg_info')]
        optimize+=heading('PRIMVARS')+[o2[n] for n in ('pv_id','pv_proto','pv_random','pv_mask','pv_density','pv_cluster')+(('pv_biome',) if BIOME else ())+(('pv_srcid','pv_copy') if IMPORTED else ())+('pv_lod','pv_seed')]
    finish=[];export=[]
    if FINISH:
        f2=content('finish');finish=hint('Fix single instances by hand and look inside the result.' if NEWTABS else 'Fix single instances by hand, look inside the result, and write it out.')+heading('INSTANCE OVERRIDES')+([f2['ovr_pick']] if PICK else [])+[f2['overrides'],f2['ovr_info'],f2['ovr_clear']]
        finish+=(heading('DISPLAY')+[f2['view_mode']] if VIEWMODE else [])+(heading('VISUALIZE')+[f2[n] for n in ('viz_target','viz_what','viz_style','viz_res','viz_count','viz_palette','viz_ramp','viz_range','viz_opacity')] if PROXYVIEW else [])+heading('DEBUG')+[f2[n] for n in ('dbg_on','dbg_generated','dbg_rejected','dbg_color','dbg_axes','dbg_radius','dbg_centres','dbg_size')]
        if NEWTABS:export=hint('Write the result out and see what this node stores.')+heading('EXPORT USD')+[f2['export_path'],f2['export_usd']]+heading('CACHE')+[f2['cache_info']]
        else:finish+=heading('EXPORT AND CACHE')+[f2['export_path'],f2['export_usd'],f2['cache_info']]
    tabs=[tab('tab_source','Prototypes' if NEWTABS else 'Source',source),tab('tab_layout','Scatter' if SCATTERTAB else 'Layout',layout),tab('tab_look','Variation' if NEWTABS else 'Look',look)]
    if MIRROR:
        mc=content('mirror');tabs.append(tab('tab_mirror','Mirror',hint('Mirror the finished scatter: planes, radial and kaleidoscope, any number of times.')+[mc['mirror_on'],mc['mirror_ops'],mc['mirror_info'],details('ui_mirror','Mirror Safety',[mc['mirror_max']])]))
    if spacing:tabs.append(tab('tab_spacing','Spacing',spacing))
    if settle:tabs.append(tab('tab_settle',PHYS_TAB,settle))
    if animate:tabs.append(tab('tab_animate','Animate',animate))
    if EDITMODE:
        e2=content('finish');tabs.append(tab('tab_edit','Edit',hint('Select instances in the viewport and move, rotate, scale or delete them, like the Edit mode of Arraytron Stamp.')+[e2[n] for n in ('edit_ids','edit_data','edit_go','edit_info')]+heading('SELECTION')+[e2[n] for n in ('edit_all','edit_none','edit_invert')]+heading('EDITS')+[e2[n] for n in ('edit_on','edit_live','edit_delete','edit_reset','edit_restore','edit_clear')]))
    if LOOKDEV:
        l2=content('lookdev');tabs.append(tab('tab_lookdev','Lookdev',hint('Materials on the finished scatter: a material per prototype or for all, and values that vary per instance inside the material network.')+[l2['lk_on'],l2['lk_info']]+heading('MATERIAL ASSIGNMENT')+[l2['lk_mats']]+heading('PER-INSTANCE VARIATION')+[l2['lk_vars']]))
    if optimize:tabs.append(tab('tab_optimize','Optimize',optimize))
    if finish:tabs.append(tab('tab_finish','Debugging' if NEWTABS else 'Finish',finish))
    if export:tabs.append(tab('tab_export','Export',export))
    ng=hou.ParmTemplateGroup()
    def hide_all(folder):
        """Hide everything in a tab (a tab itself cannot carry a condition, but Houdini does not show a tab whose parameters are all hidden)."""
        items=[]
        for p in folder.parmTemplates():
            if p.type()==hou.parmTemplateType.Folder:hide_all(p)
            old=p.conditionals().get(hou.parmCondType.HideWhen,'');p.setConditional(hou.parmCondType.HideWhen,(old+' ' if old else '')+'{ mode >= 0 }');items.append(p)
        folder.setParmTemplates(items)
    def leaves(folder):
        for p in folder.parmTemplates():
            if p.type()==hou.parmTemplateType.Folder and p.folderType() in (hou.folderType.Simple,hou.folderType.Collapsible,hou.folderType.Tabs):
                for q in leaves(p):yield q
            else:yield p
    for t in tabs:
        if STAMP and t.name() in ('tab_look','tab_spacing','tab_settle','tab_animate'):
            for p in leaves(t):p.hide(True);ng.append(p)                                                  # Arraytron Stamp: no such tab; its parameters stay (the network reads them) but are hidden, outside any tab
            continue
        ng.append(t)
    return ng

def parms():
    g=base.parms(True,True)           # v0.21 layout: Line/Area/Grid, Bounds Transform with Scale Instances, Instance Transform, Randomize
    g.replace('source',source_folder())
    if VARIATION:g.replace('randomize',randomize_folder())
    if CIRCLE:
        g.replace('distribution',hou.FolderParmTemplate('distribution','Distribution',folder_type=hou.folderType.Simple,parm_templates=(
            hou.MenuParmTemplate('mode','Distribution Mode',('0','1','2','3'),('Line','Area','Grid / Matrix','Circle / Radial')),)))
        circle=circle_folder();circle.setConditional(hou.parmCondType.HideWhen,'{ mode != 3 }')
        g.insertAfter('grid',circle)
    if CURVE:
        names=['Line','Area','Grid / Matrix','Circle / Radial','Curve']+(['Surface'] if SURFACE else [])+(['Paint'] if PAINT else [])+(['Cluster'] if CLUSTER else [])+(['Imported Points'] if IMPORTED else [])+([('Place (retired)' if NOPLACE else 'Instance Place')] if PLACE else [])+(['Biome'] if BIOME else [])      # v1.31.0: the Place mode is retired (use Arraytron Stamp); its menu slot stays so Biome keeps mode 10, the palette skips it
        mode=hou.MenuParmTemplate('mode','Distribution Mode',tuple(str(i) for i in range(len(names))),tuple(names),default_value=9 if STAMP else 0)
        if STAMP:mode.setConditional(hou.parmCondType.HideWhen,'{ mode >= 0 }')                                      # Arraytron Stamp is always in Instance Place mode
        extra=()
        g.replace('distribution',hou.FolderParmTemplate('distribution','Distribution',folder_type=hou.folderType.Simple,parm_templates=(mode,)+extra))
        curve=curve_folder();curve.setConditional(hou.parmCondType.HideWhen,'{ mode != 4 }');g.insertAfter('circle',curve)
        if SURFACE:
            surface=surface_folder();surface.setConditional(hou.parmCondType.HideWhen,'{ mode != 5 }');g.insertAfter('curve',surface)
        if PAINT:
            paint=paint_folder();paint.setConditional(hou.parmCondType.HideWhen,'{ mode != 6 }');g.insertAfter('surface',paint)
        if CLUSTER:
            cluster=cluster_folder();cluster.setConditional(hou.parmCondType.HideWhen,'{ mode != 7 }');g.insertAfter('paint',cluster)
        if IMPORTED:
            imported=imported_folder();imported.setConditional(hou.parmCondType.HideWhen,'{ mode != 8 }');g.insertAfter('cluster',imported)
        if PLACE:
            place=place_folder();place.setConditional(hou.parmCondType.HideWhen,'{ mode != 9 }');g.insertAfter('imported',place)
        if BIOME:
            biome=biome_folder();biome.setConditional(hou.parmCondType.HideWhen,'{ mode != 10 }');g.insertAfter('place' if PLACE else 'imported',biome)
    if MASK:g.insertAfter('randomize',mask_folder())
    if FIELDS:g.insertAfter('mask',fields_folder())
    if OVERLAP:g.insertAfter('fieldstack' if FIELDS else 'mask',overlap_folder())
    if FALLOFF:g.append(falloff_folder())
    if BLAST:g.append(blast_folder())
    if MIRROR:g.append(mirror_folder())
    if LOOKDEV:g.append(lookdev_folder())
    if ROWS:g.append(rows_folder())
    if NOISE:g.append(noise_folder())
    if COPYSET:g.append(copy_folder())
    if PHYSICS:g.append(physics_folder())
    if CAMERA:g.append(optimize_folder())
    if FINISH:g.append(finish_folder())
    if UI:g=ui_layout(g)
    return g

def wrangle(parent,name,filename,run_over):
    n=parent.createNode('attribwrangle',name)
    n.parm('class').set(run_over)
    n.parm('snippet').set((VEX/filename).read_text())
    return n

def set_dialog_script(definition):
    """Input labels and the viewport handle binding live in the DialogScript."""
    section=definition.sections()['DialogScript']
    text=section.contents()
    for index,label in enumerate(INPUT_LABELS,1):
        text,count=re.subn(r'^\s*inputlabel\s+%d\s+.*$'%index,'    inputlabel\t%d\t"%s"'%(index,label),text,flags=re.M)
        assert count==1,('inputlabel',index)
    section.setContents(text)
    if not GIZMO:base.bind_viewport_handle(definition)                  # v1.30.1: the viewer state owns the gizmo (Show Gizmo)

def add_viewer_state(definition):
    """Embed the Arraytron Paint Python Viewer State (the same sections Houdini's own Interactive tab writes)."""
    state='arraytron_paint_'+LABEL.replace('.','')
    code=(ROOT/'src/arraytron_paint_state.py').read_text().replace("STATE_NAME='arraytron_paint'","STATE_NAME=%r"%state).replace("GIZMO_HANDLE=False","GIZMO_HANDLE=%s"%bool(GIZMO),1)
    definition.addSection('ViewerStateModule',code);definition.addSection('DefaultState',state);definition.addSection('ViewerStateName.orig',state)
    definition.addSection('ViewerStateInstall',"__import__('viewerstate.utils', fromlist=[None]).register_pystate_embedded(kwargs['type'])")
    definition.addSection('ViewerStateUninstall',"__import__('viewerstate.utils', fromlist=[None]).unregister_pystate_embedded(kwargs['type'])")
    for name in ('ViewerStateModule','ViewerStateInstall','ViewerStateUninstall'):
        definition.setExtraFileOption(name+'/IsPython',True);definition.setExtraFileOption(name+'/IsScript',True)
    definition.setExtraFileOption('ViewerStateInstall/IsViewerState',True);definition.setExtraFileOption('ViewerStateUninstall/IsViewerState',True)
    definition.setExtraFileOption('ViewerStateName.orig/IsPython',True);definition.setExtraFileOption('ViewerStateName.orig/IsExpr',False)

def add_mode_palette(definition):
    """The Mode Palette widget (src/arraytron_modepanel.py) with the icons of tools/make_mode_icons.py filled in, as the HDA section ModePalette.py (run by src/arraytron_modepalette.py)."""
    sys.path.insert(0,str(ROOT/'tools'))
    import make_mode_icons
    icons={}
    for key in make_mode_icons.KEYS:
        for state in ('on','off'):icons['%s_%s'%(key,state)]=(make_mode_icons.OUT/('Mode_%s_%s.svg'%(key,state))).read_text(encoding='utf8')
    text=(ROOT/'src'/'arraytron_modepanel.py').read_text(encoding='utf8')
    assert 'ICONS = {}' in text
    text=text.replace('ICONS = {}','ICONS = '+repr(icons),1)
    if LIBRARY:text+=(ROOT/'src/arraytron_library.py').read_text(encoding='utf8')+(ROOT/'src/arraytron_libpanel.py').read_text(encoding='utf8')
    definition.addSection('ModePalette.py',text)

def set_icon(definition):
    """Embed icon/Arraytron-Clean.svg in the HDA as the section Icon.svg and point the type's icon at it (opdef:), so the HDA needs no external file."""
    definition.addSection('Icon.svg',(ROOT/'icon'/'Arraytron-Clean.svg').read_text(encoding='utf8'))
    definition.setIcon('opdef:/'+definition.nodeType().nameWithCategory()+'?Icon.svg')

def module_text():
    text=(ROOT/'src/arraytron_module.py').read_text()
    if PHYSICS:text+='\n\n# ---- Physics Settle (src/arraytron_physics.py)\n'+(ROOT/'src/arraytron_physics.py').read_text()
    if CURVE:text+='\n\n# ---- Curve and Surface Scatter (src/arraytron_scatter.py)\n'+(ROOT/'src/arraytron_scatter.py').read_text()
    if MASK:text+='\n\n# ---- Mask pipeline (src/arraytron_mask.py)\n'+(ROOT/'src/arraytron_mask.py').read_text()
    if OVERLAP:text+='\n\n# ---- No Overlap (src/arraytron_overlap.py)\n'+(ROOT/'src/arraytron_overlap.py').read_text()
    if GROW:text+='\n\n# ---- Grow animation (src/arraytron_grow.py)\n'+(ROOT/'src/arraytron_grow.py').read_text()
    if PAINTENG:text+='\n\n# ---- Arraytron BrushCore 2.0 (src/brushcore.py, shared with Arraytron Stamp)\n'+(ROOT/'src/brushcore.py').read_text()
    if PAINT:text+='\n\n# ---- Viewport brush (src/arraytron_paint.py)\n'+(ROOT/'src/arraytron_paint.py').read_text()
    if FIELDS:text+='\n\n# ---- Field Stack (src/arraytron_fields.py)\n'+(ROOT/'src/arraytron_fields.py').read_text()
    if FALLOFF:text+='\n\n# ---- Falloff (src/arraytron_falloff.py)\n'+(ROOT/'src/arraytron_falloff.py').read_text()
    if BLAST:text+='\n\n# ---- Blast (src/arraytron_blast.py)\n'+(ROOT/'src/arraytron_blast.py').read_text()
    if MIRROR:text+='\n\n# ---- Mirror (src/arraytron_mirror.py)\n'+(ROOT/'src/arraytron_mirror.py').read_text()
    if ROWS:text+='\n\n# ---- Rows (src/arraytron_rows.py)\n'+(ROOT/'src/arraytron_rows.py').read_text().replace('ROWS_WRAP=False','ROWS_WRAP=%s'%STAGWRAP,1)
    if TESTSETUP:text+='\n\n# ---- Test setup (src/arraytron_testsetup.py)\n'+(ROOT/'src/arraytron_testsetup.py').read_text()
    if MASKNOISE:text+='\n\n# ---- Mask noise types (src/arraytron_noises.py)\n'+(ROOT/'src/arraytron_noises.py').read_text()
    if COPYSET:text+='\n\n# ---- Copy settings (src/arraytron_copy.py)\n'+(ROOT/'src/arraytron_copy.py').read_text()
    if BIOME:text+='\n\n# ---- Biome (src/arraytron_biome.py)\n'+(ROOT/'src/arraytron_biome.py').read_text()
    if CLUSTER:text+='\n\n# ---- Clustering (src/arraytron_cluster.py)\n'+(ROOT/'src/arraytron_cluster.py').read_text()
    if CAMERA:text+='\n\n# ---- Camera, LOD and primvars (src/arraytron_camera.py)\n'+(ROOT/'src/arraytron_camera.py').read_text()
    if LODGEN:text+='\n\n# ---- LOD generator (src/arraytron_lodgen.py)\n'+(ROOT/'src/arraytron_lodgen.py').read_text().replace('LODGEN_MATERIALS=False','LODGEN_MATERIALS=%s'%LODMAT,1)
    if H205:text+='\n\n# ---- Houdini 20.5 / 21 support (src/arraytron_h205.py)\n'+(ROOT/'src/arraytron_h205.py').read_text()
    if IMPORTED:text+='\n\n# ---- Imported points (src/arraytron_imported.py)\n'+(ROOT/'src/arraytron_imported.py').read_text()
    if FINISH:text+='\n\n# ---- Manual overrides (src/arraytron_overrides.py)\n'+(ROOT/'src/arraytron_overrides.py').read_text()+'\n\n# ---- Production finishing (src/arraytron_finish.py)\n'+(ROOT/'src/arraytron_finish.py').read_text()
    if PICK:text+='\n\n# ---- Pick Instance (src/arraytron_pick.py)\n'+(ROOT/'src/arraytron_pick.py').read_text()
    if LOOKDEV:text+='\n\n# ---- Lookdev (src/arraytron_lookdev.py)\n'+(ROOT/'src/arraytron_lookdev.py').read_text()
    if EDITMODE:text+='\n\n# ---- Select and Edit Instances (src/arraytron_edit.py)\n'+(ROOT/'src/arraytron_edit.py').read_text()
    if PLACE:text+='\n\n# ---- Instance Place (src/arraytron_place.py)\n'+(ROOT/'src/arraytron_place.py').read_text()
    if STAMP:text+='\n\n# ---- Stamp Gallery panel (src/arraytron_gallery.py)\n'+(ROOT/'src/arraytron_gallery.py').read_text().replace("GALLERY_TYPE='arraytron::stamp::0.1.0'","GALLERY_TYPE='%s'"%TYPE,1)
    if MODEPAL:text+='\n\n# ---- Mode Palette opener (src/arraytron_modepalette.py)\n'+(ROOT/'src/arraytron_modepalette.py').read_text()
    if LIBRARY:text+=(ROOT/'src/arraytron_library.py').read_text()
    if PROTOIMPORT:text+='\n\n# ---- Prototype sockets (src/proto_import.py)\n'+(ROOT/'src/proto_import.py').read_text()
    if BIOMEX:text+=(ROOT/'src/arraytron_biome_presets.py').read_text()
    if BIOMEMAP:text+=(ROOT/'src/arraytron_biomemap.py').read_text()
    if MASKPAINT:text+=(ROOT/'src/arraytron_maskpaint.py').read_text()
    if HPAINT:text+=(ROOT/'src/arraytron_hpaint.py').read_text()
    if MASKEXPORT:text+=(ROOT/'src/arraytron_maskexport.py').read_text()
    if MASKSTAGE:text+='\n\n# ---- Saved masks (src/arraytron_maskstage.py)\n'+(ROOT/'src/arraytron_maskstage.py').read_text()
    if GROUPS:text+=(ROOT/'src/arraytron_groups.py').read_text()
    return text

def python_sop(parent,name,call):
    node=parent.createNode('python',name)
    node.parm('python').set('asset=hou.pwd().parent().parent()\nasset.hdaModule().%s(hou.pwd().geometry(),asset)\n'%call)
    return node

def physics_network(inst,assignment):
    """Insert the physics branch behind PROTOTYPE_ASSIGNMENT; returns the node that feeds OUT_POINTS."""
    world=wrangle(inst,'PHYSICS_WORLD','physics_world.vfl',2);world.setInput(0,assignment)
    spawn=python_sop(inst,'PHYSICS_SPAWN','sop_spawn');spawn.setInput(0,world)
    apply_=python_sop(inst,'PHYSICS_APPLY','sop_apply');apply_.setInput(0,spawn)
    switch=inst.createNode('switch','PHYSICS_SWITCH');switch.setInput(0,assignment);switch.setInput(1,apply_)
    switch.parm('input').setExpression('ch("../../phys_on")',hou.exprLanguage.Hscript)
    # simulation branch: only cooked by Simulate & Cache
    colliders=python_sop(inst,'PHYSICS_COLLIDERS','sop_colliders')
    proxies=python_sop(inst,'PHYSICS_PROXIES','sop_proxies');proxies.setInput(0,spawn)
    solver=inst.createNode('rbdbulletsolver','PHYSICS_SOLVER');solver.setInput(0,proxies);solver.setInput(3,colliders)
    plan=lambda name:'detail("../PHYSICS_PROXIES","plan_%s",0)'%name
    def expr(name,text):
        if solver.parm(name) is not None:solver.parm(name).setExpression(text,hou.exprLanguage.Hscript)        # ground_margin does not exist in Houdini 20.5 / 21
    solver.parm('startframe').set(1)
    expr('useground','ch("../../phys_ground")');expr('ground_posy','ch("../../phys_ground_height")')
    for name in ('margin','collision_margin','ground_margin'):expr(name,plan('margin'))
    expr('substeps','fit01(clamp(($F-1-%s)/12,0,1),%s,%s)'%(plan('fall_frames'),plan('substeps'),plan('substeps_late')))     # many substeps while the stones fall, fewer once the pile only shuffles
    expr('numiteration',plan('iters'))
    expr('density','ch("../../phys_density")');expr('friction','ch("../../phys_friction")');expr('bounce','ch("../../phys_bounce")')
    expr('gravityy','-ch("../../phys_gravity")')
    expr('adddrag','ch("../../phys_drag") > 0');expr('drag_airresist','ch("../../phys_drag")')
    for name in ('ground_friction','collision_friction','ground_bounce','collision_bounce'):solver.parm(name).set(1)
    solver.parm('collision_bullet_georep').set('concave')
    expr('bullet_linear_sleep_threshold',plan('vtol'));expr('bullet_angular_sleep_threshold',plan('wtol'))
    return switch

def build():
    hou.hipFile.clear(suppress_save_prompt=True)
    stage=hou.node('/stage')
    source=stage.createNode('sopcreate','demo_crate')
    source.parm('pathprefix').set('/World/Props/Crate')
    sop=source.node('sopnet/create')
    for c in sop.children(): c.destroy()
    box=sop.createNode('box','crate');box.parmTuple('size').set((0.55,0.55,0.55))
    out=sop.createNode('output','output0');out.setInput(0,box);out.setDisplayFlag(True)
    asset=stage.createNode('subnet','Arraytron');asset.setInput(0,source)
    asset.setParmTemplateGroup(parms())
    for c in asset.children():c.destroy()
    # The Python module must exist before the network cooks, so package first and build inside the asset.
    asset=asset.createDigitalAsset(name=TYPE,hda_file_name=str(HDA),description='Arraytron Stamp' if STAMP else 'Arraytron',min_num_inputs=0 if TESTSETUP else 1,max_num_inputs=4)
    definition=asset.type().definition()
    definition.addSection('PythonModule',module_text())
    hou.hda.reloadFile(str(HDA))
    asset=hou.node('/stage/Arraytron');definition=asset.type().definition()
    asset.allowEditingOfContents()
    indirect=asset.indirectInputs()
    # --- SOURCE_RESOLVER side
    merge=asset.createNode('merge','merge_inputs')
    for k,node in enumerate(indirect[:4]):merge.setInput(k,node)
    if TESTSETUP:                                                    # v1.25.1: the built-in test ground, a flat plane that lives in the HDA (section builtin_ground.usda), added to the stream by Built-in Test Ground
        ground=asset.createNode('pythonscript','TEST_GROUND');ground.parm('python').set((ROOT/'src/test_ground.py').read_text().replace('GROUND_AUTO=True','GROUND_AUTO=%s'%GROUNDAUTO,1));merge.setInput(4,ground)
    previous=merge
    for k in range(SOP_SLOTS):
        stager=asset.createNode('sopimport','sop_stage_%d'%(k+1));stager.setInput(0,previous)
        stager.parm('soppath').setExpression('hou.pwd().parent().hdaModule().sop_slot(hou.pwd().parent(),%d)[1]'%k,hou.exprLanguage.Python)
        stager.parm('pathprefix').setExpression('(lambda m,a:(m.staged_path(a,m.sop_slot(a,%d)[0]) if m.sop_slot(a,%d)[0] else "/_arraytron_unused_%d"))(hou.pwd().parent().hdaModule(),hou.pwd().parent())'%(k,k,k),hou.exprLanguage.Python)
        previous=stager
    resolver=asset.createNode('pythonscript','SOURCE_RESOLVER');resolver.setInput(0,previous)
    resolver.parm('python').set((ROOT/'src/source_resolver.py').read_text())
    source=resolver
    if LODGEN:
        source=asset.createNode('pythonscript','LOD_GENERATOR');source.setInput(0,resolver);source.parm('python').set((ROOT/'src/lod_generate.py').read_text())
    # --- USD_COMPILER (native PointInstancer; SOP stages inside)
    if H205:
        # Houdini 20.5 / 21: the older instancer LOP. Prototypes come from the second input (PROTO_STAGE) at flat top-level paths, are picked per
        # point by the string attribute protopath, and PROTO_NORMALIZE restores the bank order afterwards (src/arraytron_h205.py explains why).
        proto_stage=asset.createNode('pythonscript','PROTO_STAGE');proto_stage.setInput(0,source);proto_stage.parm('python').set((ROOT/'src/proto_stage_h205.py').read_text())
        inst=asset.createNode('instancer','USD_COMPILER');inst.setInput(0,source);inst.setInput(1,proto_stage)
        inst.parm('primpath').setExpression('chs("../outputpath")',hou.exprLanguage.Hscript)
        inst.parm('method').set('pointinstancer');inst.parm('transformsourcemode').set('intsop')
        inst.parm('protosourcemode').set('second')
        inst.parm('protopattern').setExpression('" ".join(hou.pwd().parent().hdaModule().flat_paths(hou.pwd().parent()))',hou.exprLanguage.Python)
        inst.parm('protoreftype').set('prim');inst.parm('hideprotosourceprims').set(0)
        inst.parm('protoindexsrc').set('pathattr');inst.parm('pathattr').set('protopath')
        inst.parm('attribs').set('')
        if CAMERA:inst.parm('attribs').setExpression('hou.pwd().parent().hdaModule().primvar_attribs(hou.pwd().parent())',hou.exprLanguage.Python)
    else:
        inst=asset.createNode('pointinstancer','USD_COMPILER');inst.setInput(0,source)
        inst.parm('primpath').setExpression('chs("../outputpath")',hou.exprLanguage.Hscript)
        inst.parm('protosourcemode').set('first')
        inst.parm('protopattern').setExpression('hou.pwd().parent().hdaModule().pattern(hou.pwd().parent())',hou.exprLanguage.Python)
        inst.parm('createprotoarea').set(1);inst.parm('hideprotosourceprims').set(1)
        inst.parm('protodestrootprim').setExpression('chs("../outputpath") + "/Prototypes"',hou.exprLanguage.Hscript)
        inst.parm('protoreftype').set('prim')
        inst.parm('importsoppoints').set(1);inst.parm('sopsourcemode').set('intsop')
        inst.parm('newprotoindexsrc').set('intattr');inst.parm('newintattr').set('protoindex')
        inst.parm('updateinstancemode').set('overwrite');inst.parm('existingprototypemode').set('overwrite')
        inst.parm('existingprotoindexsrc').set('intattr');inst.parm('existingintattr').set('protoindex')
        inst.parm('attribs').set('')
        if CAMERA:inst.parm('attribs').setExpression('hou.pwd().parent().hdaModule().primvar_attribs(hou.pwd().parent())',hou.exprLanguage.Python)
        if GROW:inst.parm('importinvisids').setExpression('1 - ch("../grow_on")',hou.exprLanguage.Hscript)        # the importer writes an EMPTY invisibleIds that would hide the ones Grow lists; unchanged output while Grow is off
    for c in inst.children():c.destroy()
    generators=[wrangle(inst,'generate_line','line.vfl',0),wrangle(inst,'generate_area','area.vfl',0),wrangle(inst,'generate_grid','grid.vfl',0)]
    if CIRCLE:generators.append(wrangle(inst,'generate_circle','circle.vfl',0))
    if CURVE:generators.append(python_sop(inst,'generate_curve','sop_curve'))
    if SURFACE:generators.append(python_sop(inst,'generate_surface','sop_surface'))
    if PAINT:generators.append(python_sop(inst,'generate_paint','sop_paint'))
    if CLUSTER:generators.append(python_sop(inst,'generate_cluster','sop_cluster'))
    if IMPORTED:
        source=inst.createNode('object_merge','imported_source');source.parm('numobj').set(1);source.parm('objpath1').setExpression("(lambda a:a.evalParm('imp_sop') if a.evalParm('imp_source')==0 else '')(hou.pwd().parent().parent())",hou.exprLanguage.Python)
        imported_sop=python_sop(inst,'generate_imported','sop_imported');imported_sop.setInput(0,source);generators.append(imported_sop)
    if PLACE:generators.append(python_sop(inst,'generate_place','sop_place'))
    if BIOME:generators.append(python_sop(inst,'generate_biome','sop_biome'))
    switch=inst.createNode('switch','DISTRIBUTION_GENERATOR')
    for index,generator in enumerate(generators):switch.setInput(index,generator)
    switch.parm('input').setExpression('ch("../../mode")',hou.exprLanguage.Hscript)
    after=switch
    if ROWS:
        rows=python_sop(inst,'ROWS','sop_linerows');rows.setInput(0,switch);after=rows                      # Line / Circle / Curve: several rows (after the generator, before everything else)
    if NOISE:
        noise=wrangle(inst,'NOISE','noise.vfl',2);noise.setInput(0,after);after=noise                    # position noise on every mode (after the Rows, before the Mask)
    if MASK:
        mask_node=python_sop(inst,'MASK_PROCESSOR','sop_mask');mask_node.setInput(0,after);after=mask_node         # removes points / writes f@maskscale; ids of the survivors are untouched
    if FIELDS:
        stack=python_sop(inst,'FIELD_STACK','sop_fields');stack.setInput(0,after);after=stack         # after the Mask, before Variation: removes points / multiplies f@maskscale; ids of the survivors are untouched
    if FALLOFF:
        fall=python_sop(inst,'FALLOFF','sop_falloff');fall.setInput(0,after);after=fall                # after the Mask and the Field Stack, before Variation: removes points / multiplies f@maskscale; ids of the survivors are untouched
    variation=wrangle(inst,'VARIATION_PROCESSOR','transforms.vfl',2);variation.setInput(0,after)
    assignment=wrangle(inst,'PROTOTYPE_ASSIGNMENT','prototype_assignment.vfl',2);assignment.setInput(0,variation)
    if GROUPS:expand=python_sop(inst,'PROTO_EXPAND','sop_proto_expand');expand.setInput(0,variation);assignment.setInput(0,expand)          # v1.29.0: which bank row every prototype belongs to (a Group Children row has several)
    if OVERLAP:
        overlap=python_sop(inst,'NO_OVERLAP','sop_overlap');overlap.setInput(0,assignment);assignment=overlap        # after the prototype is known: the sizes decide what overlaps
    feed=physics_network(inst,assignment) if PHYSICS else assignment
    if BLAST:
        blast=python_sop(inst,'BLAST','sop_blast');blast.setInput(0,feed);feed=blast                    # v1.33.0: an overall selection, deleted or transformed together, just before the Override Database
    if FINISH:
        ov=python_sop(inst,'OVERRIDES','sop_overrides');ov.setInput(0,feed);feed=ov                    # the Override Database: edits single instances by id, after everything that generates or places them
    if EDITMODE:
        ed=python_sop(inst,'EDITS','sop_edits');ed.setInput(0,feed);feed=ed                    # v1.35.0: the Edit tab, after the Override Database and before Mirror
    if MIRROR:
        mirror=python_sop(inst,'MIRROR','sop_mirror');mirror.setInput(0,feed);feed=mirror                # v1.34.0: the mirror operations, after the Override Database and before Grow
    if GROW:
        grow=python_sop(inst,'GROW','sop_grow');grow.setInput(0,feed);feed=grow                 # last: animates the final transforms by the timeline
    if CAMERA:
        pv=wrangle(inst,'PRIMVARS','primvars.vfl',2);pv.setInput(0,feed);feed=pv                  # last: the per-instance data the PointInstancer may copy to primvars
    if H205:
        pp=python_sop(inst,'PROTO_PATH','sop_protopath');pp.setInput(0,feed);feed=pp                  # last: the per-point prototype path the older instancer picks by
    out=inst.createNode('output','OUT_POINTS');out.setInput(0,feed);out.setDisplayFlag(True)
    compiled=inst
    if H205:
        compiled=asset.createNode('pythonscript','PROTO_NORMALIZE');compiled.setInput(0,inst);compiled.parm('python').set((ROOT/'src/proto_normalize.py').read_text())
    visibility=asset.createNode('configureprimitive','ensure_prototype_visible');visibility.setInput(0,compiled)
    visibility.parm('primpattern').setExpression('chs("../outputpath") + "/Prototypes/*"',hou.exprLanguage.Hscript)
    visibility.parm('setvisibility').set(1);visibility.parm('visibility').set('inherit')
    guide=asset.createNode('pythonscript','bounds_guide');guide.setInput(0,visibility)
    guide.parm('python').set((ROOT/'src'/GUIDE).read_text())
    layout=asset.createNode('xform','transform_distribution');layout.setInput(0,guide)
    layout.parm('setabsolutexform').set(1);layout.parm('xforminworldspace').set(1)
    layout.parm('primpattern').setExpression('chs("../outputpath")',hou.exprLanguage.Hscript)
    for tuple_name in 'trsp':
        for parm,axis in zip(layout.parmTuple(tuple_name),'xyz'):
            expression=f'ch("../bound_{tuple_name}{axis}")'
            if tuple_name=='s':expression=f'if(ch("../bound_scale_instances"), max(0.0001, {expression}), 1)'
            if PHYSICS:expression='if(ch("../phys_on"), %s, %s)'%('1' if tuple_name=='s' else '0',expression)    # Physics Settle bakes the Bounds Transform into the points
            parm.setExpression(expression,hou.exprLanguage.Hscript)
    last=layout
    if CAMERA:
        cam=asset.createNode('pythonscript','camera_optimize');cam.setInput(0,layout);cam.parm('python').set((ROOT/'src/camera_optimize.py').read_text());last=cam
    if LOOKDEV:
        lk=asset.createNode('pythonscript','lookdev');lk.setInput(0,last);lk.parm('python').set((ROOT/'src/lookdev.py').read_text());last=lk                 # v1.35.0: the Lookdev tab, on the finished instancer
    if FINISH:
        dbg=asset.createNode('pythonscript','debug_guide');dbg.setInput(0,last);dbg.parm('python').set((ROOT/'src/debug_guide.py').read_text());last=dbg
    out=asset.createNode('output','OUT_ARRAYTRON');out.setInput(0,last);out.setDisplayFlag(True)
    inst.layoutChildren();asset.layoutChildren()
    usd=asset.stage();errors=(asset.errors(),resolver.errors(),source.errors(),inst.errors(),guide.errors())
    pi=UsdGeom.PointInstancer(usd.GetPrimAtPath('/World/Arraytron')) if usd else None
    if STAMP:assert not any(errors),errors                                      # a new Stamp has nothing placed yet: no instances to count
    else:
        assert pi and len(pi.GetPositionsAttr().Get(hou.frame()))==10,errors
        assert usd.GetPrimAtPath('/World/Arraytron/Bounds_Guide/Bounds'),'bounds guide was not authored'
    definition.setParmTemplateGroup(parms())
    definition.addSection('OnCreated',"node=kwargs['node']\nif node.name().startswith(('instancer','stamp')):\n    node.setName('"+('arraytron_stamp1' if STAMP else 'arraytron1')+"',unique_name=True)\n");definition.setExtraFileOption('OnCreated/IsPython',True)           # a new node is called arraytron1, not instancer1
    if MODEPAL:                                                       # v1.17.0: the mode palette + the parameters, as a Python Panel shown in the Parameters pane (see src/arraytron_modepalette.py)
        hook="try:\n    kwargs['node'].hdaModule().install_parm_panel(kwargs['node'].type())\nexcept Exception as error:\n    print('Arraytron: the mode palette is not available (%s)'%error)\n"
        definition.addSection('OnCreated',definition.sections()['OnCreated'].contents()+hook);definition.addSection('OnLoaded',hook);definition.setExtraFileOption('OnLoaded/IsPython',True)
    if TESTSETUP:                                                     # v1.25.0: the sphere that lives in the HDA, and the hook that makes a new node a test run (interface only)
        definition.addSection('builtin_sphere.usda','#usda 1.0\n(\n    defaultPrim = "Sphere"\n    upAxis = "Y"\n)\n\ndef Xform "Sphere" (\n    kind = "component"\n)\n{\n    def Sphere "Geom"\n    {\n        double radius = 0.5\n        color3f[] primvars:displayColor = [(0.35, 0.6, 1.0)]\n    }\n}\n')
        hook2="if hou.isUIAvailable():\n    try:\n        if not kwargs['node'].hdaModule().test_setup(kwargs['node']):print('Arraytron: the test setup was skipped (the node is not new: an input is wired or the mode / Prototype 1 are not at their defaults). The button Start From Test Setup does it.')\n    except Exception as error:\n        print('Arraytron: the test setup was skipped (%s)'%error)\n"
        if STAMP:hook2=hook2.replace('test_setup(kwargs','stamp_setup(kwargs').replace('the test setup was skipped','the stamp setup was skipped')
        definition.addSection('OnCreated',definition.sections()['OnCreated'].contents()+hook2)
        if GROUNDAUTO:                                                # v1.25.2: wiring an external source into a node that still uses the test ground switches the ground off
            definition.addSection('OnInputChanged',"try:\n    kwargs['node'].hdaModule().test_ground_input_changed(kwargs['node'])\nexcept Exception as error:\n    print('Arraytron: the test ground check after an input change was skipped (%s)'%error)\n");definition.setExtraFileOption('OnInputChanged/IsPython',True)
    if MASKSTAGE:                                                     # v1.38.0: wiring a node below one that saved a mask offers the mask (a window; nothing without the user interface)
        hook3="try:\n    kwargs['node'].hdaModule().mup_input_changed(kwargs['node'])\nexcept Exception as error:\n    print('Arraytron: the upstream mask offer was skipped (%s)'%error)\n"
        definition.addSection('OnInputChanged',(definition.sections()['OnInputChanged'].contents() if 'OnInputChanged' in definition.sections() else '')+hook3);definition.setExtraFileOption('OnInputChanged/IsPython',True)
    definition.addSection('ArraytronVersion',LABEL+(' Prototype Bank, Line/Area/Grid/Circle, Bounds Transform'+(', variation extras' if VARIATION else '')+(', Physics Settle' if PHYSICS else '')+(', Curve' if CURVE else '')+(', Surface Scatter' if SURFACE else '')+(', Mask' if MASK else '')+(', No Overlap' if OVERLAP else '')+(', Grow animation' if GROW else '') if CIRCLE else ' Prototype Bank, Line/Area/Grid, Bounds Transform'))
    definition.addSection('Help','<html><body><h1>Arraytron '+LABEL+'</h1><p>A Solaris instancer: it scatters USD prototypes with a native <b>UsdGeomPointInstancer</b>. Every instance has a <b>stable id</b>, so changing the look, weights or transform never reshuffles the layout.</p>'
        '<h2>Quick start</h2><ol><li>Wire your scene (terrain, curve, models) into the <b>first input</b>; extra models into inputs 2 to 4.</li><li><b>Prototypes</b>: fill the Prototype Bank (a prim path per model).</li><li><b>Layout</b>: pick a Distribution Mode (Line, Area, Grid, Circle, Curve, Surface, Paint, Cluster) and a count.</li><li><b>Variation</b>: switch Randomize on.</li></ol>'
        '<h2>The tabs</h2><ul><li><b>Prototypes</b> Prototype Bank, selection, LOD / proxy prims.</li><li><b>Layout</b> distribution, Move the Layout, painting.</li><li><b>Variation</b> variation, Mask, Field Stack.</li><li><b>Spacing</b> Separation and Avoid Geometry.</li><li><b>Settle</b> Physics Settle.</li><li><b>Animate</b> Grow.</li><li><b>Optimize</b> camera culling, LOD, primvars.</li><li><b>Debugging</b> instance overrides, debug views.</li><li><b>Export</b> USD export and what the node stores.</li></ul>'
        '<p>Documentation: docs/USER_GUIDE.md, docs/INDEX.md, docs/TROUBLESHOOTING.md and docs/CACHING_AND_PIPELINE.md next to the HDA project.</p></body></html>')
    definition.updateFromNode(asset);asset.matchCurrentDefinition()
    set_dialog_script(definition)
    if PAINT:add_viewer_state(definition)
    set_icon(definition)
    if MODEPAL:add_mode_palette(definition)
    print(json.dumps({'hda':str(HDA),'type':TYPE,'errors':asset.errors()},indent=2))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('version',nargs='?',default=versions.CURRENT)
    configure(parser.parse_args().version)
    build()
