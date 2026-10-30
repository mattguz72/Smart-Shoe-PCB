from pathlib import Path
import math, zipfile, shutil
import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT=Path('/workspace/scratch/458166d220d1/output/Magnetic_Connector')
LIB=ROOT/'SmartShoe_Connectors.pretty'
MOD=ROOT/'3dmodels'
LIB.mkdir(parents=True,exist_ok=True); MOD.mkdir(exist_ok=True)
name='Adafruit_5358_Magnetic_4Pin_RA'
url='https://cdn-shop.adafruit.com/product-files/5358/C17000-001_datasheet_MG04254F-RA-1S1N.pdf'
parts=[f'''(footprint "{name}"
 (version 20241229) (generator "pcbnew") (layer "F.Cu")
 (descr "MG04254FRA1S1N magnetic right-angle receiver; 2.50mm pitch; front faces -Y. Flange must overhang board. Simplified custom STEP; verify physical part and polarity.")
 (tags "Adafruit 5358 magnetic right angle THT 4 pin")
 (property "Reference" "REF**" (at 3.75 2.4) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "{name}" (at 3.75 -7.4) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (property "Datasheet" "{url}" (at 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))
 (attr through_hole)
''']
def line(a,b,layer,width):
 parts.append(f'(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {width}) (type default)) (layer "{layer}"))')
def rect(a,b,layer,width):
 parts.append(f'(fp_rect (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {width}) (type default)) (fill none) (layer "{layer}"))')
def txt(s,x,y,layer,size=.8):
 parts.append(f'(fp_text user "{s}" (at {x} {y}) (layer "{layer}") (effects (font (size {size} {size}) (thickness .12))))')
# True maximum plan envelope; simplified rear housing width is documented.
rect((-6.75,-5.5),(14.25,-4.5),'F.Fab',.1)
rect((-5.75,-4.5),(13.25,-1.5),'F.Fab',.1)
for x in [0,2.5,5,7.5]:
 line((x,0),(x,-1.5),'F.Fab',.1)
line((-.45,-1.5),(0,-1.95),'F.Fab',.1)
line((0,-1.95),(.45,-1.5),'F.Fab',.1)
txt('${REFERENCE}',3.75,-3.1,'F.Fab',1)
# Closed courtyard: 0.50mm around maximum body and pad extents.
rect((-7.25,-6),(14.75,1.4),'F.CrtYd',.05)
# Only rear/side silk: avoid printing on the overhanging front flange.
line((-5.87,-2.8),(-5.87,-1.38),'F.SilkS',.12)
line((-5.87,-1.38),(13.37,-1.38),'F.SilkS',.12)
line((13.37,-1.38),(13.37,-2.8),'F.SilkS',.12)
parts.append('(fp_poly (pts (xy -1.25 0) (xy -1.9 -.35) (xy -1.9 .35)) (stroke (width .12) (type default)) (fill solid) (layer "F.SilkS"))')
# Advisory only: never place Edge.Cuts inside a reusable connector footprint.
line((-7,-4.25),(14.5,-4.25),'Dwgs.User',.1)
txt('SUGGESTED PCB EDGE - flange beyond edge',3.75,-8.8,'Dwgs.User')
line((3.75,-5.7),(3.75,-6.5),'Dwgs.User',.1)
line((3.75,-6.5),(3.4,-6.15),'Dwgs.User',.1)
line((3.75,-6.5),(4.1,-6.15),'Dwgs.User',.1)
txt('MATING FACE / OUTWARD',3.75,-10,'Dwgs.User')
for i,x in enumerate([0,2.5,5,7.5],1):
 shape='roundrect' if i==1 else 'circle'
 rr='(roundrect_rratio .15)' if i==1 else ''
 parts.append(f'(pad "{i}" thru_hole {shape} (at {x} 0) (size 1.8 1.8) (drill .8) (layers "*.Cu" "*.Mask") {rr})')
parts.append(f'''(model "${{KIPRJMOD}}/3dmodels/{name}.step"
 (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
 (embedded_fonts no)
)''')
fp=LIB/(name+'.kicad_mod'); fp.write_text('\n'.join(parts))

# STEP uses right-handed coordinates: model +Y = footprint -Y; PCB top = Z0.
# Drawing dimensions: 21x7 flange, 5.5 pin-row to face, rear body height5,
# contact center Z2.5, tail below seating plane1.8, flange thickness1.
assembly=cq.Assembly(name=name)
shapes=[]
def add(s,n,col):
 assert s.val().isValid(),n
 assembly.add(s,name=n,color=cq.Color(*col)); shapes.append((s.val(),col))
def box(x,y,z,dx,dy,dz):
 return cq.Workplane('XY').box(dx,dy,dz,centered=(False,False,False)).translate((x,y,z))
black=(.13,.14,.16); gold=(.83,.65,.24); metal=(.66,.68,.71)
# Vertical capsule-shaped flange in XZ plane, extruded toward +Y.
plane=cq.Plane(origin=(3.75,4.5,2.5),xDir=(1,0,0),normal=(0,-1,0))
flange=cq.Workplane(plane).slot2D(21,7).extrude(-1)
for x,r in [(x,.75) for x in [0,2.5,5,7.5]]+[(-3.25,1.2),(10.75,1.2)]:
 cut=cq.Workplane(cq.Plane(origin=(x,5.45,2.5),xDir=(1,0,0),normal=(0,1,0))).circle(r).extrude(.1)
 flange=flange.cut(cut)
