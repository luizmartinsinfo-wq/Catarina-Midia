from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(name,pairs):
 p=root/name;s=p.read_text(encoding='utf-8')
 for a,b in pairs:
  if a not in s: raise RuntimeError(f'{name}: missing {a[:100]}')
  s=s.replace(a,b,1)
 p.write_text(s,encoding='utf-8')
edit('src/publication.hpp',[
 ('if(n){groups[n.code].push_back(&f);direct[mapa::upper(stem(f.filename))]=&f;}','direct[mapa::upper(stem(f.filename))]=&f;if(n)groups[n.code].push_back(&f);'),
 ('if(stems[n]!=1){if(b.minuteOfDay<=cutoff)continue;throw std::runtime_error("Nome ausente ou ambiguo: "+t);}if(auto it=direct.find(n);it!=direct.end()&&!mapa::eligible(it->second->rule,m)){if(b.minuteOfDay>cutoff)++out.skipped;continue;}tokens.push_back(t);','''if(stems[n]!=1){if(b.minuteOfDay>cutoff)++out.skipped;continue;}
     auto* a=direct.at(n);auto id=mapa::resolve(a->filename,a->assigned);bool ok=mapa::eligible(a->rule,m);
     if(id){int exclusive=0;const mapa::Audio* chosen=nullptr;for(auto* x:groups.at(id.code))if(mapa::eligible(x->rule,m)&&x->rule.exclusive){++exclusive;chosen=x;}if(exclusive>1||(exclusive==1&&chosen!=a))ok=false;}
     if(!ok){if(b.minuteOfDay>cutoff)++out.skipped;continue;}
     if(b.minuteOfDay>cutoff){tokens.push_back(t);++out.insertions;++out.counts[id?id.code:t];}'''),
 ('else if(commands.contains(code))tokens.push_back(t);else if(b.minuteOfDay>cutoff)throw std::runtime_error("Codigo sem cadastro/comando: "+t);continue;','else if(commands.contains(code))tokens.push_back(t);else if(b.minuteOfDay>cutoff)++out.skipped;continue;'),
 ('if(stems[mapa::upper(stem(a->filename))]!=1)throw std::runtime_error("Nome duplicado: "+a->filename);\n   tokens.push_back(nameToken(a->filename));++out.insertions;++out.counts[code];','if(stems[mapa::upper(stem(a->filename))]!=1){++out.skipped;continue;}\n   try{tokens.push_back(nameToken(a->filename));}catch(const std::runtime_error&){++out.skipped;continue;}++out.insertions;++out.counts[code];')])
