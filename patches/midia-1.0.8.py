from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(p,fn):
 f=root/p;s=f.read_text(encoding='utf-8');f.write_text(fn(s),encoding='utf-8')
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:150])
 return s.replace(a,b,1)
def main(s):
 s=rep(s,'#include <QSaveFile>','#include <QSaveFile>\n#include <QThread>\n#include <QElapsedTimer>\n#include <memory>')
 a=s.index('    QStringList files(const QString& root)const{');b=s.index('    QString display(',a)
 s=s[:a]+r'''    struct CatalogSnapshot {
      QString root;QStringList files;QMap<QString,QString> stamps;QMap<QString,QStringList> stems;bool ok=false;
    };
    QString indexedRoot;
    QMap<QString,QString> scannedStamps;
    QMap<QString,QStringList> stemIndex;
    QThread* scanWorker=nullptr;
    QElapsedTimer scanClock;
    bool scanAgain=false;
    QList<QDate> autoDates;
    bool autoDraining=false;
    static QString stampFor(const QString& root,const QString& rel,const QFileInfo& info){
      return root.toCaseFolded()+"|"+rel.toCaseFolded()+"|"+QString::number(info.size())+"|"+QString::number(info.lastModified().toMSecsSinceEpoch());
    }
    static CatalogSnapshot scanFiles(QString root,QStringList extra,QString prefix){
      CatalogSnapshot result;result.root=root;if(root.isEmpty())return result;
      QDir base(root);if(!base.exists()||!QFileInfo(root).isReadable())return result;
      QStringList dirs;const QStringList categories={"COMERCIAIS","SPOTS","CHAMADAS","VINHETAS","VINHETAS CANTADAS","VINHETAS PROGRAMAS","LOCUÇÕES","LOCUCOES","MÚSICAS","MUSICAS","TRILHAS","HORA CERTA","TTS"};
      for(auto& d:base.entryInfoList(QDir::Dirs|QDir::NoDotAndDotDot|QDir::NoSymLinks,QDir::Name))if(categories.contains(d.fileName(),Qt::CaseInsensitive))dirs<<d.absoluteFilePath();
      auto take=[&](const QFileInfo& f){if(!QStringList{"mp3","wav","flac","ogg","aac","m4a","wma","opus","aif","aiff","mp2"}.contains(f.suffix().toLower())||!f.isReadable()||f.size()<=0)return;auto rel=base.relativeFilePath(f.absoluteFilePath());if(result.stamps.contains(rel))return;result.files<<rel;result.stamps[rel]=stampFor(prefix,rel,f);};
      for(auto& f:base.entryInfoList(QDir::Files|QDir::NoSymLinks,QDir::Name))take(f);
      if(dirs.isEmpty()&&QFileInfo(root).fileName().compare("Catarina Automação FM",Qt::CaseInsensitive)!=0)dirs<<root;
      for(auto f:extra)if(!QDir::isAbsolutePath(f)&&f!=".."&&!f.startsWith("../")){auto full=base.absoluteFilePath(f);if(QFileInfo(full).isDir()&&!dirs.contains(full))dirs<<full;}
      for(auto& d:dirs){QDirIterator it(d,QDir::Files|QDir::NoSymLinks,QDirIterator::Subdirectories);while(it.hasNext()){it.next();take(it.fileInfo());}}
      result.files.sort(Qt::CaseInsensitive);
      for(auto f:result.files)result.stems[q(mapa::upper(midia::stem(u(QFileInfo(f).fileName()))))]<<f;
      result.ok=base.exists()&&QFileInfo(root).isReadable();return result;
    }
    void perfLog(QString event){
      auto dir=QStandardPaths::writableLocation(QStandardPaths::AppLocalDataLocation);
      if(dir.isEmpty()||!QDir().mkpath(dir))return;
      QFile log(QDir(dir).filePath("publicacao-desempenho.log"));
      if(log.size()>1024*1024){QFile::remove(log.fileName()+".1");log.rename(log.fileName()+".1");log.setFileName(QDir(dir).filePath("publicacao-desempenho.log"));}
      if(log.open(QIODevice::WriteOnly|QIODevice::Append))log.write((QDateTime::currentDateTime().toString("yyyy-MM-dd HH:mm:ss.zzz")+" | "+event+"\n").toUtf8());
    }
    QStringList stemFiles(QString token)const{return stemIndex.value(q(mapa::upper(u(token))));}
    QStringList files(const QString& root)const{if(root==indexedRoot&&catalogReady)return cachedFiles;return {};}
'''+s[b:]
 # Resolve named audio references from the in-memory scan index, not repeated full-library loops.
 a=s.index('    QString groupCode(');b=s.index('    QMap<QString,int> plannedCounts()',a)
 s=s[:a]+r'''    QString groupCode(QString token)const{if(maker::bracketToken(u(token))){auto list=stemFiles(token.mid(1,token.size()-2));for(auto f:list){auto n=resolved(f);if(n)return q(n.code);}}return token.toUpper();}
    bool hasAudio(QString token)const{if(maker::bracketToken(u(token)))return stemFiles(token.mid(1,token.size()-2)).size()==1;return knownCode(token);}
'''+s[b:]
 # Scan on a separate worker, without touching GUI, QSettings or application state in the worker.
 a=s.index('    void scan(){');b=s.index('    void ',a+15)
 s=s[:a]+r'''    void scan(){
      reloadTts();
      if(sourceFolder.isEmpty()){catalogReady=false;return;}
      if(indexedRoot!=sourceFolder)catalogReady=false;
      if(scanWorker){scanAgain=true;return;}
      auto root=sourceFolder;auto prefix=portableSetting(root);auto extra=settings.value("pastasExtras").toStringList();auto snapshot=std::make_shared<CatalogSnapshot>();
      auto started=QDateTime::currentMSecsSinceEpoch();scanClock.restart();
      if(!catalogReady)state->setText("Indexando acervo em segundo plano");
      auto* worker=QThread::create([root,extra,prefix,snapshot]{*snapshot=scanFiles(root,extra,prefix);});scanWorker=worker;
      connect(worker,&QThread::finished,this,[this,worker,snapshot,started]{
        scanWorker=nullptr;auto repeat=scanAgain;scanAgain=false;
        if(snapshot->root!=sourceFolder){scan();return;}
        if(!snapshot->ok){catalogReady=false;state->setText("Acervo indisponível • publicação suspensa");perfLog("ACERVO indisponivel");if(repeat)scan();return;}
        bool first=!catalogReady;bool different=first||cachedFiles!=snapshot->files||scannedStamps!=snapshot->stamps;
        indexedRoot=snapshot->root;cachedFiles=std::move(snapshot->files);scannedStamps=std::move(snapshot->stamps);stemIndex=std::move(snapshot->stems);catalogReady=true;
        if(different){queueDurations();refreshLibrary();if(first)refreshPermanentView();if(!dragging)render();}
        if(first&&permanentError.isEmpty())state->setText("Acervo disponível • pronto para publicar");
        perfLog(QString("ACERVO %1 arquivos | %2 ms | %3").arg(cachedFiles.size()).arg(QDateTime::currentMSecsSinceEpoch()-started).arg(different?"atualizado":"sem alteracao"));
        if(repeat)scan();
      });
      connect(worker,&QThread::finished,worker,&QObject::deleteLater);worker->start();
    }
'''+s[b:]
 # The first two scans were both synchronous. Publication uses the existing index and verifies only exported media.
 s=s.replace('[this]{scan();publishMap(true);}','[this]{publishMap(true);}')
 s=rep(s,'if(!saveDraft())return;if(manual)scan();','if(!saveDraft())return;')
 a=s.index('    std::vector<mapa::Audio> catalog()const{');b=s.index('    std::vector<Block> readSavedDay',a)
 s=s[:a]+r'''    std::vector<mapa::Audio> catalog()const{std::vector<mapa::Audio> a;a.reserve(cachedFiles.size());for(auto& f:cachedFiles){auto n=resolved(f);a.push_back({u(QFileInfo(f).fileName()),rules.value(key(f),mapa::Rule{!n.inactive}),u(assigned(f))});}return a;}
    // Verify each distinct future file selected by the export exactly once.
    // Past lines are not inspected, and missing ordinary media are removed from
    // the candidate catalog, then the whole deterministic day is validated again.
    struct ExportCheck {std::set<std::string> missing;bool durationChanged=false;};
    ExportCheck verifyExport(const std::string& txt,int cutoff){
      ExportCheck result;std::set<std::string> seen;std::istringstream lines(txt);std::string line;
      while(std::getline(lines,line)){if(!line.empty()&&line.back()=='\r')line.pop_back();if(line.empty()||line[0]=='#')continue;size_t p=line[0]=='!'?1:0;if(line.size()<p+6)continue;int m=std::stoi(line.substr(p,2))*60+std::stoi(line.substr(p+3,2));if(m<=cutoff)continue;
        auto raw=line.substr(p+6);auto marker=raw.find(" # PROGRAMA: ");if(marker!=std::string::npos)raw.resize(marker);
        for(auto& t:maker::gradeTokens(raw)){if(!maker::bracketToken(t))continue;auto keyStem=mapa::upper(t.substr(1,t.size()-2));if(!seen.insert(keyStem).second)continue;
          auto found=stemFiles(q(keyStem));if(found.size()!=1)throw std::runtime_error("Referencia ausente ou ambigua no acervo: "+t);
          auto f=found.front();QFileInfo info(QDir(sourceFolder).filePath(f));
          if(!info.isFile()||!info.isReadable()||info.size()<=0){result.missing.insert(u(QFileInfo(f).fileName()));continue;}
          auto current=stampFor(portableSetting(sourceFolder),f,info);if(scannedStamps.value(f)!=current&&lengths.contains(f)){lengths.remove(f);result.durationChanged=true;}
        }
      }return result;
    }
    midia::Result verifiedDay(QDate day,const std::vector<Block>& input,std::vector<mapa::Audio> audio,int cutoff,const std::vector<Block>& old){
      // A disconnected root must never be interpreted as an empty commercial day.
      if(!catalogReady||indexedRoot!=sourceFolder||!QDir(sourceFolder).exists()||!QFileInfo(sourceFolder).isReadable())throw std::runtime_error("Acervo indisponivel; MAPA anterior preservado");
      QElapsedTimer clock;clock.start();for(int attempt=0;attempt<4;++attempt){
        auto result=publishWithPermanent(day,input,audio,cutoff,old);auto check=verifyExport(result.txt,cutoff);
        if(check.missing.empty()&&!check.durationChanged){perfLog("VALIDACAO "+iso(day)+" | "+QString::number(clock.elapsed())+" ms | tentativa "+QString::number(attempt+1));return result;}
        if(!QDir(sourceFolder).exists()||!QFileInfo(sourceFolder).isReadable())throw std::runtime_error("Acervo desconectado; MAPA anterior preservado");
        audio.erase(std::remove_if(audio.begin(),audio.end(),[&](const mapa::Audio& a){return check.missing.contains(a.filename);}),audio.end());
        QTimer::singleShot(0,this,[this]{scan();});
      }
      throw std::runtime_error("Acervo mudou durante a publicacao; atualize o acervo e tente novamente");
    }
'''+s[b:]
 s=rep(s,'auto result=publishWithPermanent(day,readSavedDay(day),audio,cutoff,old);','QElapsedTimer exportClock;exportClock.start();auto input=readSavedDay(day);auto readMs=exportClock.elapsed();auto result=verifiedDay(day,input,audio,cutoff,old);auto validationMs=exportClock.elapsed()-readMs;')
 s=rep(s,'if(!same&&!write(file,bytes))throw std::runtime_error("Falha na escrita atomica do MAPA");','if(!same&&!write(file,bytes))throw std::runtime_error("Falha na escrita atomica do MAPA");perfLog("TXT "+iso(day)+" | rascunho "+QString::number(readMs)+" ms | calculo/validacao "+QString::number(validationMs)+" ms | escrita "+QString::number(exportClock.elapsed()-readMs-validationMs)+" ms | "+(same?"inalterado":"gravado")+" | "+file);')
 # Preserve immediate manual publication, and let automatic work yield between dates.
 a=s.index('    void publishMap(bool manual,bool local=false){');b=s.index('    void newBlock()',a)
 s=s[:a]+r'''    void drainAutoDate(){
      if(!autoPublish->isChecked()||!ready||!catalogReady||autoDates.isEmpty()){autoDates.clear();autoDraining=false;return;}
      auto day=autoDates.takeFirst();if(day>=QDate::currentDate())try{if(destination.isEmpty()||!QDir(destination).exists())throw std::runtime_error("Destino indisponivel");auto status=publishDay(day,destination,catalog());perfLog("AUTO "+iso(day)+" | "+status);}catch(const std::exception& e){state->setText("Auto MAPA • "+iso(day)+" • "+QString::fromUtf8(e.what()));perfLog("AUTO ERRO "+iso(day)+" | "+QString::fromUtf8(e.what()));}
      if(autoDates.isEmpty()){autoDraining=false;return;}QTimer::singleShot(150,this,[this]{drainAutoDate();});
    }
    void publishMap(bool manual,bool local=false){
      QElapsedTimer total;total.start();settings.sync();
      if(settings.status()!=QSettings::NoError||!QFileInfo(workspace).isWritable()){state->setText("Base compartilhada indisponível");return;}
      if(!saveDraft())return;
      if(!ready||!catalogReady){state->setText("Publicação suspensa: acervo ainda não indexado ou indisponível");if(manual&&!scanWorker)scan();return;}
      QString dir=local?QDir(workspace).filePath("exportados"):destination;
      if(dir.isEmpty()||(!local&&!QDir(dir).exists())){state->setText("Destino de MAPA indisponível");if(manual&&!local&&dir.isEmpty())warn("Configure o destino de rede primeiro.");return;}
      if(local&&!QDir().mkpath(dir)){warn("Não foi possível criar a pasta de exportação.");return;}
      try{
        if(manual){
          auto status=publishDay(currentDate,dir,catalog());state->setText(status+" • "+QString::number(total.elapsed()/1000.0,'f',2)+" s");
          perfLog("MANUAL "+iso(currentDate)+" | total "+QString::number(total.elapsed())+" ms | "+status);autoDates.removeAll(currentDate);return;
        }
        if(autoDraining)return;
        auto dates=QDir(QDir(workspace).filePath("rascunhos")).entryList(QStringList{"*.json"},QDir::Files,QDir::Name);
        auto today=QDate::currentDate();if(!QFileInfo::exists(draft(today))&&QFileInfo::exists(modelPath(today)))dates<<iso(today)+".json";
        for(auto& name:dates){auto day=QDate::fromString(QFileInfo(name).completeBaseName(),Qt::ISODate);if(day.isValid()&&day>=today&&!autoDates.contains(day))autoDates<<day;}
        std::sort(autoDates.begin(),autoDates.end());if(autoDates.removeAll(currentDate))autoDates.prepend(currentDate);
        if(!autoDates.isEmpty()){autoDraining=true;QTimer::singleShot(0,this,[this]{drainAutoDate();});}
      }catch(const std::exception& e){state->setText("Publicação suspensa: "+QString::fromUtf8(e.what()));perfLog("ERRO "+iso(currentDate)+" | "+QString::fromUtf8(e.what()));if(manual)warn(QString::fromUtf8(e.what()));}
    }
'''+s[b:]
 s=rep(s,'connect(timer,&QTimer::timeout,this,[this]{saveDraft();scan();if(autoPublish->isChecked())publishMap(false);});','connect(timer,&QTimer::timeout,this,[this]{if(autoPublish->isChecked())publishMap(false);else saveDraft();if(!scanWorker&&(!scanClock.isValid()||scanClock.elapsed()>=60000))scan();});')
 s=rep(s,'sourceFolder=f;settings.setValue("acervo",portableSetting(f));cachedFiles.clear();lengths.clear();signatures.clear();','sourceFolder=f;settings.setValue("acervo",portableSetting(f));catalogReady=false;cachedFiles.clear();scannedStamps.clear();stemIndex.clear();lengths.clear();signatures.clear();')
 s=s.replace('Catarina Mídia — 1.0.7 | homologação','Catarina Mídia — 1.0.8 | homologação').replace('CATARINA MÍDIA  1.0.7','CATARINA MÍDIA  1.0.8')
 return s
