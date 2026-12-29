from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]); patch=Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s: raise RuntimeError("missing "+a[:180])
    return s.replace(a,b,1)
def edit(p,fn):
    f=root/p;f.write_text(fn(f.read_text(encoding="utf-8")),encoding="utf-8")
def core(s):
    s=rep(s,' bool allowCompetition=false,allowOverflow=false;',' bool allowCompetition=false,allowOverflow=false;\n bool reviewCompetition=false; // master publication: report, never delete scheduled ads for proximity')
    s=rep(s,'std::string reason;bool countsTime=true;','std::string reason;bool countsTime=true;std::string advisory;')
    s=rep(s,'std::vector<std::pair<int,const Company*>> accepted;','struct Accepted{int position;const Company* company;std::string code;};std::vector<Accepted> accepted;')
    s=rep(s,'''   if(e.keep&&!e.protect&&!opt.allowCompetition)for(auto [p,other]:accepted){bool same=c.name==other->name;bool rival=!category(c).empty()&&category(c)==category(*other);
    if((same&&!c.repeat)||(!same&&rival&&position-p-1<std::max(c.separation,other->separation))){e.keep=false;e.reason="Conflito de anunciante/segmento";break;}}
   if(e.keep){accepted.emplace_back(position,&c);++position;}''','''   if(e.keep&&(!e.protect||opt.reviewCompetition)&&!opt.allowCompetition)for(auto& previous:accepted){
    const auto* other=previous.company;int p=previous.position;bool same=c.name==other->name;bool rival=!category(c).empty()&&category(c)==category(*other);
    if((same&&!c.repeat)||(!same&&rival&&position-p-1<std::max(c.separation,other->separation))){
      if(opt.reviewCompetition)e.advisory=(same?std::string("Repeticao do anunciante: "):std::string("Proximidade de segmento: "))+previous.code+" / "+e.code;
      else{e.keep=false;e.reason="Conflito de anunciante/segmento";}
      break;
    }}
   if(e.keep){accepted.push_back({position,&c,e.code});++position;}''')
    anchor='  if(opt.positions.contains(minute)){\n   verified.insert(minute);'
    s=rep(s,anchor,'''  // Report the real rejection BEFORE validating a derived anchor. A
  // rejected earlier commercial must not be misreported as a missing jingle.
  if(strict&&!details){
   for(const auto& e:r.entries)if(!e.keep&&(e.reason=="Conflito de anunciante/segmento"||e.reason=="Excesso de duracao"))
    throw std::runtime_error("Insercao pendente em "+mapa::hour(minute)+": "+e.token+" - "+e.reason+". Redistribua antes de publicar.");
   if(r.conflict){
    for(const auto& e:r.entries)if(e.keep&&e.countsTime&&e.seconds<0)
     throw std::runtime_error("Duracao do comercial desconhecida em "+mapa::hour(minute)+": "+e.token);
    auto limit=opt.limits.find(minute);
    if(limit!=opt.limits.end())throw std::runtime_error("Limite comercial em "+mapa::hour(minute)+": "+std::to_string(r.actual)+" s / "+std::to_string(limit->second.seconds)+" s. Revise o tempo do bloco.");
    throw std::runtime_error("Conflito real no bloco "+mapa::hour(minute));
   }
  }
'''+anchor)
    # Keep earlier diagnostics for previews; strict publication has already
    # distinguished the actual reason above.
    s=rep(s,'  if(strict)for(auto& e:r.entries)if(!e.keep&&(e.reason=="Conflito de anunciante/segmento"||e.reason=="Excesso de duracao"))throw std::runtime_error("Insercao pendente em "+mapa::hour(minute)+": "+e.token+" - "+e.reason+". Redistribua antes de publicar.");','')
    s=rep(s,'keep.push_back(e.token);if(!e.code.empty())','keep.push_back(e.token);if(!e.advisory.empty())out.advisories.push_back(mapa::hour(minute)+" - "+e.advisory);if(!e.code.empty())')
    return s
edit("src/midia2.hpp",core)
edit("src/publication.hpp",lambda s:rep(s,'std::map<int,std::vector<std::string>> unresolved;};','std::map<int,std::vector<std::string>> unresolved;std::vector<std::string> advisories;};'))
def opts(s):
    a='    void commandTimes(){'
    s=rep(s,a,'''    midia2::Options publicationOptions23(QDate day)const{
      auto opt=options(day);
      // The single timetable is the approved manual programme. Proximity
      // remains a constraint in automatic distribution (options()), not a
      // reason to remove an insertion from that already arranged timetable.
      opt.reviewCompetition=master19();return opt;
    }
'''+a)
    s=rep(s,'struct Update21 {int examined=0,changed=0,removed=0;QStringList errors;};','struct Update21 {int examined=0,changed=0,removed=0;QStringList errors,reviews;};')
    s=rep(s,'      if(!result.errors.isEmpty())msg+=" • "+QString::number(result.errors.size())+" pendência(s)";','      if(!result.reviews.isEmpty())msg+=" • "+QString::number(result.reviews.size())+" avisos de proximidade/repetição (publicados)";\n      if(!result.errors.isEmpty())msg+=" • "+QString::number(result.errors.size())+" pendência(s)";')
    s=rep(s,'publishDay(day,destination,catalog(),false,false);++result.changed;','publishDay(day,destination,catalog(),false,false,&result.reviews);++result.changed;')
    s=rep(s,'      if(feedback)feedback->setText(msg);\n      state->setText(msg);','      if(feedback){feedback->setText(msg);feedback->setToolTip(result.reviews.mid(0,50).join(\'\\n\'));}\n      state->setText(msg);state->setToolTip(result.reviews.mid(0,50).join(\'\\n\'));')
    return s
