from pathlib import Path
import sys,shutil
root=Path(sys.argv[1]);here=Path(__file__).parent
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:150])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
shutil.copyfile(here/'midia14_ui.inc',root/'src/midia14_ui.inc')
def rules(s):
 s=rep(s,'bool hasPermanent()const{','bool hasPermanent()const{if(simple14())return true;')
 s=rep(s,'RuleGeneration calculateRules(QDate day,std::vector<Block> input,bool permanentOnly=false,bool validate=true){','RuleGeneration calculateRules(QDate day,std::vector<Block> input,bool permanentOnly=false,bool validate=true){if(simple14())return simpleRules14(day,std::move(input),standard14());')
 s=rep(s,'midia5::Slots positions(QDate d,int m)const{auto out=rawPositions(d,m);','midia5::Slots positions(QDate d,int m)const{auto out=simple14()?midia5::Slots{}:rawPositions(d,m);')
 s=rep(s,'bool validPositions(int i,const std::vector<std::string>& t){return','bool validPositions(int i,const std::vector<std::string>& t){if(simple14())return validSimple14(i,t);return')
 return s
edit('src/midia5_ui.inc',rules)
def ui2(s):
 s=rep(s,'bool pinned(QDate d,int m,QString t)const{if(tailPinned13(d,m,t))return true;','bool pinned(QDate d,int m,QString t)const{if(managedPin14(d,m,t))return true;if(!simple14()&&tailPinned13(d,m,t))return true;')
 # Ignore stale absolute generated locks in simple mode, including other dates.
 s=rep(s,'auto fixedSlots=positions(day,m);','auto fixedSlots=positions(day,m);')
 # Re-center the structure before testing a commercial insertion.
 s=rep(s,'if(at>0&&at<int(t.size())&&pinned(currentDate,next[idx].minuteOfDay,q(t[at-1]))&&pinned(currentDate,next[idx].minuteOfDay,q(t[at])))continue;','if(!simple14()&&at>0&&at<int(t.size())&&pinned(currentDate,next[idx].minuteOfDay,q(t[at-1]))&&pinned(currentDate,next[idx].minuteOfDay,q(t[at])))continue;')
 s=rep(s,'next[idx].codes=mapa::join(n);auto after=midia2::publish','if(simple14()&&!settings.value(simpleSuspendKey14(currentDate,next[idx].minuteOfDay)).toBool()){auto o=standard14();bool timed=false;for(auto& x:t)if(matchesCode14(x,o.value("signal").toString())||matchesCode14(x,o.value("hour").toString()))timed=true;n=arrange14(n,o,timed);}next[idx].codes=mapa::join(n);auto after=midia2::publish')
 return s
edit('src/midia2_ui.inc',ui2)
def ui13(s):
 s=rep(s,'QString suspendKey13(QDate day,int m)const{return "regrasIntervalosSuspensas/"+iso(day)+"/"+QString::number(m);}','QString suspendKey13(QDate day,int m)const{return simple14()?simpleSuspendKey14(day,m):"regrasIntervalosSuspensas/"+iso(day)+"/"+QString::number(m);}')
 s=rep(s,'int suffix13(QDate day,const std::vector<std::string>& t)const{','int suffix13(QDate day,const std::vector<std::string>& t)const{if(simple14()){return !t.empty()&&matchesCode14(t.back(),standard14().value("last").toString())?1:0;}')
 s=rep(s,'if(!commercialForSeparator(t)&&!local.companies.contains(u(c)))continue;','if(managedPin14(day,m,q(t))||(!commercialForSeparator(t)&&!local.companies.contains(u(c))))continue;')
 # Existing advanced generator remains available, but manual selection is the
 # default workflow; keep the middle relative when generating as well.
 s=rep(s,'auto t=maker::gradeTokens(b.codes);int n=suffix13(day,t);','auto t=maker::gradeTokens(b.codes);int n=suffix13(day,t);')
 return s
edit('src/midia13_ui.inc',ui13)
def main(s):
 s=rep(s,'#include "midia13_ui.inc"','#include "midia13_ui.inc"\n#include "midia14_ui.inc"')
 s=rep(s,'#include <QtWidgets>','#include <QtWidgets>\n#include <array>')
 s=rep(s,'if(!scroll||!compact)return;\n     int horizontal=','if(!scroll||!compact)return;if(simple14()&&catalogReady&&!dragging)refreshPermanentView();\n     int horizontal=')
 # Drafts retain original manual items, while the next render and publication
 # both derive the same weekly structure. Refresh before persisting edits.
 s=rep(s,'void changed(){dirty=true;autoVersions.remove(currentDate);','void changed(){if(simple14()&&catalogReady&&!dragging)refreshPermanentView();dirty=true;autoVersions.remove(currentDate);')
 # A single visible menu, with previous tools retained in an advanced submenu.
 s=rep(s,'auto* smart=menuBar()->addMenu("Programação inteligente");','''auto* programming=menuBar()->addMenu("Programação");menuAction(programming,"1. Horários da semana...",[this]{weeklyHours14();});menuAction(programming,"2. Padrão dos blocos...",[this]{standardCenter14();});menuAction(programming,"3. Distribuir anunciante / código...",[this]{chooseProgram();});menuAction(programming,"Conferir MAPA",[this]{auditCenter();});menuAction(programming,"Limites de duração",[this]{defaultLimitCenter();});menuAction(programming,"Exceções / horários sem comerciais",[this]{gapDialog();});auto* smart=programming->addMenu("Ferramentas avançadas");''')
 s=rep(s,'menuAction(mapaMenu,"Gerar MAPA completo...",[this]{completeMap13();});','menuAction(mapaMenu,"Padrão dos blocos...",[this]{standardCenter14();});')
 s=rep(s,'auto* fixed=m.addAction("Fixar posição permanente...");','''auto* standard=m.addMenu("Padrão de TODOS os blocos");auto* first14=standard->addAction("Primeiro • abertura");auto* middle14=standard->addAction("Meio");auto* last14=standard->addAction("Último • encerramento");auto* signal14=standard->addAction("Sinal da hora");auto* hour14=standard->addAction("Hora Certa");auto* fixed=m.addAction("Fixar posição permanente...");''')
 s=rep(s,'else if(a==fixed)permanentFromLibrary(i);','else if(a==first14)quickStandard14(i,"first");else if(a==middle14)quickStandard14(i,"middle");else if(a==last14)quickStandard14(i,"last");else if(a==signal14)quickStandard14(i,"signal");else if(a==hour14)quickStandard14(i,"hour");else if(a==fixed)permanentFromLibrary(i);')
 s=rep(s,'button(nav,"Recolher tudo",','button(nav,"Padrão dos blocos",[this]{standardCenter14();});button(nav,"Recolher tudo",')
 s=s.replace('Catarina Mídia — 1.0.13 | homologação','Catarina Mídia — 1.0.14 | homologação').replace('CATARINA MÍDIA  1.0.13','CATARINA MÍDIA  1.0.14')
 return s
edit('src/main.cpp',main)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.13','VERSION 1.0.14'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.13 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.14 - HOMOLOGAÇÃO')+'\n1.0.14: menu Programação simplificado; importar horários semanais TXT e exceções por dia; padrão de blocos por código de rodízio com abertura, sinal/Hora Certa, meio e encerramento. Padrão global substitui regras avançadas na aplicação, sem apagar seus cadastros; antigos códigos já materializados podem ser retirados explicitamente. Distribuição de comerciais continua manual por anunciante/código. Não publica sozinho. Teste no notebook antes de usar no ar.\n')
