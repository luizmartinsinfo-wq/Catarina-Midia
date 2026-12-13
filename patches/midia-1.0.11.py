from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s: raise RuntimeError("missing "+a[:160])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def ui(s):
 s=rep(s,'QToolButton* browserBack=nullptr;','QToolButton* browserBack=nullptr;QToolButton* browserForward=nullptr;QToolButton* browserHome=nullptr;QStringList browserHistory{QString()};int browserHistoryAt=0;')
 s=rep(s,'void enterFolder(QString f){browserFolder=f;{QSignalBlocker b(search);search->clear();}drawLibrary();}',r'''void showBrowserFolder(QString f){browserFolder=f;{QSignalBlocker b(search);search->clear();}drawLibrary();}
    void enterFolder(QString f){if(f==browserFolder){showBrowserFolder(f);return;}while(browserHistory.size()>browserHistoryAt+1)browserHistory.removeLast();browserHistory<<f;browserHistoryAt=int(browserHistory.size())-1;showBrowserFolder(f);}
    void navigateBrowser(int direction){int n=browserHistoryAt+direction;while(n>=0&&n<browserHistory.size()&&!visibleFolder(browserHistory[n]))n+=direction;if(n>=0&&n<browserHistory.size()){browserHistoryAt=n;showBrowserFolder(browserHistory[n]);}}
    void refreshBrowserNav(){bool back=false,forward=false;for(int i=0;i<browserHistoryAt;++i)if(visibleFolder(browserHistory[i]))back=true;for(int i=browserHistoryAt+1;i<browserHistory.size();++i)if(visibleFolder(browserHistory[i]))forward=true;browserBack->setEnabled(back);browserForward->setEnabled(forward);browserHome->setEnabled(!browserFolder.isEmpty()||!search->text().isEmpty());}''')
 s=rep(s,'if(!visibleFolder(browserFolder))browserFolder.clear();drawLibrary();','if(!visibleFolder(browserFolder)){browserHistory={QString()};browserHistoryAt=0;showBrowserFolder(QString());}else drawLibrary();')
 s=rep(s,'browserBack->setEnabled(!home);','refreshBrowserNav();')
 s=rep(s,'bool home=browserFolder.isEmpty(),tiles=home&&query.isEmpty()&&browserMode!="list";','bool home=browserFolder.isEmpty(),tiles=home&&query.isEmpty()&&browserMode!="list";')
 s=rep(s,'cue->setText(QFileInfo(f).completeBaseName());','auto title=QFileInfo(f).completeBaseName();cue->setToolTip(title);cue->setText(cue->fontMetrics().elidedText(title,Qt::ElideRight,250));')
 a=s.index('    void initCue(');b=s.index('    void preview()',a)
 s=s[:a]+r'''    void initCue(QHBoxLayout* l){
      auto* box=new QFrame;box->setObjectName("cueBox");box->setFixedWidth(490);
      auto* card=new QVBoxLayout(box);card->setContentsMargins(9,4,9,4);card->setSpacing(2);
      auto* first=new QHBoxLayout;first->setSpacing(6);card->addLayout(first);
      auto* caption=new QLabel("PRÉ-ESCUTA");caption->setStyleSheet("color:#7550b9;font-weight:bold;font-size:10px;");first->addWidget(caption);
      cue=new QLabel("Selecione um áudio");cue->setMinimumWidth(0);cue->setSizePolicy(QSizePolicy::Ignored,QSizePolicy::Preferred);first->addWidget(cue,1);
      autoCue=new QCheckBox("Auto");autoCue->setToolTip("Pré-escuta automática ao selecionar");autoCue->setChecked(localSettings.value("preescuta/auto",false).toBool());first->addWidget(autoCue);
      connect(autoCue,&QCheckBox::toggled,this,[this](bool v){localSettings.setValue("preescuta/auto",v);});
      auto* row=new QHBoxLayout;row->setSpacing(5);card->addLayout(row);
      auto tool=[&](QStyle::StandardPixmap ic,QString label){auto* b=new QToolButton;b->setIcon(style()->standardIcon(ic));b->setIconSize(QSize(13,13));b->setFixedSize(27,24);b->setToolTip(label);b->setAccessibleName(label);row->addWidget(b);return b;};
      playButton=tool(QStyle::SP_MediaPlay,"Play / pausa");auto* stop=tool(QStyle::SP_MediaStop,"Parar (Esc)");
      connect(playButton,&QToolButton::clicked,this,[this]{if(player.playbackState()==QMediaPlayer::PlayingState)player.pause();else cueSelect(cuePath,true);});connect(stop,&QToolButton::clicked,this,[this]{cueStop();});
      cueSeek=new QSlider(Qt::Horizontal);cueSeek->setRange(0,0);row->addWidget(cueSeek,1);
      cueClock=new QLabel("00:00 / 00:00");cueClock->setMinimumWidth(78);row->addWidget(cueClock);
      auto* speaker=new QLabel;speaker->setPixmap(style()->standardIcon(QStyle::SP_MediaVolume).pixmap(14,14));row->addWidget(speaker);
      auto* vol=new QSlider(Qt::Horizontal);vol->setRange(0,100);vol->setValue(localSettings.value("preescuta/volume",70).toInt());vol->setFixedWidth(55);vol->setToolTip("Volume independente");row->addWidget(vol);
      connect(vol,&QSlider::valueChanged,this,[this](int v){output.setVolume(v/100.f);localSettings.setValue("preescuta/volume",v);});
      connect(cueSeek,&QSlider::sliderMoved,this,[this](int v){player.setPosition(qint64(v)*1000);});
      connect(&player,&QMediaPlayer::durationChanged,this,[this](qint64 ms){cueSeek->setRange(0,int(ms/1000));cueClock->setText(fmt(int(player.position()/1000))+" / "+fmt(int(ms/1000)));});
      connect(&player,&QMediaPlayer::positionChanged,this,[this](qint64 ms){if(!cueSeek->isSliderDown())cueSeek->setValue(int(ms/1000));cueClock->setText(fmt(int(ms/1000))+" / "+fmt(int(player.duration()/1000)));});
      connect(&player,&QMediaPlayer::playbackStateChanged,this,[this](QMediaPlayer::PlaybackState st){playButton->setIcon(style()->standardIcon(st==QMediaPlayer::PlayingState?QStyle::SP_MediaPause:QStyle::SP_MediaPlay));});
      auto* esc=new QShortcut(QKeySequence(Qt::Key_Escape),this);esc->setContext(Qt::WindowShortcut);connect(esc,&QShortcut::activated,this,[this]{cueStop();});l->addWidget(box,0,Qt::AlignVCenter);
    }
    int editMinute=-1,editRow=-1;QString editToken;bool fromLibrary=false;
    QToolButton* copyButton=nullptr;QToolButton* cutButton=nullptr;QToolButton* pasteButton=nullptr;
    int editIndex()const{for(int i=0;i<int(blocks.size());++i)if(blocks[i].minuteOfDay==editMinute)return i;return -1;}
    void updateEditButtons(){int i=editIndex();bool row=i>=0&&editRow>=0;bool lib=fromLibrary&&library&&library->currentItem()&&!library->currentItem()->data(Qt::UserRole).toString().isEmpty();if(copyButton)copyButton->setEnabled(fromLibrary?lib:row);if(cutButton)cutButton->setEnabled(!fromLibrary&&row&&!pinned(currentDate,editMinute,editToken));if(pasteButton)pasteButton->setEnabled(i>=0&&!copiedToken.isEmpty());}
    void rememberMapSelection(int i,int at){if(i<0||i>=int(blocks.size()))return;fromLibrary=false;editMinute=blocks[i].minuteOfDay;editRow=at;auto tokens=maker::gradeTokens(blocks[i].codes);editToken=at>=0&&at<int(tokens.size())?q(tokens[at]):QString();for(int k=0;k<lists.size();++k)if(k!=i)lists[k]->clearSelection();if(library)library->clearSelection();updateEditButtons();}
    void rememberLibrarySelection(){fromLibrary=true;for(auto* li:lists)li->clearSelection();updateEditButtons();}
    void restoreEditSelection(){int i=editIndex();if(i<0||i>=lists.size()){editMinute=-1;editRow=-1;editToken.clear();updateEditButtons();return;}auto tokens=maker::gradeTokens(blocks[i].codes);if(editRow>=0&&(editRow>=int(tokens.size())||q(tokens[editRow])!=editToken)){editRow=-1;editToken.clear();}if(!fromLibrary&&editRow>=0)lists[i]->setCurrentRow(editRow);updateEditButtons();}
    void clipboardAction(int i,int at,int mode){
      if(i<0||i>=int(blocks.size())){warn("Selecione um intervalo do MAPA.");return;}auto ts=maker::gradeTokens(blocks[i].codes);
      if(mode==3){if(copiedToken.isEmpty())return;int p=at<0?int(ts.size()):std::clamp(at,0,int(ts.size()));if(p==int(ts.size())&&!ts.empty()&&midia5::same(ts.back(),"APOIOSAIDA"))--p;ts.insert(ts.begin()+p,u(copiedToken));if(!validPositions(i,ts)){warn("A operação deslocaria uma posição FIXA.");return;}editMinute=blocks[i].minuteOfDay;editRow=p;editToken=copiedToken;fromLibrary=false;mutate(i,[&](auto& v){v=ts;});return;}
      if(at<0||at>=int(ts.size()))return;auto token=q(ts[at]);if(mode==1){copiedToken=token;updateEditButtons();return;}if(mode!=2)return;
      if(pinned(currentDate,blocks[i].minuteOfDay,token)){warn("Item FIXO protegido. Destrave antes de recortar.");return;}ts.erase(ts.begin()+at);if(!validPositions(i,ts)){warn("A operação deslocaria uma posição FIXA.");return;}
      copiedToken=token;editRow=-1;editToken.clear();mutate(i,[&](auto& v){v=ts;});updateEditButtons();
    }
    void toolbarEdit(int mode){if(mode==1&&fromLibrary){auto* item=library?library->currentItem():nullptr;if(item){auto t=item->data(Qt::UserRole).toString();if(!t.isEmpty()){copiedToken=t;updateEditButtons();}}return;}clipboardAction(editIndex(),editRow,mode);}
    void initEditTools(QHBoxLayout* nav){auto* sep=new QFrame;sep->setFrameShape(QFrame::VLine);sep->setStyleSheet("color:#d5cce6;");nav->addWidget(sep);auto make=[&](QString text,QString tip,int mode){auto* b=new QToolButton;b->setText(text);b->setToolTip(tip);b->setAccessibleName(text);b->setEnabled(false);nav->addWidget(b);connect(b,&QToolButton::clicked,this,[this,mode]{toolbarEdit(mode);});return b;};copyButton=make("Copiar","Copiar (Ctrl+C)",1);cutButton=make("Recortar","Recortar (Ctrl+X)",2);pasteButton=make("Colar","Colar (Ctrl+V)",3);}
'''+s[b:]
 s=rep(s,'QMenuBar{background:#ffffff;padding:3px;} QPushButton,QToolButton{border-radius:6px;padding:5px 8px;}','QMenuBar{background:#ffffff;padding:3px;} QPushButton,QToolButton{border-radius:6px;padding:5px 8px;} QToolButton:disabled{background:#eeebf2;color:#9a93a5;} QFrame#cueBox{background:white;border:1px solid #d9d1e8;border-radius:9px;} QListWidget#acervoList::item:selected{background:#dfd3f6;color:#39295c;border:1px solid #a990d8;border-radius:4px;} QListWidget#acervoList::item:hover:!selected{background:#f3eefb;}')
 return s
