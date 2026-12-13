from pathlib import Path
import sys,re
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:160])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def replace_method(s,start,end,body):
 a=s.index(start);b=s.index(end,a);return s[:a]+body+'\n'+s[b:]
def master_ui(s):
 # One authoritative text file: time, codes and optional program name separated by tabs.
 # Existing model and draft files remain on disk as a migration backup, not active inputs.
 helper=r'''    QString masterPath19()const{return QDir(workspace).filePath("HORARIOS.txt");}
    bool master19()const{return QFileInfo::exists(masterPath19());}
    std::vector<Block> readMaster19(QDate day)const{
      QFile f(masterPath19());if(!f.open(QIODevice::ReadOnly))throw std::runtime_error("HORARIOS.txt indisponivel");
      std::vector<Block> result;std::set<int> seen;
      for(auto line:QString::fromUtf8(f.readAll()).split('\n')){
        if(line.endsWith('\r'))line.chop(1);if(line.trimmed().isEmpty()||line.trimmed().startsWith('#'))continue;
        auto parts=line.split('\t');QString h=parts.value(0).trimmed();bool hard=h.startsWith('!');if(hard)h.remove(0,1);
        auto t=QTime::fromString(h,"HH:mm");if(!t.isValid()||parts.size()>3||!seen.insert(t.hour()*60+t.minute()).second)throw std::runtime_error("Horario invalido ou duplicado em HORARIOS.txt: "+u(line));
        result.push_back({"",u(iso(day)),t.hour()*60+t.minute(),"MAPA",u(parts.value(1)),u(parts.value(2)),"",hard});
      }
      std::sort(result.begin(),result.end(),[](auto& a,auto& b){return a.minuteOfDay<b.minuteOfDay;});return result;
    }
    bool writeMaster19(const std::vector<Block>& source){
      auto rows=source;std::sort(rows.begin(),rows.end(),[](auto& a,auto& b){return a.minuteOfDay<b.minuteOfDay;});QString txt="# CATARINA MIDIA - HORARIOS / PROGRAMACAO UNICA\r\n";std::set<int> seen;
      for(auto& b:rows){if(b.minuteOfDay<0||b.minuteOfDay>=1440||!seen.insert(b.minuteOfDay).second)return false;auto c=q(b.codes),p=q(b.program);if(c.contains('\t')||c.contains('\n')||c.contains('\r')||p.contains('\t')||p.contains('\n')||p.contains('\r'))return false;txt+=(b.hardStart?"!":"")+q(mapa::hour(b.minuteOfDay))+"\t"+c+"\t"+p+"\r\n";}
      return write(masterPath19(),txt.toUtf8());
    }
    bool activateMaster19(){
      if(master19())return true;
      if(blocks.empty()){warn("Selecione primeiro uma data com a programação que deseja usar como base.");return false;}
      if(QMessageBox::question(this,"Programação única",QString("Usar os %1 intervalos da data %2 como programação mestre de todos os dias?\nOs modelos e rascunhos antigos ficarão guardados, mas não serão mais usados. Revise a base antes de publicar.").arg(blocks.size()).arg(currentDate.toString("dd/MM/yyyy")))!=QMessageBox::Yes)return false;
      if(!saveDraft())return false;autoPublish->setChecked(false);autoDates.clear();
      if(!writeMaster19(blocks)){warn("Não foi possível criar HORARIOS.txt. Base anterior preservada.");return false;}
      if(!simple14()){auto o=standard14();o["enabled"]=true;settings.setValue("padraoBlocos14",QJsonDocument(o).toJson(QJsonDocument::Compact));}
      // Preserve old data and disable old absolute locks by selecting the new namespace.
      sourceFile=masterPath19();dirty=false;autoVersions.clear();settings.sync();render();return true;
    }
    void masterHours19(){
      if(!master19()&&!activateMaster19())return;
      QDialog d(this);d.setWindowTitle("HORÁRIOS • programação única");d.resize(530,540);auto* l=new QVBoxLayout(&d);auto* note=new QLabel("Uma lista para todos os dias. Exceções por dia e horário são cadastradas em Horários sem comerciais. Os códigos dos intervalos existentes são mantidos.");note->setWordWrap(true);l->addWidget(note);
      std::map<int,Block> rows;for(auto& b:blocks)rows.emplace(b.minuteOfDay,b);auto* list=new QListWidget;l->addWidget(list,1);
      auto fill=[&]{list->clear();for(auto& [m,b]:rows){auto* it=new QListWidgetItem(q(mapa::hour(m))+" • "+QString::number(maker::gradeTokens(b.codes).size())+" itens",list);it->setData(Qt::UserRole,m);}};fill();
      auto make=[&](int m){return Block{"",u(iso(currentDate)),m,"MAPA","","","",false};};
      auto replaceHours=[&](const std::set<int>& hours){std::map<int,Block> next;for(int m:hours){auto it=rows.find(m);next.emplace(m,it==rows.end()?make(m):it->second);}rows=std::move(next);fill();};
      auto* tools=new QHBoxLayout;l->addLayout(tools);button(tools,"Adicionar",[&]{bool ok=false;auto h=QInputDialog::getText(&d,"Novo horário","HH:mm",QLineEdit::Normal,"08:00",&ok);if(!ok)return;auto t=QTime::fromString(h,"HH:mm");if(!t.isValid()){warn("Horário inválido.");return;}int m=minute(t);rows.emplace(m,make(m));fill();});button(tools,"Remover",[&]{auto* it=list->currentItem();if(it)rows.erase(it->data(Qt::UserRole).toInt());fill();});
      button(tools,"Importar horários TXT",[&]{auto p=QFileDialog::getOpenFileName(&d,"Lista de horários",QString(),"TXT (*.txt)");if(p.isEmpty())return;QFile f(p);if(!f.open(QIODevice::ReadOnly)){warn("TXT indisponível.");return;}std::set<int> hours;for(auto h:QString::fromUtf8(f.readAll()).split('\n')){h=h.trimmed();if(h.isEmpty()||h.startsWith('#'))continue;auto t=QTime::fromString(h.section('\t',0,0),"HH:mm");if(!t.isValid()){warn("Horário inválido: "+h);return;}hours.insert(minute(t));}if(hours.empty()){warn("Lista vazia.");return;}replaceHours(hours);});
      button(tools,"47 horários Catarina",[&]{replaceHours({0,255,285,300,320,340,360,380,395,420,470,510,540,570,600,620,640,670,725,745,765,780,795,833,860,880,900,920,940,960,980,1000,1025,1030,1080,1095,1110,1125,1140,1155,1170,1185,1200,1215,1230,1340,1360});});
      auto* bb=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);l->addWidget(bb);connect(bb,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(bb,&QDialogButtonBox::rejected,&d,&QDialog::reject);if(d.exec()!=QDialog::Accepted)return;
      int removed=0;for(auto& b:blocks)if(!rows.contains(b.minuteOfDay)&&!b.codes.empty())++removed;if(QMessageBox::question(this,"Salvar HORÁRIOS",QString("Aplicar a lista única a todas as datas futuras? %1 intervalos preenchidos serão removidos da base. Não publica agora.").arg(removed))!=QMessageBox::Yes)return;
      std::vector<Block> next;for(auto& [m,b]:rows)next.push_back(b);autoPublish->setChecked(false);autoDates.clear();if(!writeMaster19(next)){warn("Falha ao salvar HORARIOS.txt.");return;}blocks=std::move(next);dirty=false;autoVersions.clear();sourceFile=masterPath19();render();state->setText("HORÁRIOS salvo • programação única");
    }
    void exportRange19(){
      if(!master19()){warn("Crie primeiro a programação única em HORÁRIOS.");return;}if(!saveDraft())return;
      QDialog d(this);d.setWindowTitle("Exportar MAPAs por data");auto* f=new QFormLayout(&d);auto* start=new QDateEdit(qMax(currentDate,QDate::currentDate()));start->setCalendarPopup(true);start->setDisplayFormat("dd/MM/yyyy");start->setMinimumDate(QDate::currentDate());auto* end=new QDateEdit(start->date().addDays(6));end->setCalendarPopup(true);end->setDisplayFormat("dd/MM/yyyy");end->setMinimumDate(start->date());connect(start,&QDateEdit::dateChanged,end,&QDateEdit::setMinimumDate);f->addRow("De",start);f->addRow("Até",end);auto* local=new QCheckBox("Exportar para pasta local, sem enviar à Automação");local->setChecked(true);f->addRow(local);auto* bb=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);f->addRow(bb);connect(bb,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(bb,&QDialogButtonBox::rejected,&d,&QDialog::reject);if(d.exec()!=QDialog::Accepted)return;
      if(start->date().daysTo(end->date())>90){warn("Escolha até 91 datas por operação.");return;}if(!catalogReady){warn("Acervo indisponível.");return;}auto dir=local->isChecked()?QDir(workspace).filePath("exportados"):destination;if(dir.isEmpty()||(local->isChecked()?!QDir().mkpath(dir):!QDir(dir).exists())){warn("Destino indisponível.");return;}
      autoPublish->setChecked(false);autoDates.clear();QStringList ok,fail;auto audio=catalog();for(auto day=start->date();day<=end->date();day=day.addDays(1)){try{auto status=publishDay(day,dir,audio,local->isChecked(),false);ok<<day.toString("dd/MM/yyyy");}catch(const std::exception& e){fail<<day.toString("dd/MM/yyyy")+" • "+QString::fromUtf8(e.what());}}
      QMessageBox::information(this,"Exportação por data",QString("%1 datas exportadas.\n%2").arg(ok.size()).arg(fail.isEmpty()?QString("Todas as datas concluídas."):QString("Falhas (MAPAs anteriores preservados):\n")+fail.join('\n')));
    }
'''
 return helper+s