edit('src/main.cpp',main)
def ui(s):
 s=rep(s,'QString sig(const QString& f)const{QFileInfo i(QDir(sourceFolder).filePath(f));return key(f)+"|"+QString::number(i.size())+"|"+QString::number(i.lastModified().toMSecsSinceEpoch());}','QString sig(const QString& f)const{return scannedStamps.value(f);}')
 s=rep(s,'pendingProbe.clear();for(auto& f:cachedFiles){auto s=sig(f);','pendingProbe.clear();for(auto& f:cachedFiles){auto s=sig(f);if(s.isEmpty())continue;')
 return s
edit('src/midia2_ui.inc',ui)
def rules(s):
 s=rep(s,'RuleGeneration calculateRules(QDate day,std::vector<Block> input,bool permanentOnly=false){','RuleGeneration calculateRules(QDate day,std::vector<Block> input,bool permanentOnly=false,bool validate=true){')
 s=rep(s,'if(result.issues.isEmpty()&&(!permanentOnly||result.applied>0))try{','if(validate&&result.issues.isEmpty()&&(!permanentOnly||result.applied>0))try{')
 s=rep(s,'auto result=calculateRules(day,input,true);','auto result=calculateRules(day,input,true,false);')
 return s
edit('src/midia5_ui.inc',rules)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.7','VERSION 1.0.8'))
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.7 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.8 - HOMOLOGAÇÃO')
s+='\n1.0.8: desempenho. Publicar agora não dispara duas varreduras; usa o índice de acervo em memória e valida os arquivos efetivamente selecionados nos intervalos futuros. A varredura recursiva roda em thread separada, a cada 60 segundos ou por Atualizar acervo; as durações aproveitam os metadados dessa varredura. Auto MAPA mantém o timer de 15 segundos e distribui as datas em etapas; data selecionada primeiro. TXT diário continua sendo gravado atomicamente; passado preservado; FIXOS, vigências, limites e feriados continuam validados. O arquivo local publicacao-desempenho.log na pasta AppLocalDataLocation informa tempos de indexação, cálculo/validação, gravação e publicação total; rodapé mostra tempo total em segundos. Na primeira abertura aguarde o índice ficar disponível. Áudio novo pode exigir Atualizar acervo antes de publicar. Testar com acervo e compartilhamento reais antes de usar no ar.\n'
p.write_text(s,encoding='utf-8')
