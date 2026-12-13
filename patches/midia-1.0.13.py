from pathlib import Path
import sys,shutil
root=Path(sys.argv[1]);here=Path(__file__).parent
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:150])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
shutil.copyfile(here/'midia13_ui.inc',root/'src/midia13_ui.inc')
def core(s):
 a=s.rfind('\n}')
 return s[:a]+r'''
// Relative last sequence: keep all other occurrences and absolute anchors.
template<class Match>
std::vector<std::string> placeLast(const std::vector<std::string>& input,const Slots& anchors,const std::vector<std::string>& seq,Match match){
 if(seq.empty()||!matches(input,anchors))throw std::runtime_error("Posicao FIXA anterior alterada");
 std::set<int> used;int n=int(input.size());
 for(int j=0;j<int(seq.size());++j){int found=-1;for(int k=0;k<n;++k)if(!used.contains(k)&&match(input[k],seq[j])){if(found>=0)throw std::runtime_error("Varias ocorrencias da sequencia final");found=k;}if(found>=0)used.insert(found);}
 if(n&&!used.contains(n-1)&&same(input.back(),"APOIOSAIDA"))throw std::runtime_error("Outra regra ja protege o encerramento");
 std::vector<std::string> out;for(int i=0;i<n;++i)if(!used.contains(i))out.push_back(input[i]);out.insert(out.end(),seq.begin(),seq.end());
 if(!matches(out,anchors))throw std::runtime_error("Encerramento deslocaria posicao FIXA");return out;
}
'''+s[a:]
edit('src/midia5.hpp',core)
def rules(s):
 s=rep(s,'bool validPositions(int i,const std::vector<std::string>& t){return i>=0&&i<int(blocks.size())&&midia5::matches(t,positions(currentDate,blocks[i].minuteOfDay));}','bool validPositions(int i,const std::vector<std::string>& t){return i>=0&&i<int(blocks.size())&&midia5::matches(t,positions(currentDate,blocks[i].minuteOfDay))&&keepSuffix13(currentDate,maker::gradeTokens(blocks[i].codes),t);}')
 s=rep(s,'form->addRow("Posição inicial (1ª, 2ª...)",pos);','''form->addRow("Posição inicial (1ª, 2ª...)",pos);auto* posMode=new QComboBox;posMode->addItems({"Posição numérica","Última posição / sequência final"});posMode->setCurrentIndex(obj.value("positionMode").toString()=="last"?1:0);form->addRow("Tipo de posição",posMode);''')
 s=rep(s,'pos->setEnabled(!separator);every->setEnabled(separator);','pos->setEnabled(!separator&&posMode->currentIndex()==0);posMode->setEnabled(!separator);every->setEnabled(separator);')
 s=rep(s,'});configure();','});connect(posMode,&QComboBox::currentIndexChanged,&d,[=](int){configure();});configure();')
 s=rep(s,'{"position",pos->value()},{"freq"','{"position",pos->value()},{"positionMode",posMode->currentIndex()==1&&freq->currentIndex()!=6?"last":"absolute"},{"freq"')
 s=rep(s,'{"automatic",automatic->isChecked()},{"fixed",fixed->isChecked()}','{"automatic",automatic->isChecked()||(posMode->currentIndex()==1&&freq->currentIndex()!=6)},{"fixed",fixed->isChecked()||(posMode->currentIndex()==1&&freq->currentIndex()!=6)}')
 s=rep(s,'if(!valid){warn("Preencha nome, sequência, dias e horários válidos.");','if(posMode->currentIndex()==1&&freq->currentIndex()!=6)for(auto x:seq)if(x.toString().startsWith("@PASTA:"))valid=false;if(!valid){warn("Preencha nome, sequência, dias e horários válidos. Para última posição use áudio ou código específico.");')
 s=rep(s,'std::map<int,midia5::Slots> fixed;QStringList issues;','std::map<int,midia5::Slots> fixed,tail;QStringList issues;')
 s=rep(s,'allSlots[b.minuteOfDay]=rawPositions(day,b.minuteOfDay);','allSlots[b.minuteOfDay]=ts.empty()?midia5::Slots{}:rawPositions(day,b.minuteOfDay);')
 s=rep(s,'auto ruleset=loadIntervalRules();\n      // Position rules first, internal separators second; conflicts never displace anchors.\n      for(int pass=0;pass<2;++pass)for(auto v:ruleset){auto rule=v.toObject();','''std::vector<QJsonObject> ruleset;for(auto v:loadIntervalRules())ruleset.push_back(v.toObject());std::stable_sort(ruleset.begin(),ruleset.end(),[](auto a,auto b){return a.value("position").toInt(2)<b.value("position").toInt(2);});
      std::map<int,std::vector<std::string>> ends;
      // First absolute opening positions, then closing sequences, then internal separators.
      for(int pass=0;pass<3;++pass)for(auto rule:ruleset){''')
 s=rep(s,'if((frequency==6)!=(pass==1))continue;','bool last=rule.value("positionMode").toString()=="last"&&frequency!=6;int stage=frequency==6?2:last?1:0;if(stage!=pass)continue;')
 s=rep(s,'else if(rule.value("automatic").toBool())changedTokens=midia5::permanent','''else if(last){auto seq=ruleSequence(rule,day,m,n);if(ends.contains(m)&&ends[m]!=seq)throw std::runtime_error("Duas regras diferentes para o final");changedTokens=midia5::placeLast(t,anchors,seq,[this](const auto& a,const auto& b){return matchPermanent(a,b);});ends[m]=seq;}
            else if(rule.value("automatic").toBool())changedTokens=midia5::permanent''')
 a=s.index('      if(validate&&result.issues.isEmpty()&&(!permanentOnly||result.applied>0))try{');b=s.index('      return result;',a)
 s=s[:a]+r'''      for(auto& b:trial){auto t=maker::gradeTokens(b.codes);int m=b.minuteOfDay;if(m<=cutoff||closed(day,m))continue;if(ends.contains(m)){auto seq=ends[m];int start=int(t.size())-int(seq.size());bool ok=start>=0;for(int j=0;ok&&j<int(seq.size());++j)if(!matchPermanent(t[start+j],seq[j]))ok=false;if(!ok){result.issues<<q(mapa::hour(m))+" • sequência final deslocada";continue;}for(int j=0;j<int(seq.size());++j)result.tail[m][start+j]=t[start+j];}}
      // Draft structure must be editable even when a duration or commercial
      // is not yet known. The exporter still performs its strict validation.
'''+s[b:]
 s=rep(s,'if(result.applied){input=std::move(result.blocks);opt.positions.clear();for(auto& [m,anchors]:result.fixed){if(anchors.empty())continue;opt.positions[m]=anchors;for(auto& [i,t]:anchors)opt.pinned[m].insert(u(groupCode(q(t))));}}','if(result.applied){input=std::move(result.blocks);opt.positions.clear();for(auto& [m,anchors]:result.fixed){if(anchors.empty())continue;opt.positions[m]=anchors;for(auto& [i,t]:anchors)opt.pinned[m].insert(u(groupCode(q(t))));}for(auto& [m,anchors]:result.tail)for(auto& [i,t]:anchors){opt.positions[m][i]=t;opt.pinned[m].insert(u(groupCode(q(t))));}}')
 s=rep(s,'else if(!exact.isEmpty()){seq.append(exact);position=2;}','else if(!exact.isEmpty()){seq.append(exact);position=1;}')
 s=rep(s,'for(auto& [m,anchors]:result.fixed)if(m>cutoff&&!anchors.empty()){auto key=positionKey(day,m);priorPositions[key]=settings.value(key);storePositions(day,m,anchors);}','for(auto& [m,anchors]:result.fixed)if(m>cutoff){auto key=positionKey(day,m);priorPositions[key]=settings.value(key);if(anchors.empty())settings.remove(key);else storePositions(day,m,anchors);}')
 s=rep(s,'int n=ordinal++;','int n=ordinal++;if(settings.value(suspendKey13(day,m)).toBool())continue;')
 s=rep(s,'+QString::number(a.value("position").toInt())','+(a.value("positionMode").toString()=="last"?QString("última"):QString::number(a.value("position").toInt()))')
 return s
