from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]); here=Path(__file__).parent
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:150])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding='utf-8');f.write_text(fn(s),encoding='utf-8')
shutil.copyfile(here/'midia10_ui.inc',root/'src/midia10_ui.inc')
def main(s):
 a=s.index('    void refreshLibrary(){');b=s.index('    QString groupCode(',a);s=s[:a]+s[b:]
 a=s.index('    void preview(){');b=s.index('\n',a);s=s[:a]+s[b:]
 s=rep(s,'public:\n    Window(){','#include "midia10_ui.inc"\npublic:\n    Window(){')
 a=s.index('sl->addWidget(new QLabel("ACERVO / COMANDOS TTS"));');b=s.index('split->addWidget(side);',a)
 s=s[:a]+r'''initBrowser();auto* bread=new QHBoxLayout;sl->addLayout(bread);browserBack=new QToolButton;browserBack->setIcon(style()->standardIcon(QStyle::SP_ArrowBack));browserBack->setToolTip("Voltar");bread->addWidget(browserBack);browserLabel=new QLabel("Todas as pastas");bread->addWidget(browserLabel,1);connect(browserBack,&QToolButton::clicked,this,[this]{auto p=browserFolder.lastIndexOf('/');enterFolder(p<0?QString():browserFolder.left(p));});search=new QLineEdit;search->setClearButtonEnabled(true);sl->addWidget(search);library=new AudioList;library->setObjectName("acervoList");library->setDragEnabled(true);sl->addWidget(library,1);
 auto* acervoMenu=menuBar()->addMenu("Acervo");menuAction(acervoMenu,"Raiz do acervo",[this]{chooseAcervo();});menuAction(acervoMenu,"Adicionar pasta",[this]{addFolder();});menuAction(acervoMenu,"Mostrar / ocultar pastas",[this]{showFolders();});menuAction(acervoMenu,"Atualizar acervo",[this]{scan();});auto* view=acervoMenu->addMenu("Exibir pastas");menuAction(view,"Ícones grandes",[this]{folderMode("large");});menuAction(view,"Ícones médios",[this]{folderMode("medium");});menuAction(view,"Lista",[this]{folderMode("list");});menuAction(acervoMenu,"Cadastrar / editar código",[this]{if(library->currentItem()&&!library->currentItem()->data(Qt::UserRole+1).toString().isEmpty())editCode();});menuAction(acervoMenu,"Regras do áudio",[this]{if(library->currentItem()&&!library->currentItem()->data(Qt::UserRole+1).toString().isEmpty())editRule();});menuAction(acervoMenu,"Simular data e horário",[this]{simulate();});menuAction(acervoMenu,"Hora certa TTS",[this]{insertTtsGlobal(true);});
 '''+s[b:]
 s=rep(s,'auto* nav=new QHBoxLayout;l->addLayout(nav);','initCue(l);auto* nav=new QHBoxLayout;l->addLayout(nav);')
 s=rep(s,'output.setVolume(0.7f);','output.setVolume(localSettings.value("preescuta/volume",70).toInt()/100.f);')
 s=rep(s,'connect(search,&QLineEdit::textChanged,this,[this]{refreshLibrary();});','connect(search,&QLineEdit::textChanged,this,[this]{drawLibrary();});')
 s=rep(s,'connect(library,&QListWidget::itemDoubleClicked,this,[this](auto* it){if(!it->data(Qt::UserRole+1).toString().isEmpty())editRule();});','connect(library,&QListWidget::itemDoubleClicked,this,[this](auto* it){auto f=it->data(Qt::UserRole+5).toString();if(!f.isEmpty())enterFolder(f);else cueSelect(it->data(Qt::UserRole+1).toString(),true);});')
 a=s.index('connect(library,&QListWidget::itemClicked');b=s.index('library->setContextMenuPolicy',a)
 s=s[:a]+r'''connect(library,&QListWidget::itemClicked,this,[this](auto* i){if(!i->data(Qt::UserRole+5).toString().isEmpty())return;highlight(i->data(Qt::UserRole).toString());cueSelect(i->data(Qt::UserRole+1).toString(),autoCue->isChecked());});'''+s[b:]
 s=rep(s,'connect(list,&QListWidget::itemClicked,this,[this](QListWidgetItem* it){highlight(it->data(Qt::UserRole).toString());});','connect(list,&QListWidget::itemClicked,this,[this,list,i](QListWidgetItem* it){highlight(it->data(Qt::UserRole).toString());cueSelect(selectedFile(i,list->row(it)),autoCue->isChecked());});')
 s=rep(s,'setStyleSheet(theme.stylesheet());auto* root=new QWidget;','modernAppearance();auto* root=new QWidget;')
 a=s.index('auto* themes=new QComboBox;');b=s.index('split=new QSplitter;',a);s=s[:a]+s[b:]
 s=s.replace('background:#80552c;color:white','background:#956c50;color:white')
 s=s.replace('QColor("#efb64f")','QColor("#fff0bd")').replace('QColor("#754343")','QColor("#fce0de")').replace('QColor("#6c5238")','QColor("#fff3d2")')
 s=s.replace('p->setPen(mode==1?QColor("#201c15"):mode?Qt::white:o.palette.color(QPalette::Text));','p->setPen(mode==2?QColor("#a83232"):QColor("#302c3b"));')
 s=rep(s,'auto status=publishDay(currentDate,dir,catalog());','auto status=publishDay(currentDate,dir,catalog(),local);if(!local)autoVersions[currentDate]=autoVersion(currentDate);')
 s=rep(s,'if(different){queueDurations();','if(different){++catalogVersion;autoVersions.clear();queueDurations();')
 s=rep(s,'if(found==ttsEntries)return;','if(found==ttsEntries)return;++catalogVersion;autoVersions.clear();')
 s=rep(s,'auto status=publishDay(day,destination,catalog());perfLog','auto signature=autoVersion(day);if(autoVersions.value(day)!=signature){auto status=publishDay(day,destination,catalog());autoVersions[day]=autoVersion(day);perfLog')
 s=rep(s,'perfLog("AUTO "+iso(day)+" | "+status);}catch','perfLog("AUTO "+iso(day)+" | "+status);}}catch')
 s=rep(s,'QFile existing(file);bool same=existing.open(QIODevice::ReadOnly)&&existing.readAll()==bytes;existing.close();if(!same&&!write(file,bytes))','QFile existing(file);bool had=existing.open(QIODevice::ReadOnly);if(QFileInfo::exists(file)&&!had)throw std::runtime_error("MAPA anterior nao legivel");auto prior=had?existing.readAll():QByteArray();bool same=had&&prior==bytes;existing.close();if(!same&&!local&&had)backupPublication(day,prior);if(!same&&!write(file,bytes))')
 s=rep(s,'void changed(){dirty=true;state->setText("Rascunho alterado");}','void changed(){dirty=true;autoVersions.remove(currentDate);state->setText("Alterações pendentes • publicar MAPA");}')
 s=s.replace('state->setText("Rascunho local salvo");','state->setText("Rascunho salvo • publicação pendente");')
 s=rep(s,'menuAction(commercial,"Quantificar",[this]{quantify();});','menuAction(commercial,"Quantificar",[this]{quantify();});menuAction(commercial,"Vencimentos e renovações",[this]{renewalCenter();});menuAction(commercial,"Substituição programada de áudio",[this]{replaceCommercial();});')
 s=rep(s,'menuAction(smart,"Faixas sem comerciais",[this]{gapDialog();});','menuAction(smart,"Faixas sem comerciais",[this]{gapDialog();});menuAction(smart,"Conferir conflitos",[this]{auditCenter();});menuAction(smart,"Otimizar distribuição",[this]{optimizeCenter();});menuAction(smart,"Limite padrão e tolerância",[this]{defaultLimitCenter();});')
 s=rep(s,'menuAction(mapaMenu,"Salvar",[this]{saveDraft();});','menuAction(mapaMenu,"Salvar",[this]{saveDraft();});menuAction(mapaMenu,"Calendário de MAPAS",[this]{calendarCenter();});menuAction(mapaMenu,"Restaurar publicação anterior",[this]{restorePublication();});')
 s=rep(s,'autoPublish->setChecked(false);button(top,"Publicar agora"','autoPublish->setChecked(false);notices=new QToolButton;notices->setToolTip("Vencimentos e renovações");top->addWidget(notices);connect(notices,&QToolButton::clicked,this,[this]{renewalCenter();});updateNotices();button(top,"Publicar agora"')
 s=rep(s,'if(periodBusy)return;if(autoPublish->isChecked())','if(periodBusy)return;updateNotices();if(autoPublish->isChecked())')
 s=s.replace('Catarina Mídia — 1.0.9 | homologação','Catarina Mídia — 1.0.10 | homologação').replace('CATARINA MÍDIA  1.0.9','CATARINA MÍDIA  1.0.10')
 return s
