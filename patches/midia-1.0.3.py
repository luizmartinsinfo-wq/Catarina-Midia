from pathlib import Path
import sys
root=Path(sys.argv[1])
def patch(file,pairs):
 p=root/file;s=p.read_text(encoding='utf-8')
 for a,b in pairs:
  if a not in s: raise RuntimeError(f'{file}: missing {a[:120]}')
  s=s.replace(a,b,1)
 p.write_text(s,encoding='utf-8')
patch('src/automacao/legacy_txt_plan.cpp',[
 ('std::string dayIso(sys_days d) {','''bool weekdayMatches(std::string name,int day){
    static const std::array<const char*,7> shorts={"DOM","SEG","TER","QUA","QUI","SEX","SAB"};
    name=normalize(name);if(name.ends_with(":"))name.pop_back();name=trim(name);
    if(name.starts_with("MAPA")||name.starts_with("GRADE")){
        name=trim(name.substr(name.starts_with("MAPA")?4:5));
        while(!name.empty()&&(name.front()=='-'||name.front()=='_'))name=trim(name.substr(1));
    }
    if(name.ends_with(" FEIRA"))name.resize(name.size()-6);
    return name==weekdayName(day)||name==shorts.at(day)||(day==6&&name=="SABA")||(day==1&&(name=="SEGUN"||name=="SEGUE"));
}
std::string dayIso(sys_days d) {'''),
 ('if (preferDaily) if (auto file=matching(legacyDate(date));file) return file;','''if(preferDaily){
    for(const auto& n:{source+legacyDate(date),source+" "+legacyDate(date),source+"-"+legacyDate(date),source+"_"+legacyDate(date),legacyDate(date),source+dayIso(date),dayIso(date)})
        if(auto file=matching(n);file)return file;
    }'''),
 ('if (auto file=matching(weekdayName(dow));file) return file;','''if(auto file=matching(weekdayName(dow));file)return file;
    for(auto& f:files)if(weekdayMatches(asUtf8(f.stem()),dow))return f;'''),
 ('if(section=="TODOS") {anyDay=true;continue;}','''if(section=="TODOS") {anyDay=true;continue;}
        if(section=="FERIADO"){anyDay=normalize(asUtf8(p.stem()))=="FERIADO";sectionDay=-1;continue;}'''),
 ('if(section==weekdayName(i))','if(weekdayMatches(section,i))')
])
patch('src/midia2.hpp',[
 ('std::map<int,Limit> limits;','std::map<int,Limit> limits;\n std::map<int,std::set<std::string>> pinned;'),
 ('e.protect=protectedToken(e.token);','e.protect=protectedToken(e.token)||(opt.pinned.contains(moment.minute)&&(opt.pinned.at(moment.minute).contains(mapa::upper(e.token))||opt.pinned.at(moment.minute).contains(e.code)));'),
 ('if(e.keep)for(auto [p,other]:accepted)','if(e.keep&&!e.protect)for(auto [p,other]:accepted)'),
 ('if(lim.mode==1&&protectedSeconds>lim.seconds)','if(lim.mode==1&&protectedSeconds>lim.seconds)')])
# Centralized folder, one editor lock, local UI/cache, no server.
p=root/'src/main.cpp';s=p.read_text(encoding='utf-8')
def rep(a,b):
 global s
 if a not in s: raise RuntimeError('main: missing '+a[:120])
 s=s.replace(a,b,1)