edit('src/midia10_ui.inc',ui)
def main(s):
 s=rep(s,'initCue(l);auto* nav=new QHBoxLayout;','auto* nav=new QHBoxLayout;')
 s=rep(s,'top->addWidget(title);top->addStretch();','top->addWidget(title);top->addStretch(1);initCue(top);top->addStretch(1);')
 s=rep(s,'date->setDisplayFormat("dd/MM/yyyy");','date->setDisplayFormat("dd/MM/yyyy");date->setMinimumWidth(118);')
 s=rep(s,'button(nav,"Recolher tudo",','nav->addStretch(1);button(nav,"Recolher tudo",')
 s=rep(s,'button(nav,"Expandir tudo",[this]{expandedHours.clear();collapsedHours.clear();compact->setChecked(false);render();});','button(nav,"Expandir tudo",[this]{expandedHours.clear();collapsedHours.clear();compact->setChecked(false);render();});initEditTools(nav);')
 s=rep(s,'button(nav,"Trocar lado do acervo",','menuAction(config,"Trocar lado do acervo",')
 s=rep(s,'connect(browserBack,&QToolButton::clicked,this,[this]{auto p=browserFolder.lastIndexOf(\'/\');enterFolder(p<0?QString():browserFolder.left(p));});',r'''connect(browserBack,&QToolButton::clicked,this,[this]{navigateBrowser(-1);});
 browserForward=new QToolButton;browserForward->setIcon(style()->standardIcon(QStyle::SP_ArrowForward));browserForward->setToolTip("Avançar");bread->insertWidget(1,browserForward);connect(browserForward,&QToolButton::clicked,this,[this]{navigateBrowser(1);});
 browserHome=new QToolButton;browserHome->setIcon(style()->standardIcon(QStyle::SP_DirHomeIcon));browserHome->setToolTip("Início • todas as pastas");bread->insertWidget(2,browserHome);connect(browserHome,&QToolButton::clicked,this,[this]{enterFolder(QString());});''')
 # Capture click on empty intervals as well as actual items; preserve the target
 # when a toolbar button takes keyboard focus.
 s=rep(s,'int blockIndex=-1;using QListWidget::QListWidget;\nprotected:','''int blockIndex=-1;using QListWidget::QListWidget;
 std::function<void(int)> activatedRow;
protected:
 void mousePressEvent(QMouseEvent* e) override{QListWidget::mousePressEvent(e);if(activatedRow){auto* item=itemAt(e->position().toPoint());activatedRow(item?row(item):-1);}}''')
 s=rep(s,'lists<<list;','lists<<list;list->activatedRow=[this,i](int at){rememberMapSelection(i,at);};')
 s=rep(s,'connect(list,&QListWidget::itemClicked,this,[this,list,i](QListWidgetItem* it){highlight','connect(list,&QListWidget::itemClicked,this,[this,list,i](QListWidgetItem* it){rememberMapSelection(i,list->row(it));highlight')
 s=rep(s,'if(!i->data(Qt::UserRole+5).toString().isEmpty())return;highlight','rememberLibrarySelection();if(!i->data(Qt::UserRole+5).toString().isEmpty())return;highlight')
 s=rep(s,'if(item)list->setCurrentItem(item);QMenu menu;','if(item)list->setCurrentItem(item);rememberMapSelection(i,at);QMenu menu;')
 s=rep(s,'else if(a==copy||a==cut){copiedToken=item->data(Qt::UserRole).toString();if(a==cut)mutate(i,[&](auto& v){v.erase(v.begin()+at);});}','else if(a==copy||a==cut)clipboardAction(i,at,a==copy?1:2);')
 s=rep(s,'else if(a==paste)mutate(i,[&](auto& v){v.insert(v.begin()+(at<0?int(v.size()):at),u(copiedToken));});','else if(a==paste)clipboardAction(i,at,3);')
 a=s.index('auto shortcut=[this,list,i]');b=s.index('shortcut(QKeySequence::Paste,3);',a)+len('shortcut(QKeySequence::Paste,3);')
 s=s[:a]+r'''auto shortcut=[this,list,i](QKeySequence seq,int mode){auto* sh=new QShortcut(seq,list);sh->setContext(Qt::WidgetShortcut);connect(sh,&QShortcut::activated,this,[this,list,i,mode]{int at=list->currentRow();rememberMapSelection(i,at);if(mode==0){if(at>=0)mutate(i,[&](auto& v){v.erase(v.begin()+at);});}else clipboardAction(i,at,mode);});};shortcut(QKeySequence(Qt::Key_Delete),0);shortcut(QKeySequence::Copy,1);shortcut(QKeySequence::Cut,2);shortcut(QKeySequence::Paste,3);'''+s[b:]
 s=rep(s,'highlight(selectedCode);refreshDays();','highlight(selectedCode);restoreEditSelection();refreshDays();')
 s=rep(s,'currentDate=d;permanentView.clear();','editMinute=-1;editRow=-1;editToken.clear();fromLibrary=false;currentDate=d;permanentView.clear();')
 s=rep(s,'QColor bg=mode==1?QColor("#fff0bd"):mode==2?QColor("#fce0de"):mode==3?QColor("#fff3d2"):i.data(Qt::BackgroundRole).value<QBrush>().color();','bool selected=o.state&QStyle::State_Selected;QColor bg=selected?QColor("#dfd3f6"):mode==1?QColor("#fff0bd"):mode==2?QColor("#fce0de"):mode==3?QColor("#fff3d2"):i.data(Qt::BackgroundRole).value<QBrush>().color();')
 s=rep(s,'p->setPen(mode==2?QColor("#a83232"):QColor("#302c3b"));','''if(selected){p->setPen(QPen(QColor("#a990d8"),1));p->drawRect(o.rect.adjusted(1,1,-2,-2));p->fillRect(QRect(o.rect.left()+1,o.rect.top()+1,3,o.rect.height()-2),mode==2?QColor("#bd4141"):mode==3?QColor("#ce9d34"):QColor("#9271cf"));}p->setPen(mode==2?QColor("#a83232"):selected?QColor("#39295c"):QColor("#302c3b"));''')
 s=rep(s,'match?1:missing?2:i->data(Qt::UserRole+4).toInt()?3:0','missing?2:i->data(Qt::UserRole+4).toInt()?3:match?1:0')
 s=s.replace('Catarina Mídia — 1.0.10 | homologação','Catarina Mídia — 1.0.11 | homologação').replace('CATARINA MÍDIA  1.0.10','CATARINA MÍDIA  1.0.11')
 return s
edit('src/main.cpp',main)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.10','VERSION 1.0.11'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.10 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.11 - HOMOLOGAÇÃO')+'\n1.0.11: cartão compacto de pré-escuta no cabeçalho; copiar, recortar e colar na barra central; navegação com voltar, avançar e início; troca do lado do acervo em Configurações; seleção em violeta suave e ocorrências relacionadas em amarelo. O recorte protege FIXOS, e o rascunho continua separado da publicação.\n')
