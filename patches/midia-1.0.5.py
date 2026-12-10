from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]); here=Path(__file__).parent
shutil.copyfile(here/'midia5.hpp',root/'src/midia5.hpp')
shutil.copyfile(here/'midia5_ui.inc',root/'src/midia5_ui.inc')
def edit(p,fn):
 f=root/p;s=f.read_text(encoding='utf-8');f.write_text(fn(s),encoding='utf-8')
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:160])
 return s.replace(a,b,1)
def core(s):
 s=rep(s,'#include "publication.hpp"','#include "publication.hpp"\n#include "midia5.hpp"')
 s=rep(s,'std::map<int,std::set<std::string>> pinned;','std::map<int,std::set<std::string>> pinned;\n std::map<int,midia5::Slots> positions;')
 # Stop trimming before the last absolute fixed position. Last opening/closing IDs stay protected.
 s=rep(s,'auto it=std::find_if(r.entries.rbegin(),r.entries.rend(),[](auto& e){return e.keep&&!e.protect;});','''int last=-1;if(opt.positions.contains(moment.minute)&&!opt.positions.at(moment.minute).empty())last=opt.positions.at(moment.minute).rbegin()->first;
   auto it=std::find_if(r.entries.rbegin(),r.entries.rend(),[&](auto& e){return e.keep&&!e.protect&&(&e-r.entries.data())>last;});''')
 s=rep(s,'if(it==r.entries.rend())break;','if(it==r.entries.rend()){if(lim.mode==1)r.conflict=true;break;}')
 s=rep(s,'auto resolved=midia::publish(blocks,files,gaps,commands,date,cutoff,old);','''for(auto& b:blocks)if(b.minuteOfDay>cutoff&&!midia::blocked(gaps,{date,midia::weekday(date),b.minuteOfDay})&&opt.positions.contains(b.minuteOfDay)&&!midia5::matches(maker::gradeTokens(b.codes),opt.positions.at(b.minuteOfDay)))throw std::runtime_error("Posicao FIXA alterada no bloco "+mapa::hour(b.minuteOfDay));
 auto resolved=midia::publish(blocks,files,gaps,commands,date,cutoff,old);
 std::set<int> verified;''')
 s=rep(s,'auto r=filter(std::move(entries),opt,{date,midia::weekday(date),minute});','''auto adjusted=opt;
  if(opt.positions.contains(minute))for(auto& [p,t]:opt.positions.at(minute)){adjusted.pinned[minute].insert(mapa::upper(t));auto it=codes.find(mapa::upper(t));if(it!=codes.end())adjusted.pinned[minute].insert(it->second);}
  auto r=filter(std::move(entries),adjusted,{date,midia::weekday(date),minute});
  if(opt.positions.contains(minute)){
   verified.insert(minute);std::vector<const Entry*> kept;for(auto& e:r.entries)if(e.keep)kept.push_back(&e);
   for(auto& [p,t]:opt.positions.at(minute))if(p<0||p>=int(kept.size())||(!midia5::same(t,kept[p]->token)&&!midia5::same(t,kept[p]->code))){r.conflict=true;if(!details)throw std::runtime_error("Sequencia FIXA incompleta no bloco "+mapa::hour(minute)+" (midia ausente, regra ou posicao)");}
  }''')
 s=rep(s,'if(out.txt.empty())out.txt=','''for(auto& [m,fixedSlots]:opt.positions)if(!fixedSlots.empty()&&m>cutoff&&!verified.contains(m)&&!midia::blocked(gaps,{date,midia::weekday(date),m})&&std::any_of(blocks.begin(),blocks.end(),[&](auto& b){return b.minuteOfDay==m;}))if(!details)throw std::runtime_error("Sequencia FIXA sem midia no bloco "+mapa::hour(m));
 if(out.txt.empty())out.txt=''')
 return s