rep('#include <QPainter>','#include <QPainter>\n#include <QLockFile>\n#include <QDirIterator>\n#include <random>')
rep('QSettings settings{"CatarinaFM","CatarinaMidia"}; MakerAppearance theme;','QSettings settings{QDir(QCoreApplication::applicationDirPath()).filePath("DADOS/comercial.ini"),QSettings::IniFormat}; QSettings localSettings{"CatarinaFM","CatarinaMidiaLocal"}; MakerAppearance theme;')
rep('workspace=QStandardPaths::writableLocation(QStandardPaths::AppLocalDataLocation);','workspace=QDir(QCoreApplication::applicationDirPath()).filePath("DADOS");')
rep('sourceFolder=settings.value("acervo").toString();','sourceFolder=absoluteSetting(settings.value("acervo","..").toString());')
rep('destination=settings.value("destinoMapa").toString();','destination=absoluteSetting(settings.value("destinoMapa","../MAPAS").toString());')
rep('settings.setValue("acervo",f);','settings.setValue("acervo",portableSetting(f));')
rep('settings.setValue("destinoMapa",destination);','settings.setValue("destinoMapa",portableSetting(destination));')
rep('QDir::cleanPath(sourceFolder).toCaseFolded()+"|"+filename.toCaseFolded()','portableSetting(sourceFolder).toCaseFolded()+"|"+filename.toCaseFolded()')
rep('mapa::resolve(u(filename),u(assigned(filename)))','mapa::resolve(u(QFileInfo(filename).fileName()),u(assigned(filename)))')
s=s.replace('QFileInfo(item->data(Qt::UserRole+1).toString()).fileName()','QDir(sourceFolder).relativeFilePath(item->data(Qt::UserRole+1).toString())')
rep('MakerAppearance::load(settings)','MakerAppearance::load(localSettings)')
rep('theme.save(settings)','theme.save(localSettings)')
s=s.replace('settings.setValue("acervoEsquerda"','localSettings.setValue("acervoEsquerda"').replace('settings.value("acervoEsquerda"','localSettings.value("acervoEsquerda"')
rep('QStringList files(const QString& root)const{QStringList out;for(const auto& f:QDir(root).entryInfoList(QDir::Files|QDir::NoSymLinks,QDir::Name)){if(!f.isReadable()||f.size()<=0)continue;if(!QStringList{"mp3","wav","flac","ogg","aac","m4a","wma","opus","aif","aiff","mp2"}.contains(f.suffix().toLower()))continue;out<<f.fileName();}return out;}','''QStringList files(const QString& root)const{
 QStringList out;QDir base(root);QStringList dirs;auto categories=QStringList{"COMERCIAIS","SPOTS","CHAMADAS","VINHETAS","VINHETAS CANTADAS","VINHETAS PROGRAMAS","LOCUÇÕES","LOCUCOES","MÚSICAS","MUSICAS","TRILHAS","HORA CERTA","TTS"};
 for(auto& d:base.entryInfoList(QDir::Dirs|QDir::NoDotAndDotDot|QDir::NoSymLinks,QDir::Name))if(categories.contains(d.fileName(),Qt::CaseInsensitive))dirs<<d.absoluteFilePath();
 auto take=[&](const QFileInfo& f){if(f.isReadable()&&f.size()>0&&QStringList{"mp3","wav","flac","ogg","aac","m4a","wma","opus","aif","aiff","mp2"}.contains(f.suffix().toLower()))out<<base.relativeFilePath(f.absoluteFilePath());};
 for(auto& f:base.entryInfoList(QDir::Files|QDir::NoSymLinks,QDir::Name))take(f);
 if(dirs.isEmpty()&&QFileInfo(root).fileName().compare("Catarina Automação FM",Qt::CaseInsensitive)!=0)dirs<<root;
 for(auto& d:dirs){QDirIterator it(d,QDir::Files|QDir::NoSymLinks,QDirIterator::Subdirectories);while(it.hasNext()){it.next();take(it.fileInfo());}}
 out.removeDuplicates();out.sort(Qt::CaseInsensitive);return out;
}''')
s=s.replace('midia::nameToken(u(f))','midia::nameToken(u(QFileInfo(f).fileName()))')
s=s.replace('a.push_back({u(f),rules.value','a.push_back({u(QFileInfo(f).fileName()),rules.value')
rep('void scan(){if(sourceFolder.isEmpty())','void scan(){reloadTts();if(sourceFolder.isEmpty())')
rep('for(auto& c:commands)list<<q(c);','for(auto& c:commands)if(!dynamicTts.contains(c))list<<q(c);')
rep('commands=std::move(next);settings.setValue("comandos",s);','commands=std::move(next);settings.setValue("comandos",s);ttsEntries.clear();dynamicTts.clear();reloadTts();refreshLibrary();')
rep('if(!n||n.inactive)item->setForeground(QColor("#e1b75c"));if(item->data(Qt::UserRole+1).toString()==previous)library->setCurrentItem(item);}highlight(selectedCode); }','''if(!n||n.inactive)item->setForeground(QColor("#e1b75c"));if(item->data(Qt::UserRole+1).toString()==previous)library->setCurrentItem(item);}
 for(auto it=ttsEntries.cbegin();it!=ttsEntries.cend();++it){auto title=it.value().value("nome").toString();if(!filter.isEmpty()&&!(title+" "+it.key()).contains(filter,Qt::CaseInsensitive))continue;auto* item=new QListWidgetItem("TTS • "+title+" ("+it.key()+")",library);item->setData(Qt::UserRole,it.key());item->setToolTip("Comando dinâmico da Automação; áudio gerado na hora");item->setForeground(QColor("#6cb5e8"));}
 highlight(selectedCode); }''')