edit('src/midia5_ui.inc',rules)
def ui2(s):
 s=rep(s,'bool pinned(QDate d,int m,QString t)const{for(auto& [p,v]:positions(d,m))','bool pinned(QDate d,int m,QString t)const{if(tailPinned13(d,m,t))return true;for(auto& [p,v]:positions(d,m))')
 s=rep(s,'auto pos=std::find_if(t.begin(),t.end(),[](auto& x){return mapa::upper(x)=="APOIOSAIDA";});','auto pos=t.end()-suffix13(currentDate,t);')
 s=rep(s,'if(idx<0||idx>=int(trial.size())||closed(currentDate,trial[idx].minuteOfDay))','if(idx<0||idx>=int(trial.size())||currentDate<QDate::currentDate()||(currentDate==QDate::currentDate()&&trial[idx].minuteOfDay<=minute(QTime::currentTime()))||closed(currentDate,trial[idx].minuteOfDay))')
 return s
edit('src/midia2_ui.inc',ui2)
def browser(s):
 s=rep(s,'void refreshLibrary(){if(!library||!search)return;','void refreshLibrary(){if(dragging){libraryRefreshPending13=true;return;}if(!library||!search)return;')
 s=rep(s,'library->setMovement(QListView::Static);','library->setMovement(QListView::Static);library->setDragDropMode(QAbstractItemView::DragOnly);library->setDragEnabled(true);library->setDefaultDropAction(Qt::CopyAction);')
 s=rep(s,'if(p==int(ts.size())&&!ts.empty()&&midia5::same(ts.back(),"APOIOSAIDA"))--p;','p=safeInsert13(i,ts,p,u(copiedToken));if(p<0){warn("Não há posição livre sem deslocar FIXOS.");return;}')
 return s