edit('src/midia2.hpp',core)
def main(s):
 s=rep(s,'#include "midia2.hpp"','#include "midia2.hpp"\n#include "midia5.hpp"')
 # Populate flat list as folder sections. Keep name index complete even with hidden folders.
 a=s.index('    void refreshLibrary(){');b=s.index('    QString groupCode(',a)
 s=s[:a]+r'''    void refreshLibrary(){
      if(!library||!search)return;auto previous=library->currentItem()?library->currentItem()->data(Qt::UserRole+1).toString():QString{};QSignalBlocker blocker(library);updateFolders();names.clear();library->clear();auto filter=search->text().trimmed();QMap<QString,QStringList> grouped;
      for(auto f:cachedFiles){auto n=resolved(f);auto code=q(n.code);auto title=QFileInfo(f).completeBaseName();if(n&&!n.registered){title=QFileInfo(q(n.active)).completeBaseName().mid(int(code.size())).trimmed();while(title.startsWith('-')||title.startsWith('_'))title=title.mid(1).trimmed();}if(n&&!names.contains(code))names[code]=title;if(!filter.isEmpty()&&!f.contains(filter,Qt::CaseInsensitive)&&!code.contains(filter,Qt::CaseInsensitive))continue;auto folder=categoryOf(f);if(folderVisible(folder,filter))grouped[folder]<<f;}
      for(auto it=grouped.cbegin();it!=grouped.cend();++it){groupHeader(it.key(),it.value().size());if(foldedFolders.contains(it.key())&&filter.isEmpty())continue;for(auto f:it.value()){auto n=resolved(f);auto code=q(n.code);QString text=(n.registered?code+" — ":"")+QFileInfo(f).completeBaseName();int sec=lengths.value(f,-1);if(sec>=0)text+="  "+fmt(sec);auto* item=new QListWidgetItem(text,library);item->setData(Qt::UserRole,code);item->setData(Qt::UserRole+1,QDir(sourceFolder).filePath(f));item->setToolTip(f+" • "+(n.inactive?"Inativo":n?"Código "+code:"Áudio por nome"));if(!n)try{item->setData(Qt::UserRole,q(midia::nameToken(u(QFileInfo(f).fileName()))));}catch(...){item->setFlags(item->flags()&~Qt::ItemIsDragEnabled);}if(n.inactive)item->setForeground(QColor("#e1b75c"));if(item->data(Qt::UserRole+1).toString()==previous&&!previous.isEmpty())library->setCurrentItem(item);}}
      if(folderVisible("TTS",filter)){QStringList found;for(auto it=ttsEntries.cbegin();it!=ttsEntries.cend();++it)if(filter.isEmpty()||(it.value().value("nome").toString()+" "+it.key()).contains(filter,Qt::CaseInsensitive))found<<it.key();groupHeader("TTS",found.size());if(!foldedFolders.contains("TTS")||!filter.isEmpty())for(auto code:found){auto* item=new QListWidgetItem("TTS • "+ttsEntries.value(code).value("nome").toString()+" ("+code+")",library);item->setData(Qt::UserRole,code);item->setToolTip("Comando TTS dinâmico da Automação");item->setForeground(QColor("#6cb5e8"));}}
      highlight(selectedCode);
    }
'''+s[b:]
 # Add extra subfolders to scanning list.
 s=rep(s,'for(auto& d:dirs){QDirIterator it(d,','''for(auto f:settings.value("pastasExtras").toStringList())if(!QDir::isAbsolutePath(f)&&f!=".."&&!f.startsWith("../")){auto full=base.absoluteFilePath(f);if(QFileInfo(full).isDir()&&!dirs.contains(full))dirs<<full;}
 for(auto& d:dirs){QDirIterator it(d,''')
 s=rep(s,'menuAction(smart,"Distribuir anunciante",[this]{chooseProgram();});','menuAction(smart,"Central de regras dos intervalos",[this]{intervalRuleCenter();});menuAction(smart,"Gerar regras nesta data",[this]{generateIntervalRules();});menuAction(smart,"Distribuir anunciante",[this]{chooseProgram();});')
 s=rep(s,'sl->addWidget(search);library=new AudioList;','''sl->addWidget(search);folderFilter=new QComboBox;folderFilter->addItem("Todas as pastas","");sl->addWidget(folderFilter);auto* globalSearch=new QCheckBox("Pesquisar em todas as pastas");globalSearch->setChecked(true);sl->addWidget(globalSearch);connect(folderFilter,&QComboBox::currentIndexChanged,this,[this]{refreshLibrary();});connect(globalSearch,&QCheckBox::toggled,this,[this](bool v){allFolderSearch=v;refreshLibrary();});library=new AudioList;''')
 s=rep(s,'button(sl,"Pasta de acervo",[this]{chooseAcervo();});','button(sl,"Raiz do acervo",[this]{chooseAcervo();});button(sl,"Adicionar pasta",[this]{addFolder();});')
 s=rep(s,'connect(library,&QListWidget::itemDoubleClicked,this,[this](auto*){editRule();});','connect(library,&QListWidget::itemDoubleClicked,this,[this](auto* it){if(!it->data(Qt::UserRole+1).toString().isEmpty())editRule();});')
 s=rep(s,'connect(library,&QListWidget::itemClicked,this,[this](auto* i){highlight(i->data(Qt::UserRole).toString());});','''connect(library,&QListWidget::itemClicked,this,[this](auto* i){auto folder=i->data(Qt::UserRole+5).toString();if(!folder.isEmpty()){if(foldedFolders.contains(folder))foldedFolders.remove(folder);else foldedFolders.insert(folder);QTimer::singleShot(0,this,[this]{refreshLibrary();});return;}highlight(i->data(Qt::UserRole).toString());});library->setContextMenuPolicy(Qt::CustomContextMenu);connect(library,&QListWidget::customContextMenuRequested,this,[this](QPoint pt){auto* i=library->itemAt(pt);if(!i||i->data(Qt::UserRole+1).toString().isEmpty())return;library->setCurrentItem(i);QMenu m;auto* listen=m.addAction("Ouvir / parar");auto* rule=m.addAction("Regras do áudio");auto* code=m.addAction("Editar código");auto* a=m.exec(library->viewport()->mapToGlobal(pt));if(a==listen)preview();else if(a==rule)editRule();else if(a==code)editCode();});''')
 s=rep(s,'auto* item=library->currentItem();if(!item){warn("Selecione um áudio.");return;}','auto* item=library->currentItem();if(!item||item->data(Qt::UserRole+1).toString().isEmpty()){warn("Selecione um áudio.");return;}')
 s=rep(s,'auto* item=library->currentItem();if(!item){warn("Selecione um áudio no acervo.");return;}','auto* item=library->currentItem();if(!item||item->data(Qt::UserRole+1).toString().isEmpty()){warn("Selecione um áudio no acervo.");return;}')
 s=rep(s,'cb(t);b.codes=mapa::join(t);changed();render();','cb(t);if(!validPositions(idx,t)){warn("A operação deslocaria uma posição FIXA. Destrave as posições no cabeçalho antes de editar.");return;}b.codes=mapa::join(t);changed();render();')
 # Validate both ends of drag before mutating.
 s=rep(s,'if(from==i){target.erase(target.begin()+fr);if(fr<pos)--pos;}else{source.erase(source.begin()+fr);blocks[from].codes=mapa::join(source);}}target.insert(target.begin()+pos,u(code));blocks[i].codes=mapa::join(target);changed();render();','''if(from==i){target.erase(target.begin()+fr);if(fr<pos)--pos;}else{source.erase(source.begin()+fr);auto future=target;future.insert(future.begin()+pos,u(code));if(!validPositions(from,source)||!validPositions(i,future)){warn("Arraste deslocaria posições FIXAS.");return;}blocks[from].codes=mapa::join(source);}}target.insert(target.begin()+pos,u(code));if(!validPositions(i,target)){warn("Arraste deslocaria posições FIXAS.");return;}blocks[i].codes=mapa::join(target);changed();render();''')
 s=rep(s,'src.erase(src.begin()+at);blocks[i].codes=mapa::join(src);','src.erase(src.begin()+at);if(!validPositions(i,src)||!validPositions(j,to)){warn("Operação deslocaria posições FIXAS.");return;}blocks[i].codes=mapa::join(src);')
 s=rep(s,'auto* remove=menu.addAction("Excluir intervalo");','auto* remove=menu.addAction("Excluir intervalo");auto* unlock=menu.addAction("Destravar posições geradas");')
 s=rep(s,'if(a==remove){deleteHour(m);return;}','if(a==unlock){unlockPositions(m);return;}if(a==remove){deleteHour(m);return;}')
 s=rep(s,'#include "midia2_ui.inc"','#include "midia2_ui.inc"\n#include "midia5_ui.inc"')
 s=s.replace('Catarina Mídia — 1.0.4 | homologação','Catarina Mídia — 1.0.5 | homologação').replace('CATARINA MÍDIA  1.0.4','CATARINA MÍDIA  1.0.5')
 return s
