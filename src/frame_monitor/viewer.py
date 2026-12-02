"""Generate the current offline HTML and color-coded GLB from the canonical assembly.

Uses current config and assembled CAD solids; never imports a historical build.
Stable outputs: viewer/index.html, COMPLETE_ASSEMBLY.glb and release.json.
"""
from pathlib import Path
import hashlib, json, re
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import trimesh
from .assembly import components
from .config import CONFIG
from .cable import route_metrics

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build_viewer(root):
    root = Path(root)
    out = root / "viewer"
    out.mkdir(parents=True, exist_ok=True)
    release = json.loads((root/"docs/CURRENT_RELEASE.json").read_text())
    version = CONFIG.release
    assert release["release"] == version
    parts = components()
    assert len(parts) == 29, "Expected the 29-component key-integrated assembly"

    scene = trimesh.Scene(base_frame=f"ESP32_CAM_MB_{version}")
    traces, groups_seen = [], set()
    full_face_counts = {}
    labels = {"reference":"Frame and references",
              "reference_cable":"Cable reference",
              "printed":"Printed parts", "hardware":"Metal hardware"}
    for name, shape, color, kind in parts:
        assert shape.isValid(), name
        vertices, triangles = shape.tessellate(.26, .18)
        v = np.asarray([(p.x,p.y,p.z) for p in vertices],dtype=np.float32)
        f = np.asarray(triangles,dtype=np.int32)
        assert len(v)>3 and len(f)>3
        mesh = trimesh.Trimesh(vertices=v,faces=f,process=False)
        rgba = np.array([*[round(float(c)*255) for c in color],255],dtype=np.uint8)
        mesh.visual.vertex_colors = np.tile(rgba,(len(v),1))
        scene.add_geometry(mesh,geom_name=name,node_name=name)
        # Never drop every Nth triangle: skipping faces creates open surfaces
        # and falsely looks like holes in valid knobs, shells and cable meshes.
        # Use the complete tessellation in both HTML and GLB until a verified
        # topology-preserving simplifier is available.
        full_face_counts[name] = int(len(f))
        group=labels.get(kind,kind)
        rgb="rgb("+",".join(str(round(float(x)*255)) for x in color)+")"
        traces.append(go.Mesh3d(
            x=v[:,0],y=v[:,1],z=v[:,2],
            i=f[:,0],j=f[:,1],k=f[:,2],
            name=group,legendgroup=group,showlegend=group not in groups_seen,
            hovertemplate=name+"<extra></extra>",color=rgb,
            # Nominal articulated cable with circular tangent bends.
            visible=True,
            opacity=.68 if name=="ESP32_CAM_MB_provisional_envelope" else 1,
            lighting=dict(ambient=.62,diffuse=.76,specular=.17,roughness=.60)))
        groups_seen.add(group)
    glb=out/"COMPLETE_ASSEMBLY.glb"
    glb.write_bytes(scene.export(file_type="glb"))
    fig=go.Figure(data=traces)
    fig.update_layout(showlegend=False,margin=dict(l=0,r=0,t=8,b=0),paper_bgcolor="#f0f3f6",
        scene=dict(aspectmode="data",dragmode="orbit",
                   camera=dict(eye=dict(x=2.1,y=-2.0,z=1.35)),
                   xaxis=dict(title="X (mm)"),yaxis=dict(title="Y (mm)"),
                   zaxis=dict(title="Z (mm)")),
        legend=dict(title="Tap a group to toggle",groupclick="togglegroup",
                    orientation="h",font=dict(size=11),x=.02,y=1.17,xanchor="left",yanchor="top"))
    html=pio.to_html(fig,include_plotlyjs=True,full_html=True,
        div_id="current-frame-monitor-viewer",default_width="100%",
        default_height="calc(100dvh - 245px)",
        config={"responsive":True,"displaylogo":False,"scrollZoom":True})
    header=f'''<meta name="frame-monitor-release" content="{version}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{version} | ESP32-CAM-MB Interactive 3D Viewer</title>
<style>
html,body{{margin:0;padding:0;font-family:system-ui,sans-serif;background:#edf2f7}}
header{{padding:14px 16px;background:#122b3e;color:white}}
header h1{{font-size:clamp(16px,3vw,23px);margin:0 0 5px}}
header p{{font-size:12px;margin:0;color:#c9d7e3}}
.note{{padding:10px 16px;font-size:12px;background:#fff;border-top:1px solid #d5e0e8}}
button{{border:1px solid #45677d;background:#203f54;color:white;padding:7px 12px;border-radius:6px;cursor:pointer;margin-top:8px}}
nav{{display:flex;flex-wrap:wrap;gap:6px;padding:8px 16px;background:white;border-bottom:1px solid #d5e0e8}}
nav button{{margin:0;background:#edf2f7;color:#233c4d;font-size:12px;border-color:#c5d3de}}
nav button[aria-pressed="false"]{{opacity:.45}}
@media(max-width:600px){{#current-frame-monitor-viewer{{height:calc(100dvh - 285px)!important;min-height:320px}}}}
</style>'''
    banner=(f'<header><h1>{version} · ESP32-CAM-MB · Interactive CAD Viewer</h1>'
            f'<p>{len(parts)} components · Horizontal 4040 · Four joints · '
            f'Four integrated cable clips · millimeters</p><button type="button" id="reset-view">Reset view</button></header>')
    banner += '<nav aria-label="Component visibility">' + ''.join(
        f'<button type="button" class="group-toggle" data-group="{label}" aria-pressed="true">{label}</button>'
        for label in labels.values()) + '</nav>'
    footer=('<div class="note"><b>Controls:</b> drag to orbit · pinch/scroll '
            'to zoom · use group buttons to show/hide parts. Fully offline. '
            '<b>CAD reference only:</b> physical fit and loads unverified.</div>')
    html=html.replace("</head>",header+"</head>",1)
    html=html.replace("<body>","<body>"+banner,1)
    controls = """<script>
const plot=document.getElementById('current-frame-monitor-viewer');
document.getElementById('reset-view').addEventListener('click',function(){
  Plotly.relayout(plot,{'scene.camera':{eye:{x:2.1,y:-2.0,z:1.35}}});
});
document.querySelectorAll('.group-toggle').forEach(function(button){
  button.addEventListener('click',function(){
    const visible=button.getAttribute('aria-pressed')!=='true';
    const indices=plot.data.map((trace,i)=>trace.legendgroup===button.dataset.group?i:-1).filter(i=>i>=0);
    Plotly.restyle(plot,{visible:visible},indices);
    button.setAttribute('aria-pressed',String(visible));
  });
});
</script>"""
    html=html.replace("</body>",footer+controls+"</body>",1)
    viewer=out/"index.html"
    viewer.write_text(html,encoding="utf-8")
    assert "Plotly.newPlot" in html
    assert not re.search(r'<script[^>]+src=["\x27]https?://',html,re.I)
    previews=release["previews"]
    for p in previews: assert (root/p).is_file(),p
    step=root/release["assembly_step"]
    assert step.is_file(),"STEP must be built before viewer"
    meta={"release":version,"canonical_viewer":"viewer/index.html",
          "viewer_glb":"viewer/COMPLETE_ASSEMBLY.glb",
          "source":"src/frame_monitor/assembly.py::components",
          "part_count":len(parts),"component_names":[n for n,*_ in parts],
          "fully_offline":True,"standalone_html":True,
          "plotly_mesh_policy":"all_faces",
          "plotly_face_counts":full_face_counts,
          "reference_cable_default_hidden":False,
          "reference_cable_route":route_metrics(base=30,elbow=-30,pitch=12),
          "previews_sha256":{p:sha(root/p) for p in previews},
          "assembly_step":release["assembly_step"],
          "assembly_step_sha256":sha(step),
          "html_sha256":sha(viewer),"glb_sha256":sha(glb),
          "status":"CAD reference only; physical load and fit unverified"}
    (out/"release.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(f"Generated current {version} 3D viewer, {len(parts)} components")
    return meta
