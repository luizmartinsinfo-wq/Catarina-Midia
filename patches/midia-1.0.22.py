from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]); patch=Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s: raise RuntimeError("missing "+a[:180])
    return s.replace(a,b,1)
def edit(p,fn):
    f=root/p;f.write_text(fn(f.read_text(encoding="utf-8")),encoding="utf-8")
# Capture the actual unresolved token, rather than blaming the nearest fixed.
def publication(s):
    s=rep(s,'std::map<std::string,int> counts;};','std::map<std::string,int> counts;std::map<int,std::vector<std::string>> unresolved;};')
    s=rep(s,'auto code=mapa::upper(t);auto group=groups.find(code);','auto code=mapa::upper(t);auto skip=[&]{if(b.minuteOfDay>cutoff){++out.skipped;out.unresolved[b.minuteOfDay].push_back(t);}};auto group=groups.find(code);')
    # The base resolver may still reject missing, ambiguous or invalid tokens.
    s=s.replace('if(b.minuteOfDay>cutoff)++out.skipped;','skip();')
    s=rep(s,'{++out.skipped;continue;}\n   try{tokens.push_back(nameToken(a->filename));}catch(const std::runtime_error&){++out.skipped;continue;}','{skip();continue;}\n   try{tokens.push_back(nameToken(a->filename));}catch(const std::runtime_error&){skip();continue;}')
    return s
edit("src/publication.hpp",publication)
def core(s):
    s=rep(s,'#include "midia5.hpp"','#include "midia5.hpp"\n#include "midia21_quick.hpp"')
    s=rep(s,' std::map<int,midia5::Slots> positions;',' std::map<int,midia5::Slots> positions;\n std::vector<mapa::Audio> declared; // linked metadata, including unavailable files')
    marker='inline midia::Result publish('
    i=s.index(marker)
    s=s[:i]+(patch/"midia22_core.inc").read_text(encoding="utf-8")+"\n"+s[i:]
    s=rep(s,'const Options& opt,int cutoff=-1','Options opt,int cutoff=-1')
    s=rep(s,' auto resolved=midia::publish(blocks,files,gaps,commands,date,cutoff,old);',''' // Validate against the original master, then compact only deliberate
 // omissions. Physical absence must NOT be treated as a disabled audio.
 auto declared=declarations22(files,opt.declared);int deliberate=0;
 for(auto& b:blocks)if(b.minuteOfDay>cutoff&&!invalidPositions.contains(b.minuteOfDay)&&!midia::blocked(gaps,{date,midia::weekday(date),b.minuteOfDay})){
   auto it=opt.positions.find(b.minuteOfDay);midia5::Slots anchors22=it==opt.positions.end()?midia5::Slots{}:it->second;
   auto effective=compact22(maker::gradeTokens(b.codes),anchors22,declared,commands,opt,{date,midia::weekday(date),b.minuteOfDay});
   deliberate+=effective.omitted;b.codes=mapa::join(effective.tokens);if(it!=opt.positions.end())it->second=std::move(effective.anchors22);
 }
 auto resolved=midia::publish(blocks,files,gaps,commands,date,cutoff,old);
 // In strict publication, identify the actual unresolved reference. In the
 // preview retain details; the fixed validator below reports real conflicts.
 if(strict&&!details)for(auto& [m,missing]:resolved.unresolved)if(!missing.empty())throw std::runtime_error("Midia ausente, ambigua ou sem audio elegivel em "+mapa::hour(m)+": "+mapa::join(missing)+". Confira o codigo e o acervo.");''')
    s=rep(s,'out.skipped=resolved.skipped;out.gaps=resolved.gaps;','out.skipped=resolved.skipped+deliberate;out.gaps=resolved.gaps;out.unresolved=resolved.unresolved;')
    s=rep(s,'if(!details)throw std::runtime_error("Sequencia FIXA incompleta no bloco "+mapa::hour(minute)+" (midia ausente, regra ou posicao)");','''if(!details){auto missing=resolved.unresolved.find(minute);if(missing!=resolved.unresolved.end())throw std::runtime_error("Midia ausente, ambigua ou sem audio elegivel em "+mapa::hour(minute)+": "+mapa::join(missing->second));throw std::runtime_error("Posicao FIXA nao atendida em "+mapa::hour(minute)+": "+t+" (posicao "+std::to_string(p+1)+")");}''')
    s=rep(s,'throw std::runtime_error("Sequencia FIXA sem midia no bloco "+mapa::hour(m));','throw std::runtime_error("Sequencia FIXA sem midia em "+mapa::hour(m)+": "+fixedSlots.begin()->second);')
    return s