# Week selector becomes calendar only.
start=s.index('daysBar=new QTabBar;');end=s.index('split=new QSplitter;',start)
s=s[:start]+'originLabel=new QLabel;nav->addWidget(originLabel);'+s[end:]
rep('button(top,"Quantificar",[this]{quantify();});button(top,"Anunciantes",[this]{advertiserCenter();});','')
rep('button(nav,"+ Intervalo",[this]{newBlock();});button(nav,"Salvar como modelo",[this]{saveModel();});button(nav,"Tempo dos comandos",[this]{commandTimes();});compact=new QCheckBox("Só códigos");nav->addWidget(compact);','''compact=new QCheckBox("Só códigos");compact->hide();button(nav,"Recolher tudo",[this]{expandedHours.clear();collapsedHours.clear();compact->setChecked(true);render();});button(nav,"Expandir tudo",[this]{expandedHours.clear();collapsedHours.clear();compact->setChecked(false);render();});''')
# Top menus instead of long row of buttons.
start=s.index('button(top,"Importar TXT"');end=s.index('auto* nav=new QHBoxLayout;',start)
s=s[:start]+'''auto* mapaMenu=menuBar()->addMenu("MAPA");
 menuAction(mapaMenu,"Importar TXT da data",[this]{importMap();});
 menuAction(mapaMenu,"Importar modelos semanais",[this]{importWeek();});
 menuAction(mapaMenu,"Importar modelo de feriado",[this]{importHoliday();});
 menuAction(mapaMenu,"Programação especial / feriado",[this]{holidayDate();});
 menuAction(mapaMenu,"Salvar como modelo semanal",[this]{saveModel();});
 mapaMenu->addSeparator();menuAction(mapaMenu,"Adicionar intervalo",[this]{newBlock();});
 menuAction(mapaMenu,"Excluir intervalo...",[this]{removeBlock();});
 menuAction(mapaMenu,"Salvar",[this]{saveDraft();});
 menuAction(mapaMenu,"Exportar data local",[this]{publishMap(true,true);});
 menuAction(mapaMenu,"Publicar data agora",[this]{scan();publishMap(true);});
 auto* commercial=menuBar()->addMenu("Anunciantes");menuAction(commercial,"Central de anunciantes",[this]{advertiserCenter();});menuAction(commercial,"Quantificar",[this]{quantify();});
 auto* smart=menuBar()->addMenu("Programação inteligente");menuAction(smart,"Distribuir anunciante",[this]{chooseProgram();});menuAction(smart,"Variar sequência desta data",[this]{varyCurrent();});menuAction(smart,"Faixas sem comerciais",[this]{gapDialog();});
 auto* config=menuBar()->addMenu("Configurações");menuAction(config,"Destino dos MAPAs",[this]{configureNetwork();});menuAction(config,"Comandos",[this]{commandDialog();});menuAction(config,"Tempo dos comandos",[this]{commandTimes();});menuAction(config,"Pasta de atalhos TTS",[this]{chooseTts();});
 autoPublish=new QCheckBox("Auto MAPA");top->addWidget(autoPublish);autoPublish->setChecked(false);button(top,"Publicar agora",[this]{scan();publishMap(true);});'''+s[end:]