edit('src/main.cpp',main)
def ui2(s):
 a=s.index('    void previewBlock(');b=s.index('\n',a);s=s[:a]+'    void previewBlock(int i,int r){auto f=selectedFile(i,r);if(f.isEmpty()){warn("Nenhum áudio elegível para pré-escuta.");return;}if(f==cuePath&&player.playbackState()==QMediaPlayer::PlayingState)cueStop();else cueSelect(f,true);}'+s[b:]
 s=rep(s,'defaultLimit.size()==2','defaultLimit.size()>=2')
 s=rep(s,'{defaultLimit[1].toInt(),defaultLimit[0].toInt()}','{defaultLimit[1].toInt()+defaultLimit.value(2).toInt(),defaultLimit[0].toInt()}')
 s=rep(s,'if(s.size()==2){if(s[0].toInt()>0)o.limits[m]={s[1].toInt(),s[0].toInt()};','if(s.size()>=2){if(s[0].toInt()>0)o.limits[m]={s[1].toInt()+s.value(2).toInt(),s[0].toInt()};')
 s=rep(s,'auto* notes=field("Observações / pagamento","notes");','auto* notes=field("Observações / pagamento","notes");auto* pay=field("Pagamento previsto (AAAA-MM-DD)","paymentDue");')
 s=rep(s,'{"notes",notes->text()},{"enabled"','{"notes",notes->text()},{"paymentDue",pay->text().trimmed()},{"enabled"')
 return s