edit("src/midia2.hpp",core)
def options(s):
    s=rep(s,'o.companies[u(link.value("code").toString())]=c;','''o.companies[u(link.value("code").toString())]=c;
        auto file=link.value("file").toString();if(!file.isEmpty())o.declared.push_back({u(QFileInfo(file).fileName()),rules.value(key(file),mapa::Rule{!resolved(file).inactive}),u(link.value("code").toString())});''')
    # Before full regeneration, reapply all intentional advertiser suspensions to
    # existing files. A separate, genuinely missing media cannot restore old ads.
    s=rep(s,'      if(files.empty())return result;\n      if(!ready||!catalogReady||!saveDraft())','''      if(files.empty())return result;
      QSet<QString> pausedTargets;
      for(int i=0;i<advertisers.size();++i)if(!advertisers.at(i).toObject().value("enabled").toBool(true)){
        if(advertisers.at(i).toObject().value("links").toArray().isEmpty())continue;
        try{pausedTargets.unite(advertiserTokens21(i));}catch(const std::exception& e){result.errors<<"Suspensão: "+advertisers.at(i).toObject().value("name").toString()+" • "+q(e.what());}
      }
      if(!pausedTargets.isEmpty()){auto paused=suspendPublished21(pausedTargets,parent);result.removed=paused.removed;result.errors.append(paused.errors);}
      if(!ready||!catalogReady||!saveDraft())''')
    s=rep(s,'      if(!result.errors.isEmpty())msg+=" • "+QString::number(result.errors.size())+" pendência(s)";','      if(!pause&&result.removed)msg+=" • "+QString::number(result.removed)+" inserções suspensas retiradas";\n      if(!result.errors.isEmpty())msg+=" • "+QString::number(result.errors.size())+" pendência(s)";')
    s=rep(s,'Arquivos não atualizados mantêm a programação anterior.','Arquivos com outras pendências preservam a programação anterior, exceto as suspensões que já foram aplicadas.')
    return s
edit("src/midia2_ui.inc",options)
def publishui(s):
    # Build the effective programme from the master only in memory; preserve
    # the raw master and all rules. The engine also compacts any omitted fixed.
    a=s.index('      if(master19()){for(auto& b:input)')
    b=s.index('\n\n      if(hasPermanent()',a)
    s=s[:a]+'''      auto declared=midia2::declarations22(audio,opt.declared);
      if(master19())for(auto& b:input)if(b.minuteOfDay>cutoff&&!closed(day,b.minuteOfDay)){
        auto t=maker::gradeTokens(b.codes);auto effective=midia2::compact22(t,{},declared,commands,opt,{u(iso(day)),day.dayOfWeek()-1,b.minuteOfDay});b.codes=mapa::join(effective.tokens);
      }'''+s[b:]
    a=s.index('      // A disabled/scheduled-out audio is an intentional omission')
    b=s.index('      std::map<std::string,int> expected;',a)
    s=s[:a]+s[b:]
    s=rep(s,'auto code=u(groupCode(q(t)));auto it=opt.companies.find(code);','auto code=midia2::tokenCode22(t,declared);auto it=opt.companies.find(code);')
    s=rep(s,'!midia21::intentionalOmission(declared,t,code,{d,day.dayOfWeek()-1,b.minuteOfDay})','midia2::omission22(t,declared,commands,opt,{d,day.dayOfWeek()-1,b.minuteOfDay}).empty()')
    return s
edit("src/midia5_ui.inc",publishui)
def main(s):
    s=s.replace("1.0.21","1.0.22")
    s=rep(s,'auto opt=options(currentDate);if(catalogReady)try{midia2::publish(blocks,catalog(),','auto opt=options(currentDate);auto present=catalog();auto declared=midia2::declarations22(present,opt.declared);if(catalogReady)try{midia2::publish(blocks,present,')
    s=rep(s,'       if(dur.isEmpty()){auto v=opt.duration.find(mapa::upper(t));','''       auto omission=midia2::omission22(t,declared,commands,opt,{u(iso(currentDate)),currentDate.dayOfWeek()-1,m});
       if(!omission.empty()){shown+=" • "+q(omission);dur="—";rejected=1;}
       if(dur.isEmpty()){auto v=opt.duration.find(mapa::upper(t));''')
    s=rep(s,'it->setData(Qt::UserRole+4,rejected);it->setToolTip','it->setData(Qt::UserRole+4,rejected);it->setData(Qt::UserRole+7,!omission.empty());it->setToolTip')
    s=rep(s,'bool missing=!commands.contains(mapa::upper(u(t)))&&!hasAudio(t);','bool missing=!i->data(Qt::UserRole+7).toBool()&&!commands.contains(mapa::upper(u(t)))&&!hasAudio(t);')
    return s
edit("src/main.cpp",main)
shutil.copyfile(patch/"midia22_test.cpp",root/"tests/midia22_test.cpp")
edit("CMakeLists.txt",lambda s:s.replace("VERSION 1.0.21","VERSION 1.0.22")+'\nadd_executable(midia22_test tests/midia22_test.cpp src/automacao/legacy_txt_plan.cpp)\ntarget_include_directories(midia22_test PRIVATE src)\nadd_test(NAME midia_intentional_omissions COMMAND midia22_test)\n')
edit("LEIA_PRIMEIRO.txt",lambda s:s.replace("CATARINA MÍDIA 1.0.21 - HOMOLOGAÇÃO","CATARINA MÍDIA 1.0.22 - HOMOLOGAÇÃO")+'\n1.0.22: Retirada intencional de comerciais desativados ou fora de vigência antes de validar as posições fixas, sem modificar HORARIOS.txt. Se houver mídia realmente não resolvida, o aviso informa o horário e o código/nome. Atualizar MAPAs reaplica suspensões dos anunciantes mesmo se uma pendência independente impedir a republicação integral.\n')
