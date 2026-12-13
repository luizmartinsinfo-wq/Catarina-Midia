from pathlib import Path
import math,struct,sys
root=Path(sys.argv[1]).resolve()
# Same calendar/audio bars as the Qt window icon. All ICO entries use 32-bit
# BGRA DIBs and transparency masks, including the 256px Explorer thumbnail.
brown=(112,71,47,255); cream=(255,244,228,255); gold=(239,187,112,255)
def capsule(x,y,a,b,r):
 ax,ay=a;bx,by=b;dx=bx-ax;dy=by-ay
 t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
 return (x-ax-t*dx)**2+(y-ay-t*dy)**2<=r*r
def sample(x,y):
 col=(0,0,0,0)
 qx=max(abs(x-16)-8,0);qy=max(abs(y-16.5)-7.5,0)
 if qx*qx+qy*qy<=36:col=brown
 for a,b,r,c in [((6,10),(26,10),.9,cream),((10,2.5),(10,7),.9,cream),((22,2.5),(22,7),.9,cream),((9,17),(9,23),1.25,cream),((14,14),(14,26),1.25,cream),((19,18),(19,22),1.25,cream),((24,15),(24,25),1.25,gold)]:
  if capsule(x,y,a,b,r):col=c
 return col
def dib(n):
 stride=((n+31)//32)*4
 pixels=bytearray();mask=bytearray()
 for y in range(n-1,-1,-1):
  bits=bytearray(stride)
  for x in range(n):
   vals=[sample((x+(i+.5)/3)*32/n,(y+(j+.5)/3)*32/n) for i in range(3) for j in range(3)]
   alpha=sum(v[3] for v in vals)
   if alpha:r,g,b=[round(sum(v[k]*v[3] for v in vals)/alpha) for k in range(3)]
   else:r=g=b=0;bits[x//8]|=128>>(x%8)
   pixels.extend((b,g,r,round(alpha/9)))
  mask.extend(bits)
 return struct.pack('<IiiHHIIiiII',40,n,n*2,1,32,0,len(pixels)+len(mask),0,0,0,0)+pixels+mask
sizes=[16,24,32,48,64,128,256];data=[dib(n) for n in sizes]
offset=6+16*len(sizes);entries=bytearray()
for n,blob in zip(sizes,data):
 entries.extend(struct.pack('<BBBBHHII',n%256,n%256,0,0,1,32,len(blob),offset));offset+=len(blob)
ico=root/'src/catarina-midia.ico';ico.write_bytes(struct.pack('<HHH',0,1,len(sizes))+entries+b''.join(data))
rc=root/'src/catarina-midia.rc';rc.write_text('1 ICON "'+ico.as_posix()+'"\n',encoding='ascii')
p=root/'CMakeLists.txt';s=p.read_text(encoding='utf-8').replace('VERSION 1.0.11','VERSION 1.0.12')
s+='''
if(WIN32 AND MAPA_GUI)
  enable_language(RC)
  get_property(_midia_targets DIRECTORY PROPERTY BUILDSYSTEM_TARGETS)
  set(_midia_icon_target "")
  foreach(_t IN LISTS _midia_targets)
    get_target_property(_type ${_t} TYPE)
    get_target_property(_out ${_t} OUTPUT_NAME)
    if(_type STREQUAL "EXECUTABLE")
      if(_out STREQUAL "Catarina Midia" OR _t STREQUAL "Catarina Midia")
        set(_midia_icon_target "${_t}")
      endif()
    endif()
  endforeach()
  if(NOT _midia_icon_target)
    message(FATAL_ERROR "Catarina Midia GUI target not found for embedded icon")
  endif()
  target_sources(${_midia_icon_target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/src/catarina-midia.rc")
endif()
'''.replace('\\$','$')
p.write_text(s,encoding='utf-8')
p=root/'src/main.cpp';s=p.read_text(encoding='utf-8').replace('Catarina Mídia — 1.0.11 | homologação','Catarina Mídia — 1.0.12 | homologação').replace('CATARINA MÍDIA  1.0.11','CATARINA MÍDIA  1.0.12');p.write_text(s,encoding='utf-8')
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.11 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.12 - HOMOLOGAÇÃO');p.write_text(s+'\n1.0.12: ícone próprio incorporado no EXE, no instalador e nos atalhos. Atalhos antigos fixados na barra de tarefas podem precisar ser removidos e fixados novamente por causa do cache do Windows.\n',encoding='utf-8')