edit('src/midia10_ui.inc',browser)
def main(s):
 s=rep(s,'#include "midia10_ui.inc"','#include "midia10_ui.inc"\n#include "midia13_ui.inc"')
 s=rep(s,'public: using QListWidget::QListWidget;\nprotected: void startDrag(Qt::DropActions) override {','public: using QListWidget::QListWidget;std::function<void(bool)> dragState;\nprotected: void startDrag(Qt::DropActions) override {')
 s=rep(s,'d->exec(Qt::CopyAction);','if(dragState)dragState(true);d->exec(Qt::CopyAction,Qt::CopyAction);if(dragState)dragState(false);')
 s=rep(s,'library->setDragEnabled(true);sl->addWidget(library,1);','library->setDragDropMode(QAbstractItemView::DragOnly);library->setDragEnabled(true);library->setDefaultDropAction(Qt::CopyAction);library->dragState=[this](bool v){finishDrag13(v);};sl->addWidget(library,1);')
 s=rep(s,'list->setAcceptDrops(true);','list->setAcceptDrops(true);list->viewport()->setAcceptDrops(true);list->setDropIndicatorShown(true);')
 s=rep(s,'list->dragState=[this](bool v){dragging=v;};','list->dragState=[this](bool v){finishDrag13(v);};')
 s=rep(s,'int pos=std::clamp(at,0,int(target.size()));if(from>=0','int pos=std::clamp(at,0,int(target.size()));if(from<0){pos=safeInsert13(i,target,pos,u(code));if(pos<0){warn("Não há posição livre sem deslocar FIXOS.");return;}}if(from>=0')
 s=rep(s,'auto* fixed=m.addAction("Fixar posição permanente...");','auto* fixed=m.addAction("Fixar posição permanente...");auto* programCode=m.addAction("Programar por código nos intervalos...");auto* programFile=m.addAction("Programar este áudio nos intervalos...");auto* bulk=m.addAction("Remover / substituir ocorrências...");')
 s=rep(s,'listen->setEnabled(file);rule->setEnabled(file);code->setEnabled(file);','listen->setEnabled(file);rule->setEnabled(file);code->setEnabled(file);programFile->setEnabled(file);')
 s=rep(s,'else if(a==fixed)permanentFromLibrary(i);','else if(a==fixed)permanentFromLibrary(i);else if(a==programCode)programAudio13(i,false);else if(a==programFile)programAudio13(i,true);else if(a==bulk)bulkEdit13(i->data(Qt::UserRole).toString());')
 s=rep(s,'apply->setChecked(true);\n      auto* info=new QLabel("Rascunhos diários existentes','apply->setChecked(true);auto* rotatePeriod=new QCheckBox("Rodízio diário de posições comerciais nos novos rascunhos");rotatePeriod->setChecked(localSettings.value("rodizio/posicoes",true).toBool());\n      auto* info=new QLabel("Rascunhos diários existentes')
 s=rep(s,'form->addRow(apply);form->addRow(info);','form->addRow(apply);form->addRow(rotatePeriod);form->addRow(info);')
 s=rep(s,'staged.emplace(day,std::move(result));','if(rotatePeriod->isChecked()&&!holiday){auto prev=staged.find(day.addDays(-1));auto prior=prev==staged.end()?previousDraft13(day):prev->second.blocks;rotatePositions13(day,result,prior,catalog());}staged.emplace(day,std::move(result));')
 s=rep(s,'menuAction(smart,"Otimizar distribuição",[this]{optimizeCenter();});','menuAction(smart,"Gerar MAPA completo (regras + metas por código)",[this]{completeMap13();});menuAction(smart,"Otimizar distribuição",[this]{optimizeCenter();});')
 s=rep(s,'menuAction(mapaMenu,"Excluir intervalo...",[this]{removeBlock();});','menuAction(mapaMenu,"Excluir intervalo...",[this]{removeBlock();});menuAction(mapaMenu,"Remover / substituir / mover itens em massa...",[this]{bulkEdit13();});menuAction(mapaMenu,"Reativar regras suspensas nesta data",[this]{resumeRules13();});')
 s=rep(s,'menuAction(mapaMenu,"Adicionar intervalo",[this]{newBlock();});','menuAction(mapaMenu,"Adicionar intervalo",[this]{newBlock();});menuAction(mapaMenu,"Gerar MAPA completo...",[this]{completeMap13();});')
 s=rep(s,'if(periodBusy)return;updateNotices();','if(periodBusy||dragging)return;updateNotices();')
 s=s.replace('Catarina Mídia — 1.0.12 | homologação','Catarina Mídia — 1.0.13 | homologação').replace('CATARINA MÍDIA  1.0.12','CATARINA MÍDIA  1.0.13')
 return s
