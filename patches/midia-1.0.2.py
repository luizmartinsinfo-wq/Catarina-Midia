from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]); here=Path(__file__).parent
p=root/'src/main.cpp'; s=p.read_text(encoding='utf-8')
def rep(a,b):
 global s
 if a not in s: raise RuntimeError('missing: '+a[:100])
 s=s.replace(a,b,1)
def section(a,b,c):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+c+s[j:]
shutil.copyfile(here/'midia2.hpp',root/'src/midia2.hpp')
shutil.copyfile(here/'midia2_ui.inc',root/'src/midia2_ui.inc')
rep('#include <QPainter>','#include <QPainter>\n#include <cmath>\n#include <QProcess>\n#include <QUuid>\n#include "midia2.hpp"')
section('class CodeDelegate','class AudioList',r'''class CodeDelegate : public QStyledItemDelegate {
public:using QStyledItemDelegate::QStyledItemDelegate;
 QSize sizeHint(const QStyleOptionViewItem& o,const QModelIndex& i)const override{
  int w=o.widget?qMax(35,o.widget->width()-28):180;
  int dur=i.data(Qt::UserRole+3).toString().isEmpty()?0:43;
  int h=o.fontMetrics.boundingRect(QRect(0,0,qMax(20,w-dur),10000),Qt::TextWordWrap|Qt::TextWrapAnywhere,i.data(Qt::DisplayRole).toString()).height();
  return QSize(w,qMax(23,h+8));
 }
 void paint(QPainter* p,const QStyleOptionViewItem& o,const QModelIndex& i)const override{
  int mode=i.data(Qt::UserRole+2).toInt();auto dur=i.data(Qt::UserRole+3).toString();
  QColor bg=mode==1?QColor("#efb64f"):mode==2?QColor("#754343"):mode==3?QColor("#6c5238"):i.data(Qt::BackgroundRole).value<QBrush>().color();
  p->save();p->setClipRect(o.rect);if(bg.isValid())p->fillRect(o.rect.adjusted(1,1,-1,-1),bg);p->setPen(mode==1?QColor("#201c15"):mode?Qt::white:o.palette.color(QPalette::Text));
  auto rect=o.rect.adjusted(4,3,-4,-3);if(!dur.isEmpty()){p->drawText(QRect(rect.right()-40,rect.top(),40,rect.height()),Qt::AlignTop|Qt::AlignRight,dur);rect.adjust(0,0,-44,0);}
  p->drawText(rect,Qt::AlignVCenter|Qt::AlignLeft|Qt::TextWordWrap|Qt::TextWrapAnywhere,i.data(Qt::DisplayRole).toString());p->restore();
 }
};
''')
section('class BlockList','class Window',r'''class BlockList : public QListWidget {
public:
 std::function<void(QString,int,int,int)> insert;
 std::function<void(bool)> dragState;
 std::function<void(QPoint)> edgeScroll;
 int blockIndex=-1;using QListWidget::QListWidget;
protected:
 void startDrag(Qt::DropActions) override{auto* i=currentItem();if(!i)return;auto* m=new QMimeData;m->setData(mime,i->data(Qt::UserRole).toString().toUtf8());m->setData("application/x-catarina-move",QByteArray::number(blockIndex)+":"+QByteArray::number(currentRow()));auto* d=new QDrag(this);d->setMimeData(m);if(dragState)dragState(true);d->exec(Qt::CopyAction|Qt::MoveAction,Qt::MoveAction);if(dragState)dragState(false);}
 void dragEnterEvent(QDragEnterEvent* e) override{if(insert&&e->mimeData()->hasFormat(mime))e->acceptProposedAction();else e->ignore();}
 void dragMoveEvent(QDragMoveEvent* e) override{if(insert&&e->mimeData()->hasFormat(mime)){e->acceptProposedAction();if(edgeScroll)edgeScroll(mapToGlobal(e->position().toPoint()));}else e->ignore();}
 void dropEvent(QDropEvent* e) override{if(!insert||!e->mimeData()->hasFormat(mime)){e->ignore();return;}auto* i=itemAt(e->position().toPoint());int at=i?row(i)+(e->position().y()>visualItemRect(i).center().y()?1:0):count();auto src=e->mimeData()->data("application/x-catarina-move").split(':');insert(QString::fromUtf8(e->mimeData()->data(mime)),at,src.size()==2?src[0].toInt():-1,src.size()==2?src[1].toInt():-1);e->acceptProposedAction();}
};
''')
rep('    using Block=catarina::txt::PlannedBlock;','    using Block=catarina::txt::PlannedBlock;')
# Use the already-resolved daily result for rendering the duration of each occurrence, not the first audio of a group.
section('    void render(){','    bool saveDraft()',r'''    void render(){
     if(!scroll||!compact)return;
     int horizontal=scroll->horizontalScrollBar()->value();lists.clear();lastPlan.clear();
     auto opt=options(currentDate);if(catalogReady)try{midia2::publish(blocks,catalog(),gaps,commands,u(iso(currentDate)),opt,-1,{},&lastPlan);}catch(...){}
     auto* w=new QWidget;w->setObjectName("gradePanel");auto* row=new QHBoxLayout(w);row->setAlignment(Qt::AlignLeft|Qt::AlignTop);row->setSpacing(5);
     for(int i=0;i<int(blocks.size());++i){
      auto& b=blocks[i];int m=b.minuteOfDay;bool small=collapsedHours.contains(m)||(!expandedHours.contains(m)&&compact->isChecked());auto* card=new QFrame;card->setObjectName("blockCard");card->setFixedWidth(small?112:widths.value(m,310));auto* l=new QVBoxLayout(card);l->setContentsMargins(4,4,4,4);l->setSpacing(2);
      auto* h=new QLabel((b.hardStart?"! ":"")+q(mapa::hour(m))+(closed(currentDate,m)?" • SEM COMERCIAIS":""));h->setObjectName("hourHeader");h->setAlignment(Qt::AlignCenter);h->setStyleSheet("background:#80552c;color:white;padding:4px;border-radius:3px");l->addWidget(h);
      h->setContextMenuPolicy(Qt::CustomContextMenu);connect(h,&QLabel::customContextMenuRequested,this,[this,h,m,small]{QMenu menu;auto* size=menu.addAction(small?"Expandir":"Recolher");auto* resize=menu.addAction("Largura da coluna...");auto* limit=menu.addAction("Tempo do bloco...");auto* a=menu.exec(h->mapToGlobal(h->rect().center()));if(a==limit)limitDialog(m);else if(a==resize){bool ok=false;int v=QInputDialog::getInt(this,"Largura","Pixels",widths.value(m,310),180,800,10,&ok);if(ok){widths[m]=v;collapsedHours.remove(m);expandedHours.insert(m);render();}}else if(a==size){if(small){collapsedHours.remove(m);expandedHours.insert(m);}else{expandedHours.remove(m);collapsedHours.insert(m);}render();}});
      auto* headerFilter=new HeaderClick(h,[this,m,small]{if(small){collapsedHours.remove(m);expandedHours.insert(m);}else{expandedHours.remove(m);collapsedHours.insert(m);}render();});h->installEventFilter(headerFilter);
      if(!b.program.empty()){auto* program=new QLabel(q(b.program));program->setWordWrap(true);l->addWidget(program);}
      auto* list=new BlockList;list->blockIndex=i;list->setObjectName("blockList");list->setItemDelegate(new CodeDelegate(list));list->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);list->setVerticalScrollBarPolicy(Qt::ScrollBarAsNeeded);list->setWordWrap(true);list->setTextElideMode(Qt::ElideNone);list->setUniformItemSizes(false);list->setResizeMode(QListView::Adjust);list->setDragEnabled(true);list->setAcceptDrops(true);list->setDragDropMode(QAbstractItemView::DragDrop);list->setDefaultDropAction(Qt::MoveAction);list->setSelectionMode(QAbstractItemView::SingleSelection);
      auto ts=maker::gradeTokens(b.codes);std::map<std::string,int> occurrence;
      for(auto& t:ts){
       auto token=q(t),code=groupCode(token);QString name=companyName(code);if(name.isEmpty())name=names.value(code);QString shown=small?token:name.isEmpty()?token:token+" — "+name;QString dur;int rejected=0;
       if(lastPlan.contains(m)){int n=occurrence[u(code)]++;for(auto& e:lastPlan.at(m).entries){if(q(e.code)==code||q(e.token).toUpper()==token.toUpper()){if(n--==0){dur=fmt(e.seconds);rejected=!e.keep; if(!small&&!e.code.empty()){auto stem=q(e.token);if(stem.startsWith("[")&&stem.endsWith("]"))stem=stem.mid(1,stem.size()-2);shown=token+" — "+stem;}break;}}}}
       if(dur.isEmpty()){auto v=opt.duration.find(mapa::upper(t));dur=v==opt.duration.end()?QString("—"):fmt(v->second);}
       auto* it=new QListWidgetItem(shown,list);it->setData(Qt::UserRole,token);it->setData(Qt::UserRole+3,small?QString{}:dur);it->setData(Qt::UserRole+4,rejected);it->setToolTip(shown+" • "+dur+(rejected?" • não publicado":""));it->setBackground(theme.get(knownCode(token)?"music":"command"));
      }
      list->setMinimumHeight(220);l->addWidget(list,1);lists<<list;
      connect(list,&QListWidget::itemClicked,this,[this](QListWidgetItem* it){highlight(it->data(Qt::UserRole).toString());});
      list->dragState=[this](bool v){dragging=v;};list->edgeScroll=[this](QPoint global){auto p=scroll->viewport()->mapFromGlobal(global);auto* bar=scroll->horizontalScrollBar();if(p.x()<45)bar->setValue(bar->value()-28);else if(p.x()>scroll->viewport()->width()-45)bar->setValue(bar->value()+28);};
      list->insert=[this,i](QString code,int at,int from,int fr){if(!mapa::token(u(code))&&!maker::bracketToken(u(code)))return;QTimer::singleShot(0,this,[this,i,code,at,from,fr]{if(i>=int(blocks.size()))return;auto target=maker::gradeTokens(blocks[i].codes);int pos=std::clamp(at,0,int(target.size()));if(from>=0&&from<int(blocks.size())){auto source=maker::gradeTokens(blocks[from].codes);if(fr<0||fr>=int(source.size())||source[fr]!=u(code))return;if(from==i){target.erase(target.begin()+fr);if(fr<pos)--pos;}else{source.erase(source.begin()+fr);blocks[from].codes=mapa::join(source);}}target.insert(target.begin()+pos,u(code));blocks[i].codes=mapa::join(target);changed();render();});};
      list->setContextMenuPolicy(Qt::CustomContextMenu);connect(list,&QListWidget::customContextMenuRequested,this,[this,list,i](QPoint pt){
       auto* item=list->itemAt(pt);int at=item?list->row(item):-1;if(item)list->setCurrentItem(item);QMenu menu;auto* add=menu.addAction("Inserir código / comando...");auto* listen=menu.addAction("Ouvir / parar");auto* up=menu.addAction("Mover para cima");auto* down=menu.addAction("Mover para baixo");auto* move=menu.addAction("Mover para outro bloco...");auto* copy=menu.addAction("Copiar");auto* cut=menu.addAction("Recortar");auto* paste=menu.addAction("Colar");auto* prop=menu.addAction("Propriedades / horários");menu.addSeparator();auto* del=menu.addAction("Excluir inserção");for(auto* a:{listen,up,down,move,copy,cut,prop,del})a->setEnabled(at>=0);paste->setEnabled(!copiedToken.isEmpty());auto* a=menu.exec(list->viewport()->mapToGlobal(pt));if(!a)return;
       if(a==add){bool ok=false;auto t=QInputDialog::getText(this,"Inserir","Código ou [nome do áudio]",QLineEdit::Normal,"",&ok).trimmed();if(ok&&(mapa::token(u(t))||maker::bracketToken(u(t))))mutate(i,[&](auto& v){v.insert(v.begin()+std::clamp(at,0,int(v.size())),u(t));});}
       else if(a==listen)previewBlock(i,at);else if(a==prop)properties(i,at);else if(a==copy||a==cut){copiedToken=item->data(Qt::UserRole).toString();if(a==cut)mutate(i,[&](auto& v){v.erase(v.begin()+at);});}
       else if(a==paste)mutate(i,[&](auto& v){v.insert(v.begin()+(at<0?int(v.size()):at),u(copiedToken));});
       else if(a==del)mutate(i,[&](auto& v){v.erase(v.begin()+at);});
       else if(a==up&&at>0)mutate(i,[&](auto& v){std::swap(v[at],v[at-1]);});
       else if(a==down&&at+1<list->count())mutate(i,[&](auto& v){std::swap(v[at],v[at+1]);});
       else if(a==move){QStringList hs;for(auto& b:blocks)hs<<q(mapa::hour(b.minuteOfDay));bool ok=false;auto dst=QInputDialog::getItem(this,"Mover","Destino",hs,i,false,&ok);int j=hs.indexOf(dst);if(ok&&j>=0&&j!=i){auto src=maker::gradeTokens(blocks[i].codes),to=maker::gradeTokens(blocks[j].codes);to.insert(std::find(to.begin(),to.end(),"APOIOSAIDA"),src[at]);src.erase(src.begin()+at);blocks[i].codes=mapa::join(src);blocks[j].codes=mapa::join(to);changed();render();}}
      });
      auto shortcut=[this,list,i](QKeySequence seq,int mode){auto* sh=new QShortcut(seq,list);sh->setContext(Qt::WidgetShortcut);connect(sh,&QShortcut::activated,this,[this,list,i,mode]{int at=list->currentRow();if(mode==3){if(!copiedToken.isEmpty())mutate(i,[&](auto& v){v.insert(v.begin()+(at<0?int(v.size()):at),u(copiedToken));});return;}if(at<0)return;if(mode==1||mode==2)copiedToken=list->currentItem()->data(Qt::UserRole).toString();if(mode==0||mode==2)mutate(i,[&](auto& v){v.erase(v.begin()+at);});});};shortcut(QKeySequence(Qt::Key_Delete),0);shortcut(QKeySequence::Copy,1);shortcut(QKeySequence::Cut,2);shortcut(QKeySequence::Paste,3);
      QString footer=QString::number(ts.size())+" itens";if(lastPlan.contains(m)){auto& p=lastPlan.at(m);footer+=" • "+fmt(p.planned);if(p.unknown)footer+=" + ?";if(p.discarded)footer+=" → "+fmt(p.actual);if(p.conflict)footer+=" • REVISAR";}if(opt.limits.contains(m))footer+=" / "+fmt(opt.limits.at(m).seconds);auto* total=new QLabel(footer);total->setObjectName("blockFooter");total->setWordWrap(true);l->addWidget(total);row->addWidget(card);
     }
     row->addStretch();auto* old=scroll->takeWidget();if(old)old->deleteLater();scroll->setWidget(w);scroll->horizontalScrollBar()->setValue(horizontal);highlight(selectedCode);refreshDays();
    }
''')
rep('class AudioList : public QListWidget {',r'''class HeaderClick : public QObject{
 std::function<void()> cb;
public:HeaderClick(QObject* parent,std::function<void()> f):QObject(parent),cb(std::move(f)){}
protected:bool eventFilter(QObject*,QEvent* e)override{if(e->type()==QEvent::MouseButtonDblClick){cb();return true;}return false;}
};
class AudioList : public QListWidget {''')
rep('i->setData(Qt::UserRole+2,match?1:missing?2:0);','i->setData(Qt::UserRole+2,match?1:missing?2:i->data(Qt::UserRole+4).toInt()?3:0);')
# True weekly templates; a saved date (including empty) has precedence.
rep('QFile f(draft(d));if(!f.exists())return false;','bool daily=QFileInfo::exists(draft(d));QFile f(daily?draft(d):modelPath(d));if(!f.exists())return false;')
rep('o.value("date").toString()!=iso(d)','(daily&&o.value("date").toString()!=iso(d))')
rep('QFile f(draft(day));if(!f.open(QIODevice::ReadOnly))','bool daily=QFileInfo::exists(draft(day));QFile f(daily?draft(day):modelPath(day));if(!f.open(QIODevice::ReadOnly))')
rep('o.value("date").toString()!=iso(day)','(daily&&o.value("date").toString()!=iso(day))')
section('    void importWeek(){','    void scan(){',r'''    void importWeek(){auto folder=QFileDialog::getExistingDirectory(this,"Pasta dos modelos semanais MAPA",settings.value("mapdir").toString());if(folder.isEmpty()||!saveDraft())return;auto r=catarina::txt::readWindow({},path(folder),u(iso(currentDate)),7,false);if(!r.errors.empty()){warn(q(r.errors.front()));return;}if(QMessageBox::question(this,"Modelos semanais","Importar / substituir os sete modelos? Mapas diários existentes serão preservados.")!=QMessageBox::Yes)return;int count=0;for(int offset=0;offset<7;++offset){auto d=currentDate.addDays(offset);QJsonArray a;QString source;for(auto& b:r.blocks)if(b.date==u(iso(d))){a.append(QJsonObject{{"minute",b.minuteOfDay},{"codes",q(b.codes)},{"program",q(b.program)},{"fixed",b.hardStart}});source=QDir(folder).filePath(q(b.sourceFile));}if(a.isEmpty())continue;if(write(modelPath(d),QJsonDocument(QJsonObject{{"source",source},{"blocks",a}}).toJson()))++count;}if(!QFileInfo::exists(draft(currentDate))){blocks.clear();loadDraft(currentDate);}render();state->setText(QString::number(count)+" modelos semanais importados");}
''')
rep('if(fresh!=cachedFiles){cachedFiles=fresh;refreshLibrary();}}','if(fresh!=cachedFiles){cachedFiles=fresh;refreshLibrary();if(!dragging)render();}queueDurations();}')
# scan happens before initial draft, but after widget creation.
rep('auto result=midia::publish(blocks,catalog(),gaps,commands,u(iso(currentDate)));','auto result=midia2::publish(blocks,catalog(),gaps,commands,u(iso(currentDate)),options(currentDate));')
rep('auto result=midia::publish(readSavedDay(day),audio,gaps,commands,u(iso(day)),cutoff,old);','auto result=midia2::publish(readSavedDay(day),audio,gaps,commands,u(iso(day)),options(day),cutoff,old);')
rep('sem áudio elegível • %4 blocos bloqueados','omitidas por regras • %4 blocos bloqueados')
# Automatic publication must also include today's weekly fallback if no daily draft.
rep('int ok=0;QStringList failed;for(auto& name:QDir(QDir(workspace).filePath("rascunhos")).entryList(QStringList{"*.json"},QDir::Files,QDir::Name)){','int ok=0;QStringList failed;auto dates=QDir(QDir(workspace).filePath("rascunhos")).entryList(QStringList{"*.json"},QDir::Files,QDir::Name);auto today=QDate::currentDate();if(!QFileInfo::exists(draft(today))&&QFileInfo::exists(modelPath(today)))dates<<iso(today)+".json";for(auto& name:dates){')
rep('void chooseAcervo(){','void chooseAcervo(){')
rep('sourceFolder=f;settings.setValue("acervo",f);cachedFiles.clear();','sourceFolder=f;settings.setValue("acervo",f);cachedFiles.clear();lengths.clear();signatures.clear();')
rep('public:\n    Window(){','#include "midia2_ui.inc"\npublic:\n    Window(){')
rep('QDir().mkpath(QDir(workspace).filePath("rascunhos"));','QDir().mkpath(QDir(workspace).filePath("rascunhos"));QDir().mkpath(QDir(workspace).filePath("modelos"));loadAdvertisers();')
rep('button(top,"Quantificar",[this]{quantify();});','button(top,"Quantificar",[this]{quantify();});button(top,"Anunciantes",[this]{advertiserCenter();});')
rep('auto* nav=new QHBoxLayout;l->addLayout(nav);','auto* nav=new QHBoxLayout;l->addLayout(nav);')
rep('button(nav,"+ Intervalo",[this]{newBlock();});','button(nav,"+ Intervalo",[this]{newBlock();});button(nav,"Salvar como modelo",[this]{saveModel();});button(nav,"Tempo dos comandos",[this]{commandTimes();});')
rep('split=new QSplitter; l->addWidget(split,1);','daysBar=new QTabBar;daysBar->setExpanding(false);l->addWidget(daysBar);connect(daysBar,&QTabBar::currentChanged,this,[this](int i){if(i>=0){auto d=daysBar->tabData(i).toDate();if(d.isValid())date->setDate(d);}});split=new QSplitter; l->addWidget(split,1);')
rep('connect(compact,&QCheckBox::toggled,this,[this]{render();});','connect(compact,&QCheckBox::toggled,this,[this]{expandedHours.clear();collapsedHours.clear();render();});')
rep('timer->start(15000);scan();','timer->start(15000);initProbe();scan();')
rep('Catarina Mídia — 1.0.1 | homologação','Catarina Mídia — 1.0.2 | homologação')
rep('CATARINA MÍDIA  1.0.1','CATARINA MÍDIA  1.0.2')
p.write_text(s,encoding='utf-8')
# Avoid treating a deliberate empty weekly file as a daily override; respect preferDaily for MAPA too.
p=root/'src/automacao/legacy_txt_plan.cpp';s=p.read_text(encoding='utf-8');s=s.replace('source!="GRADE"||preferDaily','preferDaily');p.write_text(s,encoding='utf-8')
p=root/'src/midia2.hpp';s=p.read_text(encoding='utf-8');s=s.replace('if(r.conflict)throw','if(r.conflict&&details)continue;\n  if(r.conflict)throw');p.write_text(s,encoding='utf-8')
p=root/'CMakeLists.txt';s=p.read_text(encoding='utf-8').replace('VERSION 1.0.1','VERSION 1.0.2');s+='\nadd_executable(midia2_test tests/midia2_test.cpp src/automacao/legacy_txt_plan.cpp)\ntarget_include_directories(midia2_test PRIVATE src)\nadd_test(NAME midia_rules COMMAND midia2_test)\n';p.write_text(s,encoding='utf-8')
shutil.copyfile(here/'midia2_test.cpp',root/'tests/midia2_test.cpp')
(root/'LEIA_PRIMEIRO.txt').write_text('''CATARINA MÍDIA 1.0.2 — HOMOLOGAÇÃO
Extraia todos os arquivos juntos. Auto MAPA inicialmente desligado.
Anunciantes: cadastro de empresa e contrato atual, segmento editável, códigos e arquivos vinculados, metas por dia, programação manual e automática.
Mesmos códigos = rodízio. Códigos diferentes = inserções independentes. Permita repetição para a mesma empresa, se contratada.
Modelos semanais: importar ou salvar como modelo; rascunho diário tem prioridade. Exportação manual é da data selecionada.
Duplo clique no cabeçalho expande/recolhe. Botão direito: largura e tempo do bloco; nos itens: ouvir, mover, excluir, copiar, recortar e propriedades.
FFprobe calcula a duração dos arquivos em segundo plano. Configure as durações estimadas dos comandos antes de habilitar limites.
Limite rígido ou flexível preserva APOIOCULT/APOIOSAIDA e descarta itens inteiros do fim. Se houver duração desconhecida no bloco limitado, publicação é suspensa.
Horários de veiculação calculados por estimativa de início e fim. Não há confirmação da execução real. FIXO e reprodução integral dependem da Automação.
Códigos ausentes/expirados não são publicados. Acervo inacessível suspende publicação.
Cadastro de contratos múltiplos, histórico financeiro e comprovação ainda não incluídos.
''',encoding='utf-8')