rep('sl->addWidget(new QLabel("ACERVO COMERCIAL"));','sl->addWidget(new QLabel("ACERVO / COMANDOS TTS"));')
rep('button(sl,"Selecionar pasta (leitura)",[this]{chooseAcervo();});','button(sl,"Pasta de acervo",[this]{chooseAcervo();});button(sl,"Hora certa TTS",[this]{insertTtsGlobal(true);});')
# Fixed and TTS options inside item context menu.
rep('auto* prop=menu.addAction("Propriedades / horários");','auto* prop=menu.addAction("Propriedades / horários");auto* pin=menu.addAction(at>=0&&pinned(currentDate,blocks[i].minuteOfDay,item->data(Qt::UserRole).toString())?"Remover FIXO":"Marcar FIXO");pin->setEnabled(at>=0);auto* tts=menu.addAction("Inserir Hora Certa TTS");auto* ttsAny=menu.addAction("Inserir outro TTS");')
rep('else if(a==listen)previewBlock(i,at);','else if(a==pin){togglePin(i,item->data(Qt::UserRole).toString());}else if(a==tts||a==ttsAny){insertTts(i,at,a==tts);}else if(a==listen)previewBlock(i,at);')
rep('auto* it=new QListWidgetItem(shown,list);','if(pinned(currentDate,m,token))shown="🔒 "+shown;auto* it=new QListWidgetItem(shown,list);')
# Menu for interval deletion.
rep('auto* limit=menu.addAction("Tempo do bloco...");auto* a=menu.exec','auto* limit=menu.addAction("Tempo do bloco...");auto* remove=menu.addAction("Excluir intervalo");auto* a=menu.exec')
rep('if(a==limit)limitDialog(m);else if(a==resize)','if(a==remove){deleteHour(m);return;}if(a==limit)limitDialog(m);else if(a==resize)')
# Respect deliberate empty dates; variation is explicit and weekly fallback can be generated safely.
rep('blocks=std::move(staged);sourceFile=o.value("source").toString();return true;','blocks=std::move(staged);sourceFile=o.value("source").toString();if(!daily&&catalogReady)blocks=varied(blocks,d);return true;')
rep('return result;}\n    QString publishDay','return daily?result:varied(result,day);}\n    QString publishDay')
# Do not publish if access is lost, and explicitly sync shared INI before publish.
rep('void publishMap(bool manual,bool local=false){if(!saveDraft())return;','void publishMap(bool manual,bool local=false){settings.sync();if(settings.status()!=QSettings::NoError||!QFileInfo(workspace).isWritable()){state->setText("Base compartilhada indisponível");return;}if(!saveDraft())return;')
rep('Catarina Mídia — 1.0.2 | homologação','Catarina Mídia — 1.0.3 | homologação')
rep('CATARINA MÍDIA  1.0.2','CATARINA MÍDIA  1.0.3')
rep('Window w;w.show();return app.exec();','''auto base=QDir(QCoreApplication::applicationDirPath()).filePath("DADOS");
 if(!QDir().mkpath(base)){QMessageBox::critical(nullptr,"Catarina Mídia","Não foi possível acessar a base central DADOS. Verifique as permissões da pasta compartilhada.");return 1;}
 QLockFile lock(QDir(base).filePath("edicao.lock"));lock.setStaleLockTime(0);
 if(!lock.tryLock(0)){QMessageBox::warning(nullptr,"Catarina Mídia","A base já está em uso em outro computador ou não permite gravação. Feche a outra sessão antes de editar. Não exclua o bloqueio com uma sessão ativa.");return 2;}
 Window w;w.show();return app.exec();''')