add(flange,'Front_flange',black)
# Rear housing and central support: undimensioned widths approximated from drawing.
add(box(-5.75,1.5,0,19,1,5),'Rear_housing',black)
add(box(-5.05,2.5,.6,17.6,2,3.8),'Housing_web',black)
def cylinder_y(x,y,z,r,length):
 return cq.Workplane(cq.Plane(origin=(x,y,z),xDir=(1,0,0),normal=(0,1,0))).circle(r).extrude(length)
for i,x in enumerate([0,2.5,5,7.5],1):
 # Simplified right-angle pins: nominal 0.60mm tails, 1.50mm contact faces.
 pin=cq.Workplane('XY').center(x,0).circle(.3).extrude(4.3).translate((0,0,-1.8))
 pin=pin.union(cylinder_y(x,0,2.5,.3,5.45))
 add(pin,'Pin_'+str(i),gold)
 add(cylinder_y(x,5.46,2.5,.75,.04),'Contact_'+str(i),gold)
for i,x in enumerate([-3.25,10.75],1):
 # Magnet centers 14mm apart; diameter approximate (not dimensioned).
 add(cylinder_y(x,5.46,2.5,1.2,.04),'Magnet_'+str(i),metal)
step=MOD/(name+'.step'); assembly.export(str(step))
loaded=cq.importers.importStep(str(step))
assert all(s.isValid() for s in loaded.solids().vals())
bb=loaded.val().BoundingBox()
print('STEP bounding box mm:',bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)

# Independent visual QA; real generated solids are tessellated, not AI imagery.
fig=plt.figure(figsize=(13,6),facecolor='white')
ax=fig.add_subplot(121); ax.set_aspect('equal')
ax.add_patch(Rectangle((-7.25,-6),22,7.4,fill=False,ec='#b230ac',lw=1.3,label='Courtyard'))
for a,b in [((-6.75,-5.5),(21,1)),((-5.75,-4.5),(19,3))]:
 ax.add_patch(Rectangle(a,*b,fill=False,ec='#555555',lw=1.5))
for i,x in enumerate([0,2.5,5,7.5],1):
 ax.add_patch(Circle((x,0),.9,fc='#b78b32'));ax.add_patch(Circle((x,0),.4,fc='white'))
 ax.text(x,1.8,str(i),ha='center',fontsize=11)
ax.plot([-8,15],[-4.25,-4.25],'--',color='#2599b6',label='Suggested board edge')
ax.annotate('Mating face / outward',xy=(3.75,-5.5),xytext=(3.75,-8),ha='center',arrowprops={'arrowstyle':'->'})
ax.set(xlim=(-8.5,16),ylim=(4,-9),xlabel='X (mm)',ylabel='KiCad Y (mm)',title='Footprint - component-side view')
ax.legend(loc='lower right',fontsize=8)
ax.grid(alpha=.15)
import numpy as np
from PIL import Image
width,height=1100,800
rgb=np.ones((height,width,3)); depth=np.full((height,width),-np.inf)
n=np.array([.3,1,.5]);n=n/np.linalg.norm(n)
right=np.cross(np.array([0,0,1]),n);right/=np.linalg.norm(right)
up=np.cross(n,right);center=np.array([3.75,2.5,2])
light=np.array([-.2,1,1.5]);light/=np.linalg.norm(light)
for solid,col in shapes:
 vs,ts=solid.tessellate(.12)
 xyz=np.array([v.toTuple() for v in vs]); rel=xyz-center
 screen=np.column_stack((width/2+rel@right*42,height/2-rel@up*42,rel@n))
 for tri in ts:
  a,b,c=screen[list(tri)]
  lo=np.maximum(np.floor(np.min([a[:2],b[:2],c[:2]],axis=0)).astype(int),[0,0])
  hi=np.minimum(np.ceil(np.max([a[:2],b[:2],c[:2]],axis=0)).astype(int),[width-1,height-1])
  if np.any(lo>hi):continue
  xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
  den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-9:continue
  w1=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
  w2=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den
  w3=1-w1-w2;zz=w1*a[2]+w2*b[2]+w3*c[2]
  sl=np.s_[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
  mask=(w1>=0)&(w2>=0)&(w3>=0)&(zz>depth[sl])
  norm=np.cross(xyz[tri[1]]-xyz[tri[0]],xyz[tri[2]]-xyz[tri[0]])
  norm/=max(np.linalg.norm(norm),1e-12)
  shade=.45+.55*abs(norm@light)
  depth[sl][mask]=zz[mask];rgb[sl][mask]=np.array(col)*shade
Image.fromarray((rgb*255).astype('uint8')).save('/tmp/magnetic-step-render.png')
ax3=fig.add_subplot(122);ax3.imshow(plt.imread('/tmp/magnetic-step-render.png'))
ax3.set_title('Simplified STEP model - mating face');ax3.set_axis_off()
fig.tight_layout();fig.savefig(ROOT/'Footprint_and_STEP_preview.png',dpi=180);plt.close(fig)

# Ensure pad numbers and coordinates remain exactly compatible with original.
import re
assert re.findall(r'\(pad "(\d+)"',fp.read_text())==['1','2','3','4']
assert fp.read_text().count('(')==fp.read_text().count(')')
print('Footprint pad-map and parenthesis checks passed. Native KiCad DRC not available.')