edit('src/main.cpp',main)
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' midia5::Slots skeleton{{0,"APOIOCULT"}};
 auto closedBlock=midia5::placeLast({"APOIOCULT","C010","C020"},skeleton,{"APOIOSAIDA"},eq);
 check(closedBlock==std::vector<std::string>({"APOIOCULT","C010","C020","APOIOSAIDA"}),"relative closing appended");
 check(midia5::placeLast(closedBlock,skeleton,{"APOIOSAIDA"},eq)==closedBlock,"relative closing idempotent");
 check(midia5::placeLast({"APOIOCULT","C030","APOIOSAIDA","C040"},skeleton,{"APOIOSAIDA"},eq)==std::vector<std::string>({"APOIOCULT","C030","C040","APOIOSAIDA"}),"relative closing relocated without loss");
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.12','VERSION 1.0.13'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.12 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.13 - HOMOLOGAÇÃO')+'\n1.0.13: correção do arraste do acervo; programação por código ou arquivo pelo botão direito; regras de última posição relativa; Gerar MAPA completo a partir dos horários, aplicando regras e metas por código com simulação. Defina duração dos comandos TTS/Hora Certa para blocos com limite. Pendências exigem aceite para salvar o rascunho, não para publicação; exportação mantém as proteções anteriores. Metas por código são por dia da semana. Se houver vários códigos vinculados ao anunciante, a meta contratada inicial é sugerida no primeiro código; confira a divisão. O algoritmo é heurístico e pode não encontrar toda solução possível.\n')