p.write_text(s,encoding='utf-8')
p=root/'src/midia2_ui.inc';s=p.read_text(encoding='utf-8')
s=s.replace('settings.value("duracao/','localSettings.value("duracao/').replace('settings.setValue("duracao/','localSettings.setValue("duracao/')
s=s.replace('midia::nameToken(u(f))','midia::nameToken(u(QFileInfo(f).fileName()))')
s=s.replace('lengths.value(QFileInfo(path).fileName(),-1)','lengths.value(QDir(sourceFolder).relativeFilePath(path),-1)').replace('lengths.value(QFileInfo(f).fileName(),-1)','lengths.value(QDir(sourceFolder).relativeFilePath(f),-1)')
s=s.replace('QTabBar* daysBar=nullptr;QString copiedToken;','QTabBar* daysBar=nullptr;QString copiedToken;QLabel* originLabel=nullptr;QMap<QString,QJsonObject> ttsEntries;std::set<std::string> dynamicTts;')
a=s.index('    void refreshDays(){');b=s.index('    QString selectedFile',a)
s=s[:a]+r'''    void refreshDays(){if(!originLabel)return;auto day=QLocale(QLocale::Portuguese,QLocale::Brazil).dayName(currentDate.dayOfWeek());auto mode=settings.value("feriados/"+iso(currentDate)).toString();originLabel->setText(day+" • "+(mode.isEmpty()?(QFileInfo::exists(draft(currentDate))||dirty?"DIÁRIO":"MODELO SEMANAL"):"FERIADO / ESPECIAL"));}
'''+s[b:]
s=s.replace('if(at<int(t.size())&&mapa::upper(t[at])=="APOIOCULT")continue;','if(at<int(t.size())&&mapa::upper(t[at])=="APOIOCULT")continue;if(at>0&&at<int(t.size())&&pinned(currentDate,next[idx].minuteOfDay,q(t[at-1]))&&pinned(currentDate,next[idx].minuteOfDay,q(t[at])))continue;')
s=s.replace('std::stable_sort(order.begin(),order.end(),','std::mt19937 rng(unsigned(currentDate.toJulianDay()));std::shuffle(order.begin(),order.end(),rng);std::stable_sort(order.begin(),order.end(),')
s=s.replace('return o;\n    }','''for(auto k:settings.allKeys())if(k.startsWith("fixos/")){auto prefixDay="fixos/data/"+iso(day)+"/";auto prefixWeek="fixos/semana/"+QString::number(day.dayOfWeek())+"/";if(k.startsWith(prefixDay)||k.startsWith(prefixWeek)){bool ok=false;int m=k.section('/',-1).toInt(&ok);if(ok)for(auto v:pinList(day,m))o.pinned[m].insert(u(v));}}
      return o;
    }''',1)