edit("src/midia2_ui.inc",opts)
edit("src/midia5_ui.inc",lambda s:rep(s,'      auto opt=options(day);\n      auto declared=midia2::declarations22(audio,opt.declared);','      auto opt=publicationOptions23(day);\n      auto declared=midia2::declarations22(audio,opt.declared);'))
def ui(s):
    s=s.replace("1.0.22","1.0.23")
    s=rep(s,'u(iso(currentDate)),options(currentDate));for(const auto& [c,n]:result.counts)','u(iso(currentDate)),publicationOptions23(currentDate));for(const auto& [c,n]:result.counts)')
    s=rep(s,'auto opt=options(currentDate);auto present=catalog();','auto opt=publicationOptions23(currentDate);auto present=catalog();')
    s=rep(s,'QString dur;int rejected=0;','QString dur,advisory;int rejected=0;')
    s=rep(s,'dur=fmt(e.seconds);rejected=!e.keep;','dur=fmt(e.seconds);rejected=!e.keep;advisory=q(e.advisory);')
    s=rep(s,'(rejected?" • não publicado":""));it->setBackground','(rejected?" • não publicado":"")+(advisory.isEmpty()?QString():QString(" • Aviso: ")+advisory+" (mantido)"));it->setBackground')
    s=rep(s,'if(p.conflict)footer+=" • REVISAR";','if(p.conflict)footer+=" • REVISAR";int reviews=0;for(auto& e:p.entries)if(e.keep&&!e.advisory.empty())++reviews;if(reviews)footer+=" • "+QString::number(reviews)+" aviso(s)";')
    s=rep(s,'bool local=false,bool allowException=false){auto file=QDir(dir).filePath','bool local=false,bool allowException=false,QStringList* reviews=nullptr){auto file=QDir(dir).filePath')
    s=rep(s,'return QString("%1 • %2 inserções futuras • %3 omitidas por regras • %4 blocos bloqueados").arg(same?"Sem alteração":"Publicado").arg(result.insertions).arg(result.skipped).arg(result.gaps);','''for(const auto& advice:result.advisories){auto message=day.toString("dd/MM/yyyy")+" • "+q(advice);if(reviews)*reviews<<message;perfLog("AVISO PUBLICADO "+message);}return QString("%1 • %2 inserções futuras • %3 omitidas por regras • %4 blocos bloqueados").arg(same?"Sem alteração":"Publicado").arg(result.insertions).arg(result.skipped).arg(result.gaps)+(result.advisories.empty()?QString():QString(" • %1 avisos de proximidade/repetição (mantidos)").arg(result.advisories.size()));''')
    s=rep(s,'QList<QDate> available;QStringList issues;int preserved=0','QList<QDate> available;QStringList issues,reviews;int preserved=0')
    s=rep(s,'if(publish){try{auto status=publishDay(day,dir,catalog(),local);++exported;perfLog("PERIODO "+iso(day)+" | "+status);}catch(const std::exception& e){issues<<day.toString("dd/MM/yyyy")+" • "+QString::fromUtf8(e.what());break;}}','if(publish){try{auto status=publishDay(day,dir,catalog(),local,false,&reviews);++exported;perfLog("PERIODO "+iso(day)+" | "+status);}catch(const std::exception& e){issues<<day.toString("dd/MM/yyyy")+" • "+QString::fromUtf8(e.what());}}')
    s=rep(s,'      state->setText(summary);perfLog("PERIODO "+summary);','      if(!reviews.isEmpty())summary+=" • "+QString::number(reviews.size())+" avisos não impeditivos (inserções mantidas)";\n      state->setText(summary);state->setToolTip(reviews.mid(0,50).join(\'\\n\'));perfLog("PERIODO "+summary);')
    s=rep(s,'exceptionUsed=false;auto status=publishDay(currentDate,dir,catalog(),local,true);','exceptionUsed=false;QStringList reviews;auto status=publishDay(currentDate,dir,catalog(),local,true,&reviews);state->setToolTip(reviews.mid(0,50).join(\'\\n\'));')
    return s
edit("src/main.cpp",ui)
shutil.copyfile(patch/"midia23_test.cpp",root/"tests/midia23_test.cpp")
edit("CMakeLists.txt",lambda s:s.replace("VERSION 1.0.22","VERSION 1.0.23")+'\nadd_executable(midia23_test tests/midia23_test.cpp src/automacao/legacy_txt_plan.cpp)\ntarget_include_directories(midia23_test PRIVATE src)\nadd_test(NAME midia_master_publication COMMAND midia23_test)\n')
edit("LEIA_PRIMEIRO.txt",lambda s:s.replace("CATARINA MÍDIA 1.0.22 - HOMOLOGAÇÃO","CATARINA MÍDIA 1.0.23 - HOMOLOGAÇÃO")+'\n1.0.23: HORARIOS.txt - publicação preserva inserções elegíveis e ordem aprovada; concorrência/repetição são avisos não impeditivos, sem alterar as regras usadas na distribuição automática. Duração, mídia ausente, vigência e posições realmente fixas continuam validadas. O nome do comercial descartado ou limite real aparece antes de qualquer erro secundário de posição. Exportação por período tenta cada data e preserva as com falhas reais.\n')