edit('src/midia2_ui.inc',ui2)
def core(s):
 s=rep(s,'std::map<int,BlockResult>* details=nullptr){','std::map<int,BlockResult>* details=nullptr,bool strict=false){')
 s=rep(s,'if(details)(*details)[minute]=r;','''if(details)(*details)[minute]=r;
  if(strict)for(auto& e:r.entries)if(!e.keep&&(e.reason=="Conflito de anunciante/segmento"||e.reason=="Excesso de duracao"))throw std::runtime_error("Insercao pendente em "+mapa::hour(minute)+": "+e.token+" - "+e.reason+". Redistribua antes de publicar.");''')
 s=s.replace('}else if(!e.code.empty())++position;','}')
 return s
edit('src/midia2.hpp',core)
def rules(s):
 s=rep(s,'return midia2::publish(input,audio,gaps,commands,u(iso(day)),opt,cutoff,old);','''auto out=midia2::publish(input,audio,gaps,commands,u(iso(day)),opt,cutoff,old,nullptr,true);
      std::map<std::string,int> expected;for(auto& b:input)if(b.minuteOfDay>cutoff&&!closed(day,b.minuteOfDay))for(auto& t:maker::gradeTokens(b.codes)){auto code=u(groupCode(q(t)));auto it=opt.companies.find(code);if(it==opt.companies.end())continue;const auto& c=it->second;auto d=u(iso(day));if(c.enabled&&(c.start.empty()||d>=c.start)&&(c.end.empty()||d<=c.end)&&(c.days&(1u<<(day.dayOfWeek()-1))))++expected[code];}
      for(auto& [c,n]:expected)if(out.counts[c]<n)throw std::runtime_error("Insercoes contratadas pendentes: "+c+" ("+std::to_string(n-out.counts[c])+"). Redistribua ou corrija a vigencia/arquivo; MAPA anterior preservado.");
      return out;''')
 return s
edit('src/midia5_ui.inc',rules)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.9','VERSION 1.0.10'))
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.9 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.10 - HOMOLOGAÇÃO')
s+='\n1.0.10: interface clara violeta; pré-escuta independente; pastas e pesquisa normalizada; menus do acervo; renovação e alertas; calendário, histórico e restauração como rascunho; distribuição inteligente com simulação por data ou período; limites e tolerância; publicação bloqueada se perder inserções ativas ou omitir por concorrência/duração. O otimizador conserva todos os tokens e não publica sozinho. Conflitos sem solução exigem revisão. A otimização é limitada e pode não encontrar uma solução existente; datas futuras com FIXOS requerem revisão individual. Confira metas, vigências e arquivos. Teste no notebook antes de publicar na rádio.\n'
p.write_text(s,encoding='utf-8')