s+=r'''
    QString absoluteSetting(QString v)const{return QDir::isAbsolutePath(v)?QDir::cleanPath(v):QDir::cleanPath(QDir(QCoreApplication::applicationDirPath()).absoluteFilePath(v));}
    QString portableSetting(QString v)const{auto rel=QDir(QCoreApplication::applicationDirPath()).relativeFilePath(v);return QDir::isAbsolutePath(rel)?QDir::cleanPath(v):rel;}
    void menuAction(QMenu* m,QString text,std::function<void()> f){connect(m->addAction(text),&QAction::triggered,this,[f]{f();});}
    QStringList pinList(QDate d,int m)const{return settings.value("fixos/data/"+iso(d)+"/"+QString::number(m),settings.value("fixos/semana/"+QString::number(d.dayOfWeek())+"/"+QString::number(m))).toStringList();}
    bool pinned(QDate d,int m,QString t)const{return midia2::protectedToken(u(t))||pinList(d,m).contains(groupCode(t))||pinList(d,m).contains(t.toUpper());}
    void togglePin(int i,QString t){if(i<0||i>=int(blocks.size())||midia2::protectedToken(u(t)))return;int m=blocks[i].minuteOfDay;auto v=pinList(currentDate,m);auto code=groupCode(t);if(v.contains(code))v.removeAll(code);else v<<code;settings.setValue("fixos/data/"+iso(currentDate)+"/"+QString::number(m),v);settings.sync();changed();render();}
    void deleteHour(int m){if(QMessageBox::question(this,"Excluir intervalo","Excluir o intervalo "+q(mapa::hour(m))+" desta data?")!=QMessageBox::Yes)return;blocks.erase(std::remove_if(blocks.begin(),blocks.end(),[m](auto& b){return b.minuteOfDay==m;}),blocks.end());changed();render();}
    void removeBlock(){QStringList hs;for(auto& b:blocks)hs<<q(mapa::hour(b.minuteOfDay));if(hs.isEmpty())return;bool ok=false;auto h=QInputDialog::getItem(this,"Excluir intervalo","Horário",hs,0,false,&ok);if(ok){auto t=QTime::fromString(h,"HH:mm");if(t.isValid())deleteHour(minute(t));}}
    void chooseProgram(){QStringList labels;for(auto v:advertisers)labels<<v.toObject().value("name").toString();if(labels.isEmpty()){advertiserCenter();return;}bool ok=false;auto v=QInputDialog::getItem(this,"Programação inteligente","Anunciante",labels,0,false,&ok);if(ok)programAdvertiser(labels.indexOf(v));}
    std::vector<Block> varied(std::vector<Block> original,QDate d){
      if(!catalogReady||original.empty())return original;auto trial=original;std::mt19937 rng(unsigned(d.toJulianDay()));
      for(auto& b:trial){auto ts=maker::gradeTokens(b.codes);size_t first=0;while(first<ts.size()){if(pinned(d,b.minuteOfDay,q(ts[first]))){++first;continue;}size_t end=first+1;while(end<ts.size()&&!pinned(d,b.minuteOfDay,q(ts[end])))++end;std::shuffle(ts.begin()+first,ts.begin()+end,rng);first=end;}b.codes=mapa::join(ts);}
      try{auto o=options(d);auto audio=catalog();auto a=midia2::publish(original,audio,gaps,commands,u(iso(d)),o);auto b=midia2::publish(trial,audio,gaps,commands,u(iso(d)),o);for(auto [c,n]:a.counts)if(b.counts[c]<n)return original;if(b.skipped>a.skipped)return original;return trial;}catch(...){return original;}
    }
    void varyCurrent(){if(QMessageBox::question(this,"Variar sequência","Redistribuir a ordem dos itens livres, preservando os FIXOS e sem reduzir as inserções elegíveis?")!=QMessageBox::Yes)return;blocks=varied(blocks,currentDate);changed();render();}
    QString holidayPath()const{return QDir(workspace).filePath("modelos/feriado.json");}
    void importHoliday(){auto f=QFileDialog::getOpenFileName(this,"Modelo de feriado",QDir(QCoreApplication::applicationDirPath()).absoluteFilePath("../MAPAS"),"TXT (*.txt)");if(f.isEmpty())return;auto r=catarina::txt::readMapFile(path(f),u(iso(currentDate)));if(!r.errors.empty()){warn(q(r.errors.front()));return;}QJsonArray a;for(auto& b:r.blocks)a.append(QJsonObject{{"minute",b.minuteOfDay},{"codes",q(b.codes)},{"program",q(b.program)},{"fixed",b.hardStart}});if(!write(holidayPath(),QJsonDocument(QJsonObject{{"source",f},{"blocks",a}}).toJson()))warn("Não foi possível salvar o modelo de feriado.");else state->setText("Modelo FERIADO salvo.");}
    void holidayDate(){
      QStringList modes{"Sem intervalos comerciais","Usar modelo FERIADO","Voltar ao modelo semanal (remover rascunho desta data)"};bool ok=false;auto mode=QInputDialog::getItem(this,"Programação especial — "+currentDate.toString("dd/MM/yyyy"),"Escolha",modes,0,false,&ok);if(!ok)return;int idx=modes.indexOf(mode);if(QMessageBox::question(this,"Confirmar","Substituir o MAPA diário selecionado? O modelo semanal não será alterado.")!=QMessageBox::Yes)return;
      if(idx==2){if(QFileInfo::exists(draft(currentDate))&&!QFile::remove(draft(currentDate))){warn("Falha ao remover rascunho.");return;}settings.remove("feriados/"+iso(currentDate));dirty=false;blocks.clear();sourceFile.clear();loadDraft(currentDate);render();return;}
      std::vector<Block> special;QString source="FERIADO — SEM INTERVALOS";
      if(idx==1){QFile f(holidayPath());if(!f.open(QIODevice::ReadOnly)){warn("Importe o modelo FERIADO primeiro.");return;}QJsonParseError error;auto doc=QJsonDocument::fromJson(f.readAll(),&error);auto o=doc.object();if(error.error!=QJsonParseError::NoError||!o.value("blocks").isArray()){warn("Modelo FERIADO inválido.");return;}for(auto v:o.value("blocks").toArray()){auto b=v.toObject();int m=b.value("minute").toInt(-1);if(m<0||m>=1440){warn("Horário inválido.");return;}special.push_back({"",u(iso(currentDate)),m,"MAPA",u(b.value("codes").toString()),u(b.value("program").toString()),"",b.value("fixed").toBool()});}source=o.value("source").toString();}
      blocks=std::move(special);sourceFile=source;settings.setValue("feriados/"+iso(currentDate),idx==0?"vazio":"modelo");changed();saveDraft();render();
    }
    void chooseTts(){auto f=QFileDialog::getExistingDirectory(this,"Pasta GRADES com TTS_ATALHOS.json",absoluteSetting(settings.value("pastaTts","../GRADES").toString()));if(f.isEmpty())return;settings.setValue("pastaTts",portableSetting(f));reloadTts();refreshLibrary();render();}
    void reloadTts(){
      QMap<QString,QJsonObject> found;QFile f(QDir(absoluteSetting(settings.value("pastaTts","../GRADES").toString())).filePath("TTS_ATALHOS.json"));
      if(f.open(QIODevice::ReadOnly)){QJsonParseError error;auto doc=QJsonDocument::fromJson(f.readAll(),&error);if(error.error==QJsonParseError::NoError)for(auto v:doc.object().value("atalhos").toArray()){auto a=v.toObject();auto code=a.value("codigo").toString().trimmed().toUpper();if(mapa::codeValid(u(code)))found[code]=a;}}
      if(found==ttsEntries)return;for(auto c:dynamicTts)commands.erase(c);dynamicTts.clear();ttsEntries=found;for(auto it=found.cbegin();it!=found.cend();++it)if(commands.insert(u(it.key())).second)dynamicTts.insert(u(it.key()));
      if(library)refreshLibrary();
    }
    void insertTts(int i,int at,bool hour){reloadTts();QStringList labels,codes;for(auto it=ttsEntries.cbegin();it!=ttsEntries.cend();++it){if(hour&&!it.value().value("hora_certa").toBool())continue;labels<<it.value().value("nome").toString()+" — "+it.key();codes<<it.key();}if(labels.isEmpty()){warn("Nenhum atalho TTS "+QString(hour?"de Hora Certa ":"")+"encontrado em TTS_ATALHOS.json. Configure a pasta GRADES e cadastre o atalho na Automação.");return;}bool ok=false;auto label=QInputDialog::getItem(this,"Inserir TTS","Atalho da Automação",labels,0,false,&ok);if(!ok)return;auto code=codes.at(labels.indexOf(label));mutate(i,[&](auto& ts){int pos=at<0?int(ts.size()):std::clamp(at+1,0,int(ts.size()));if(at<0){auto it=std::find(ts.begin(),ts.end(),"APOIOSAIDA");pos=int(it-ts.begin());}ts.insert(ts.begin()+pos,u(code));});}
    void insertTtsGlobal(bool hour){QStringList times;for(auto& b:blocks)times<<q(mapa::hour(b.minuteOfDay));if(times.isEmpty()){warn("Crie um intervalo primeiro.");return;}bool ok=false;auto label=QInputDialog::getItem(this,"Inserir Hora Certa TTS","Intervalo",times,0,false,&ok);if(ok)insertTts(times.indexOf(label),-1,hour);}
'''
# Save fixed rules into template explicitly.
s=s.replace('if(!write(modelPath(currentDate),QJsonDocument(QJsonObject{{"source",sourceFile},{"blocks",a}}).toJson()))warn("Falha ao salvar modelo.");','if(!write(modelPath(currentDate),QJsonDocument(QJsonObject{{"source",sourceFile},{"blocks",a}}).toJson()))warn("Falha ao salvar modelo.");else for(auto& b:blocks)settings.setValue("fixos/semana/"+QString::number(currentDate.dayOfWeek())+"/"+QString::number(b.minuteOfDay),pinList(currentDate,b.minuteOfDay));')
p.write_text(s,encoding='utf-8')
p=root/'CMakeLists.txt';p.write_text(p.read_text(encoding='utf-8').replace('VERSION 1.0.2','VERSION 1.0.3'),encoding='utf-8')
(root/'LEIA_PRIMEIRO.txt').write_text('''CATARINA MÍDIA 1.0.3 - HOMOLOGAÇÃO
No PC do ar, extraia todo o ZIP para C:\\Catarina Automação FM\\CATARINA MIDIA.
Compartilhe a pasta Catarina Automação FM com permissão de leitura e gravação para operadores autorizados.
Nos outros PCs crie um atalho UNC para CATARINA MIDIA\\Catarina Midia.exe. O programa executa no PC cliente; dados em CATARINA MIDIA\\DADOS.
Uma sessão editora por vez (bloqueio compartilhado). Feche o programa antes de trocar de computador ou atualizar. Em caso de queda, verifique que nenhuma sessão está ativa antes de limpar um bloqueio residual.
Não copie configurações antigas do notebook. Tema e cache de duração são locais. A base de dados é nova.
Calendário seleciona a data; modelos semanais reconhecem abreviações e nomes por extenso. MAPA diário tem prioridade.
Feriado: menu MAPA, importe o modelo FERIADO ou marque uma data sem intervalos. Exportação manual somente da data.
Menu Programação inteligente: variar ordem preserva fixos e procura não reduzir inserções elegíveis. Fixos são por código/intervalo; marque cada integrante da sequência. APOIOCULT/APOIOSAIDA sempre protegidos no limite. A validade e disponibilidade continuam obrigatórias.
Acervo: pasta raiz da Automação, comerciais, spots, chamadas, vinhetas, locuções, músicas e trilhas existentes. Arquivos com nomes iguais em pastas diferentes devem ser diferenciados.
TTS: lê GRADES/TTS_ATALHOS.json publicado pela Automação; selecione o atalho de Hora Certa, não uma gravação de horário fixo. Configure a duração estimada do comando para usar limites.
Auto MAPA começa desligado. Teste a publicação e a execução de TTS dentro do MAPA em ambiente de homologação antes de ir ao ar.
Maker e motor da Automação não são modificados nesta compilação. Backup periódico, acesso simultâneo de editores e instalador MSI/EXE ainda não incluídos.
''',encoding='utf-8')