edit('src/midia14_ui.inc',master_ui)
def ui2(s):
 s=rep(s,'QString modelPath(QDate d)const{return','QString modelPath(QDate d)const{if(master19())return masterPath19();return')
 # Only the master pin namespace is used after migration. No old weekday locks.
 s=rep(s,'QStringList pinList(QDate d,int m)const{return','QStringList pinList(QDate d,int m)const{if(master19())return settings.value("fixos/mestre/"+QString::number(m)).toStringList();return')
 s=rep(s,'int m=blocks[i].minuteOfDay;for(auto& [p,v]:positions(currentDate,m))','''int m=blocks[i].minuteOfDay;if(managedPin14(currentDate,m,t)){settings.setValue(simpleSuspendKey14(currentDate,m),true);autoVersions.clear();changed();render();return;}for(auto& [p,v]:positions(currentDate,m))''')
 s=rep(s,'settings.setValue("fixos/data/"+iso(currentDate)+"/"+QString::number(m),v);','settings.setValue(master19()?"fixos/mestre/"+QString::number(m):"fixos/data/"+iso(currentDate)+"/"+QString::number(m),v);')
 # Ensure legacy FIXO rules cannot leak into the single master options.
 s=rep(s,'return o;\n    }','''if(master19()){o.positions.clear();o.pinned.clear();for(auto& b:blocks){int m=b.minuteOfDay;for(auto c:pinList(day,m))o.pinned[m].insert(u(c));}}
      return o;
    }''')
 a=s.index('    void refreshDays(){');b=s.index('    QString selectedFile',a)
 s=s[:a]+'''    void refreshDays(){if(!originLabel)return;originLabel->setText(master19()?QString("HORÁRIOS • base única | exportação: ")+currentDate.toString("dd/MM/yyyy"):QString("Selecione a base em HORÁRIOS"));}\n'''+s[b:]
 return s
