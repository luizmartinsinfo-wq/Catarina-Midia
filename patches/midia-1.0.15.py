from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:150])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def main(s):
 s=rep(s,'QColor bg=selected?QColor("#dfd3f6"):mode==1?QColor("#fff0bd"):mode==2?QColor("#fce0de"):mode==3?QColor("#fff3d2"):i.data(Qt::BackgroundRole).value<QBrush>().color();','QColor bg=mode==1?QColor(selected?"#ff9b55":"#ffb783"):selected?QColor("#dfd3f6"):mode==2?QColor("#fce0de"):mode==3?QColor("#fff3d2"):i.data(Qt::BackgroundRole).value<QBrush>().color();')
 s=rep(s,'if(selected){p->setPen(QPen(QColor("#a990d8"),1));','if(mode==1&&!selected){p->fillRect(QRect(o.rect.left()+1,o.rect.top()+1,3,o.rect.height()-2),QColor("#d76a25"));}if(selected){p->setPen(QPen(QColor(mode==1?"#7446c8":"#a990d8"),mode==1?2:1));')
 s=rep(s,'p->setPen(mode==2?QColor("#a83232"):selected?QColor("#39295c"):QColor("#302c3b"));','p->setPen(mode==2?QColor("#a83232"):mode==1?QColor("#542400"):selected?QColor("#39295c"):QColor("#302c3b"));')
 s=rep(s,'i->setData(Qt::UserRole+2,missing?2:i->data(Qt::UserRole+4).toInt()?3:match?1:0);','i->setData(Qt::UserRole+2,match?1:missing?2:i->data(Qt::UserRole+4).toInt()?3:0);i->setData(Qt::UserRole+6,missing);')
 s=rep(s,'auto rect=o.rect.adjusted(4,3,-4,-3);','if(mode==1&&(i.data(Qt::UserRole+6).toBool()||i.data(Qt::UserRole+4).toInt()))p->fillRect(QRect(o.rect.right()-3,o.rect.top()+1,3,o.rect.height()-2),QColor("#bd4141"));auto rect=o.rect.adjusted(mode==1?6:4,3,-4,-3);')
 s=s.replace('Catarina Mídia — 1.0.14 | homologação','Catarina Mídia — 1.0.15 | homologação').replace('CATARINA MÍDIA  1.0.14','CATARINA MÍDIA  1.0.15')
 return s
edit('src/main.cpp',main)
edit('src/midia10_ui.inc',lambda s:rep(s,'{"sameAudio","#fff0bd"}','{"sameAudio","#ffb783"}'))
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.14','VERSION 1.0.15'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.14 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.15 - HOMOLOGAÇÃO')+'\n1.0.15: ajuste visual somente. Ocorrências do mesmo código ficam laranja, com seleção ativa mais intensa e contorno violeta. Alertas de mídia ausente ou rejeitada conservam indicação vermelha. Nenhuma mudança na programação ou publicação.\n')