p=root/'tests/midia2_test.cpp';s=p.read_text(encoding='utf-8')
s=s.replace('#include <iostream>','#include <iostream>\n#include <filesystem>\n#include <fstream>')
needle=' std::cout<<"MIDIA RULES OK\\n";'
if needle not in s:raise RuntimeError('test anchor missing')
s=s.replace(needle,r''' opt.duration["APOIOSAIDA"]=5;opt.limits[510]={180,1};opt.pinned[510].insert("D");
 auto fixed=filter(e,opt,m);check(fixed.entries[4].keep&&fixed.entries.back().keep&&fixed.actual<=180,"fixed audio protected from trimming");
 namespace fs=std::filesystem;auto folder=fs::temp_directory_path()/"catarina_midia_week_alias_test";fs::remove_all(folder);fs::create_directories(folder);
 auto save=[&](const char* name,const char* text){std::ofstream f(folder/name,std::ios::binary);f<<text;};
 save("QUA.txt","08:00 C010\n");save("QUINTA.txt","09:00 C011\n");save("SABA.txt","10:00 C012\n");save("DOM.txt","11:00 C013\n");save("Mapa09-12-2026.txt","# DIA SEM INTERVALOS\n");save("Mapa10-12-2026.txt","12:00 C014\n");
 auto weekly=catarina::txt::readWindow({},folder,"2026-12-09",5,false);check(weekly.errors.empty()&&weekly.blocks.size()==4&&weekly.blocks[0].minuteOfDay==480&&weekly.blocks[1].minuteOfDay==540,"weekly abbreviations and full names, ignores daily");
 auto daily=catarina::txt::readWindow({},folder,"2026-12-09",2,true);check(daily.errors.empty()&&daily.blocks.size()==1&&daily.blocks[0].minuteOfDay==720,"empty daily priority and prefixed daily names");fs::remove_all(folder);
 std::cout<<"MIDIA RULES OK\n";''')
p.write_text(s,encoding='utf-8')