edit('src/main.cpp',[
 ('#include <QAudioOutput>','#include <QAudioOutput>\n#include <QAudioDevice>\n#include <QPainter>'),
 ('class AudioList : public QListWidget {','''class CodeDelegate : public QStyledItemDelegate {
public: using QStyledItemDelegate::QStyledItemDelegate;
 void paint(QPainter* p,const QStyleOptionViewItem& o,const QModelIndex& i)const override{
  const int mode=i.data(Qt::UserRole+2).toInt();if(!mode){QStyledItemDelegate::paint(p,o,i);return;}
  p->save();p->setClipRect(o.rect);p->fillRect(o.rect.adjusted(1,1,-1,-1),mode==1?QColor("#efb64f"):QColor("#754343"));p->setPen(mode==1?QColor("#201c15"):QColor("#ffffff"));
  p->drawText(o.rect.adjusted(5,0,-4,0),Qt::AlignVCenter|Qt::AlignLeft,o.fontMetrics.elidedText(i.data(Qt::DisplayRole).toString(),Qt::ElideRight,qMax(0,o.rect.width()-10)));p->restore();
 }
};
class AudioList : public QListWidget {'''),
 ('bool dirty=false,loading=false,ready=false;','bool dirty=false,loading=false,ready=false;QString selectedCode;'),
 ('bool editable(int min)const{auto now=QDateTime::currentDateTime();return !closed(currentDate,min)&&(currentDate>now.date()||(currentDate==now.date()&&min>minute(now.time())));}','bool editable(int /*min*/)const{return true;}'),
 ('if(!QStringList{"mp3"','if(!f.isReadable()||f.size()<=0)continue;if(!QStringList{"mp3"'),
 ('void refreshLibrary(){names.clear();library->clear();','void refreshLibrary(){auto previous=library->currentItem()?library->currentItem()->data(Qt::UserRole+1).toString():QString{};QSignalBlocker blocker(library);names.clear();library->clear();'),
 ('if(!n||n.inactive)item->setForeground(QColor("#e1b75c"));}}','if(!n||n.inactive)item->setForeground(QColor("#e1b75c"));if(item->data(Qt::UserRole+1).toString()==previous)library->setCurrentItem(item);}highlight(selectedCode); }'),
 ('void highlight(QString code){if(!code.isEmpty()){int n=0;for(const auto& b:blocks)if(!closed(currentDate,b.minuteOfDay))for(auto& t:maker::gradeTokens(b.codes))if(activeCode(q(t))==activeCode(code))++n;state->setText(code+" • "+QString::number(n)+" inserções programadas nesta data");}for(auto* l:lists)for(int r=0;r<l->count();++r){auto* i=l->item(r);i->setBackground(activeCode(i->data(Qt::UserRole).toString())==activeCode(code)?theme.get("sameAudio"):theme.get(knownCode(i->data(Qt::UserRole).toString())?"music":"command"));}}','''QString groupCode(QString token)const{if(maker::bracketToken(u(token))){auto stem=token.mid(1,token.size()-2);for(const auto& f:cachedFiles)if(QFileInfo(f).completeBaseName().compare(stem,Qt::CaseInsensitive)==0){auto n=resolved(f);if(n)return q(n.code);}}return token.toUpper();}
    bool hasAudio(QString token)const{if(maker::bracketToken(u(token))){int n=0;for(const auto& f:cachedFiles)if(QFileInfo(f).completeBaseName().compare(token.mid(1,token.size()-2),Qt::CaseInsensitive)==0)++n;return n==1;}return knownCode(token);}
    QMap<QString,int> plannedCounts()const{QMap<QString,int> out;for(const auto& b:blocks)if(!closed(currentDate,b.minuteOfDay))for(auto& t:maker::gradeTokens(b.codes))if(!commands.contains(mapa::upper(t)))++out[groupCode(q(t))];return out;}
    void highlight(QString code){selectedCode=groupCode(code);if(!selectedCode.isEmpty())state->setText(selectedCode+" • "+QString::number(plannedCounts().value(selectedCode))+" inserções programadas nesta data");for(auto* l:lists)for(int r=0;r<l->count();++r){auto* i=l->item(r);auto t=i->data(Qt::UserRole).toString();bool match=!selectedCode.isEmpty()&&groupCode(t)==selectedCode;bool missing=!commands.contains(mapa::upper(u(t)))&&!hasAudio(t);i->setData(Qt::UserRole+2,match?1:missing?2:0);} }
    void quantify(){QDialog d(this);d.setWindowTitle("Quantificação de inserções — "+currentDate.toString("dd/MM/yyyy"));d.resize(830,580);auto* l=new QVBoxLayout(&d);auto* label=new QLabel("Metas por anunciante e dia da semana. Planejadas excluem faixas bloqueadas; elegíveis consideram vigência e áudio no acervo. Não é comprovação de execução.");label->setWordWrap(true);l->addWidget(label);auto* table=new QTableWidget;table->setColumnCount(6);table->setHorizontalHeaderLabels({"Código","Anunciante / áudio","Planejadas","Elegíveis","Meta","Saldo"});table->horizontalHeader()->setSectionResizeMode(1,QHeaderView::Stretch);l->addWidget(table);auto counts=plannedCounts();QMap<QString,int> eligible;bool available=true;try{if(!catalogReady)throw std::runtime_error("Acervo indisponivel");auto result=midia::publish(blocks,catalog(),gaps,commands,u(iso(currentDate)));for(const auto& [c,n]:result.counts)eligible[q(c)]=n;}catch(const std::exception& e){available=false;label->setText(label->text()+" | Elegíveis indisponíveis: "+QString::fromUtf8(e.what()));}QStringList keys=counts.keys();for(const auto& c:names.keys())if(!commands.contains(u(c))&&!keys.contains(c))keys<<c;keys.sort();table->setRowCount(keys.size());for(int r=0;r<keys.size();++r){auto c=keys[r];auto k="metas/"+QString::number(currentDate.dayOfWeek())+"/"+c;auto meta=settings.value(k,0).toInt();QStringList vals{c,names.value(c,c),QString::number(counts.value(c)),available?QString::number(eligible.value(c)):QString("—"),QString::number(meta),available?QString::number(eligible.value(c)-meta):QString("—")};for(int col=0;col<6;++col){auto* it=new QTableWidgetItem(vals[col]);it->setFlags(it->flags()&~Qt::ItemIsEditable);table->setItem(r,col,it);}auto* spin=new QSpinBox;spin->setRange(0,9999);spin->setValue(meta);table->setCellWidget(r,4,spin);connect(spin,&QSpinBox::valueChanged,&d,[this,k,table,r,c,eligible,available](int value){settings.setValue(k,value);table->item(r,5)->setText(available?QString::number(eligible.value(c)-value):QString("—"));});}button(l,"Fechar",[&]{d.accept();});d.exec();settings.sync();}
'''),
 ('void render(){lists.clear();','void render(){int horizontal=scroll->horizontalScrollBar()->value();lists.clear();'),
 ('list->setObjectName("blockList");','list->setObjectName("blockList");list->setItemDelegate(new CodeDelegate(list));'),
 ('scroll->setWidget(w);}','scroll->setWidget(w);scroll->horizontalScrollBar()->setValue(horizontal);highlight(selectedCode);}'),
 ('QString("V,SPOTS,HORACC,APOIOCULT,APOIOSAIDA,SINALDAHORA,PAUSA,HORA_CERTA,VHT,+HC")','QString("V,SPOTS,HORACC,HC,APOIOCULT,APOIOSAIDA,SINALDAHORA,PAUSA,HORA_CERTA,VHT,+HC")'),
 ('for(auto t:list.split(\',\',Qt::SkipEmptyParts))commands.insert(u(t.trimmed().toUpper()));}','for(auto t:list.split(\',\',Qt::SkipEmptyParts))commands.insert(u(t.trimmed().toUpperCase()));commands.insert("HC");}'.replace('toUpperCase','toUpper')),
 ('for(auto& f:cachedFiles){auto n=resolved(f);a.push_back','for(auto& f:cachedFiles){QFileInfo info(QDir(sourceFolder).filePath(f));if(!info.isFile()||!info.isReadable()||info.size()<=0)continue;auto n=resolved(f);a.push_back'),
 ('QString publishDay(QDate day,const QString& dir,const std::vector<mapa::Audio>& audio)','QString publishDay(QDate day,const QString& dir,const std::vector<mapa::Audio>& audio,bool local=false)'),
 ('if(day<now.date())throw std::runtime_error("Data passada");int cutoff=day==now.date()?minute(now.time()):-1;','if(!local&&day<now.date())throw std::runtime_error("Data passada");int cutoff=!local&&day==now.date()?minute(now.time()):-1;'),
 ('publishDay(currentDate,dir,audio)','publishDay(currentDate,dir,audio,local)'),
 ('void publishMap(bool manual,bool local=false){if(!saveDraft())return;','void publishMap(bool manual,bool local=false){if(!saveDraft())return;if(manual)scan();'),
 ('Escolha um horário futuro válido.','Escolha um horário válido.'),
 ('button(top,"Comandos",[this]{commandDialog();});','button(top,"Comandos",[this]{commandDialog();});button(top,"Quantificar",[this]{quantify();});'),
 ('Catarina Mídia — 1.0.0 | homologação','Catarina Mídia — 1.0.1 | homologação'),
 ('CATARINA MÍDIA  1.0.0','CATARINA MÍDIA  1.0.1')])