edit('src/main.cpp',main)
def ui(s):
 s=rep(s,'return o;\n    }','''for(auto k:settings.allKeys())if(k.startsWith("posicoes/data/"+iso(day)+"/")){bool ok=false;int m=k.section('/',-1).toInt(&ok);if(ok){auto fixedSlots=positions(day,m);if(!fixedSlots.empty()){o.positions[m]=fixedSlots;for(auto& [i,t]:fixedSlots)o.pinned[m].insert(u(groupCode(q(t))));}}}
      return o;
    }''')
 s=rep(s,'if(!dragging)render();}else nextProbe();','if(!dragging){refreshLibrary();render();}}else nextProbe();')
 s=rep(s,'bool pinned(QDate d,int m,QString t)const{return midia2::protectedToken(u(t))||','bool pinned(QDate d,int m,QString t)const{for(auto& [p,v]:positions(d,m))if(midia5::same(v,u(t)))return true;return midia2::protectedToken(u(t))||')
 s=rep(s,'void togglePin(int i,QString t){if(i<0||i>=int(blocks.size())||midia2::protectedToken(u(t)))return;int m=blocks[i].minuteOfDay;','void togglePin(int i,QString t){if(i<0||i>=int(blocks.size())||midia2::protectedToken(u(t)))return;int m=blocks[i].minuteOfDay;for(auto& [p,v]:positions(currentDate,m))if(midia5::same(v,u(t))){warn("Posição definida por regra. Use Destravar posições geradas no cabeçalho.");return;}')
 s=rep(s,'n.insert(n.begin()+at,u(token));next[idx].codes=mapa::join(n);','n.insert(n.begin()+at,u(token));if(!validPositions(idx,n))continue;next[idx].codes=mapa::join(n);')
 s=rep(s,'blocks.erase(std::remove_if(blocks.begin(),blocks.end(),[m]','settings.remove(positionKey(currentDate,m));blocks.erase(std::remove_if(blocks.begin(),blocks.end(),[m]')
 return s