edit('src/midia2_ui.inc',ui2)
def pattern(s):
 s=rep(s,'return "padraoSuspenso14/"+iso(day)+"/"+QString::number(m);','return master19()?"padraoSuspenso19/"+QString::number(m):"padraoSuspenso14/"+iso(day)+"/"+QString::number(m);')
 # Existing manually pinned items remain protected even after relaxing the standard.
 s=rep(s,'if(settings.value(suspendKey13(currentDate,b.minuteOfDay)).toBool())return true;','bool suspended=settings.value(suspendKey13(currentDate,b.minuteOfDay)).toBool();')
 s=rep(s,'if(a!=c)return false;','if(!suspended&&a!=c)return false;')
 s=s.replace('Salvar padrão semanal','Salvar padrão único').replace('Padrão semanal salvo','Padrão único salvo')
 return s
edit('src/midia14_ui.inc',pattern)
def main(s):
 s=rep(s,'bool saveDraft(){if(!dirty)return true;','''bool saveDraft(){if(!dirty)return true;if(master19()){if(!writeMaster19(blocks)){state->setText("Falha ao salvar HORARIOS.txt");return false;}dirty=false;autoVersions.clear();state->setText("HORÁRIOS salvo • base única");return true;}''')
 s=rep(s,'bool loadDraft(QDate d){','''bool loadDraft(QDate d){if(master19()){try{blocks=readMaster19(d);sourceFile=masterPath19();refreshPermanentView();return true;}catch(const std::exception& e){warn(QString::fromUtf8(e.what()));return false;}}''')
 s=rep(s,'std::vector<Block> readSavedDay(QDate day){','''std::vector<Block> readSavedDay(QDate day){if(master19()){if(settings.value("feriados/"+iso(day)).toString()=="vazio")return {};return readMaster19(day);}''')
 # Explicit import only through HORARIOS. Single master changes cannot be overwritten by dated import.
 s=rep(s,'void importMap(){','void importMap(){if(master19()){masterHours19();return;}')
 s=rep(s,'void importWeek(){','void importWeek(){masterHours19();return;')
 # Direct deletion of a standard item suspends only this interval's automatic pattern.
 s=rep(s,'cb(t);if(!validPositions(idx,t))','''auto before=t;cb(t);if(simple14()&&!settings.value(simpleSuspendKey14(currentDate,b.minuteOfDay)).toBool()){
        auto o=standard14();std::map<std::string,int> oldManaged,newManaged;for(auto& x:before)if(isManaged14(x,o))++oldManaged[x];for(auto& x:t)if(isManaged14(x,o))++newManaged[x];
        if(oldManaged!=newManaged){auto pins=pinList(currentDate,b.minuteOfDay);for(int j=0;j<int(before.size());++j)if(!isManaged14(before[j],o)&&(pins.contains(groupCode(q(before[j])))||pins.contains(q(before[j]).toUpper()))&&(j>=int(t.size())||!midia5::same(before[j],t[j]))){warn("Posição manual protegida.");return;}settings.setValue(simpleSuspendKey14(currentDate,b.minuteOfDay),true);autoVersions.clear();}
      }if(!validPositions(idx,t))''')
 # Hide parallel generation and legacy weekly/holiday imports; preserve data.
 s=rep(s,'menuAction(mapaMenu,"Importar modelos semanais",[this]{importWeek();});','menuAction(mapaMenu,"HORÁRIOS • programação única",[this]{masterHours19();});')
 s=rep(s,'menuAction(mapaMenu,"Salvar como modelo semanal",[this]{saveModel();});','menuAction(mapaMenu,"Exportar MAPAs por período",[this]{exportRange19();});')
 s=s.replace('menuAction(mapaMenu,"Importar modelo de feriado",[this]{importHoliday();});','').replace('menuAction(mapaMenu,"Programação especial / feriado",[this]{holidayDate();});','')
 s=rep(s,'menuAction(programming,"1. Horários da semana...",[this]{weeklyHours14();});','menuAction(programming,"1. HORÁRIOS • programação única",[this]{masterHours19();});')
 s=rep(s,'auto* smart=programming->addMenu("Ferramentas avançadas");','auto* smart=new QMenu(this);') # legacy tools not exposed
 s=rep(s,'button(nav,"Padrão dos blocos",','button(nav,"HORÁRIOS",[this]{masterHours19();});button(nav,"Padrão dos blocos",')
 # Auto MAPA derives only today + next dates from master; never old drafts.
 s=rep(s,'for(auto& name:dates){auto day=QDate::fromString(QFileInfo(name).completeBaseName(),Qt::ISODate);','''if(master19()){dates.clear();for(int i=0;i<7;++i)dates<<iso(today.addDays(i))+".json";}
        for(auto& name:dates){auto day=QDate::fromString(QFileInfo(name).completeBaseName(),Qt::ISODate);''')
 # Master exceptions must be evaluated at export, not converted to a lost contract.
 s=s.replace('Catarina Mídia — 1.0.18 | homologação','Catarina Mídia — 1.0.19 | homologação').replace('CATARINA MÍDIA  1.0.18','CATARINA MÍDIA  1.0.19')
 return s