edit('tests/publication_test.cpp', [('failed=false;try{publish(b,a,gaps,commands,"2026-12-12");}catch(...){failed=true;}check(failed,"unknown code not published");','''b[0].codes="UNKNOWN, C000, [Ausente], V";auto omitted=publish(b,a,gaps,commands,"2026-12-12");check(omitted.skipped==2&&omitted.txt.find("UNKNOWN")==std::string::npos&&omitted.txt.find("Ausente")==std::string::npos&&omitted.txt.find("09:59 [Ceprag A], V")!=std::string::npos,"missing omitted, valid survives");
 auto named=blocks("2026-12-26");named[0].codes="[Ceprag Natal], [Ceprag A], [Ausente], C999";auto exp=publish(named,a,{},commands,"2026-12-26");check(exp.skipped==3&&exp.txt.find("[Ceprag Natal]")==std::string::npos&&exp.txt.find("09:59 [Ceprag A]")!=std::string::npos,"explicit expired and absent");
 named=blocks("2026-12-13");named[0].codes="[Ceprag A], [Ceprag Domingo]";auto ex=publish(named,a,{},commands,"2026-12-13");check(ex.skipped==1&&ex.txt.find("09:59 [Ceprag Domingo]")!=std::string::npos,"explicit names respect exclusivity");''')])
edit('CMakeLists.txt',[('VERSION 1.0.0','VERSION 1.0.1')])
(root/'LEIA_PRIMEIRO.txt').write_text('''CATARINA MÍDIA 1.0.1 — HOMOLOGAÇÃO
Extraia todos os arquivos juntos, de preferência em nova pasta, e abra Catarina Midia.exe.
Quantificar: metas por código e dia da semana; saldo = elegíveis menos meta.
Edição de rascunho liberada em todas as datas. Exportar local permite conferir o dia inteiro.
Publicação na rede conserva horários já passados e não reescreve dias anteriores.
Códigos e nomes sem áudio válido são omitidos; comandos cadastrados são preservados.
A seleção em amarelo destaca o código em todas as colunas; vermelho escuro indica ausência.
Rodízio e exclusividade são resolvidos na data/hora do intervalo. Conflitos explícitos suspendem a publicação da data.
Auto MAPA permanece inicialmente desligado. Configure destino de teste antes de habilitar.
Os arquivos precisam existir também no acervo acessível à Automação; não há cópia automática.
Se a pasta estiver indisponível a publicação é suspensa para preservar a última versão.
Não há confirmação de reprodução real nem garantia de que um bloco anterior não ultrapasse faixa bloqueada.
''',encoding='utf-8')