edit('src/midia2_ui.inc',ui)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.4','VERSION 1.0.5'))
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8');s=s.replace('CATARINA MÍDIA 1.0.4 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.5 - HOMOLOGAÇÃO')
s+='\n1.0.5: acervo separado por pastas, pesquisa geral ou local, pasta extra dentro da raiz, pré-escuta pelo menu de contexto. Regras dos intervalos em Programação inteligente: sequência de áudios/TTS, posição inicial, todos/alternados/a cada três/por hora/a cada duas horas/horários específicos, rodízio por pasta, proteção fixa. Aplicação explícita à data selecionada (não publica imediatamente). Reaplicação da mesma regra não duplica. Se itens já estiverem em outra posição, revise manualmente. Se faltar item fixo ou uma operação alterar posição, a publicação suspende para revisão. Destrave posições no cabeçalho antes de editar. Aplicação em lote por período e por modelo semanal ainda não incluída. Teste no notebook antes de publicar na rádio.\n'
p.write_text(s,encoding='utf-8')
# Small unit tests for positional rules using existing suite.
p=root/'tests/midia2_test.cpp';s=p.read_text(encoding='utf-8')
anchor=' std::cout<<"MIDIA RULES OK\\n";'
s=rep(s,anchor,r''' midia5::Slots fixedSlots{{0,"APOIOCULT"}};
 std::vector<std::string> source={"APOIOCULT","C010","C011","APOIOSAIDA"};
 auto inserted=midia5::place(source,fixedSlots,1,{"SINALDAHORA","TTSHC","C030"},true);
 check(inserted==std::vector<std::string>({"APOIOCULT","SINALDAHORA","TTSHC","C030","C010","C011","APOIOSAIDA"}),"fixed sponsored sequence");
 check(midia5::place(inserted,fixedSlots,1,{"SINALDAHORA","TTSHC","C030"},true)==inserted,"idempotent placement");
 bool collision=false;try{midia5::place(inserted,fixedSlots,2,{"V"},true);}catch(...){collision=true;}check(collision,"fixed collision");
 check(!midia5::matches({"APOIOCULT","V","SINALDAHORA","TTSHC","C030"},fixedSlots),"reject shifted sequence");
 std::set<int> seen,chosen;check(midia5::occurs(3,0,8,seen,chosen,480)&&!midia5::occurs(3,1,8,seen,chosen,500)&&midia5::occurs(3,2,9,seen,chosen,540),"one per hour");
 std::cout<<"MIDIA RULES OK\n";''')
p.write_text(s,encoding='utf-8')