edit('src/main.cpp',main)
def rules(s):
 # Remove ineligible advertiser occurrences only from the dated copy, before strict export.
 # The stored master remains untouched. Never remove eligible ads to fit a limit.
 a='auto opt=options(day);'
 i=s.index('midia::Result publishWithPermanent(');j=s.index(a,i)+len(a)
 s=s[:j]+r'''
      if(master19()){for(auto& b:input){if(closed(day,b.minuteOfDay))continue;auto t=maker::gradeTokens(b.codes);t.erase(std::remove_if(t.begin(),t.end(),[&](const std::string& x){auto it=opt.companies.find(u(groupCode(q(x))));if(it==opt.companies.end())return false;auto& c=it->second;auto date=u(iso(day));return !c.enabled||(!c.start.empty()&&date<c.start)||(!c.end.empty()&&date>c.end)||!(c.days&(1u<<(day.dayOfWeek()-1)))||b.minuteOfDay<c.from||b.minuteOfDay>=c.to;}),t.end());b.codes=mapa::join(t);}}
'''+s[j:]
 return s
edit('src/midia5_ui.inc',rules)
edit('src/midia10_ui.inc',lambda s:s.replace('stampFile(draft(day))+"|"+stampFile(modelPath(day))','(master19()?stampFile(masterPath19()):stampFile(draft(day))+"|"+stampFile(modelPath(day)))').replace('button(row,"Simular otimização",[&]{d.accept();optimizeCenter();});','if(!master19())button(row,"Simular otimização",[&]{d.accept();optimizeCenter();});'))
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.18','VERSION 1.0.19'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.18 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.19 - HOMOLOGAÇÃO')+'\n1.0.19: HORARIOS.txt como base única após migração confirmada; antigos modelos e rascunhos preservados, inativos. Exportação por data/período, exceções e vigências aplicadas na cópia diária. Exclusão de item padrão suspende o padrão daquele intervalo; posições manuais mantidas. Não modifica a Automação.\n')


# Revert the unbracketed-name experiment. Restore the exact-name grammar and
# repair ONLY complete known edge-jingle sequences, never isolated words.
def repair19(s):
 helper=r'''    void repairEdgeFragments19(std::vector<Block>& rows)const{
      auto o=standard14();
      for(auto& b:rows){
        auto ts=maker::gradeTokens(b.codes);std::vector<std::string> result;
        auto isNumber=[](const std::string& t){return t.size()==2&&std::all_of(t.begin(),t.end(),[](char c){return c>='0'&&c<='9';});};
        auto hasCode=[&](QString c){return !c.isEmpty()&&std::any_of(ts.begin(),ts.end(),[&](auto& t){return q(t).compare(c,Qt::CaseInsensitive)==0;});};
        auto equal=[&](size_t i,const char* w){return i<ts.size()&&mapa::upper(ts[i])==w;};
        bool changed=false;
        for(size_t i=0;i<ts.size();){
          bool open=i+3<ts.size()&&equal(i,"ABRE")&&equal(i+1,"APOIO")&&equal(i+2,"CULTURAL")&&isNumber(ts[i+3]);
          bool close=i+4<ts.size()&&equal(i,"FECHA")&&equal(i+1,"APOIO")&&equal(i+2,"CULTURAL")&&equal(i+3,"SAIDA")&&isNumber(ts[i+4]);
          if(!open&&!close){result.push_back(ts[i++]);continue;}
          size_t count=open?4:5;std::string name;for(size_t k=0;k<count;++k){if(k)name+=" ";name+=ts[i+k];}
          auto code=o.value(open?"first":"last").toString();if(code.isEmpty())code=open?"ABREAPOIOS":"FECHAAPOIOS";
          // The selected edge code already supplies this jingle: discard only
          // the duplicated broken name. Without a code, keep the original name
          // as a single exact-file reference instead of losing the insertion.
          if(!hasCode(code))result.push_back("["+name+"]");
          i+=count;changed=true;
        }
        if(changed)b.codes=mapa::join(result);
      }
    }
'''
 s=rep(s,'    ExportCheck verifyExport(',helper+'    ExportCheck verifyExport(')
 s=rep(s,'auto bytes=q(exportEdgeNames18(result.txt,cutoff)).toUtf8();','auto bytes=q(result.txt).toUtf8();')
 s=rep(s,'blocks=std::move(staged);sourceFile=o.value("source").toString();','repairEdgeFragments19(staged);blocks=std::move(staged);sourceFile=o.value("source").toString();')
 s=rep(s,'blocks=readMaster19(d);sourceFile=masterPath19();','blocks=readMaster19(d);repairEdgeFragments19(blocks);sourceFile=masterPath19();')
 s=rep(s,'auto input=readSavedDay(day);','auto input=readSavedDay(day);repairEdgeFragments19(input);')
 # Prevent old experiment from persisting in the editor or new master.
 s=rep(s,'blocks=std::move(r.blocks);sourceFile=f;','repairEdgeFragments19(r.blocks);blocks=std::move(r.blocks);sourceFile=f;')
 return s
edit('src/main.cpp',repair19)
edit('LEIA_PRIMEIRO.txt',lambda s:s+'\nRevisão 1.0.19: restaura colchetes na exportação e corrige sequências completas ABRE APOIO CULTURAL NN / FECHA APOIO CULTURAL SAIDA NN fragmentadas pelo teste anterior. Se o código de rodízio da borda já existe, remove a duplicata; caso contrário preserva o nome inteiro. Nunca remove palavras isoladas. MAPAs anteriores não são alterados automaticamente.\n')
