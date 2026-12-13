from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:160])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def core(s):
 # Contract scheduling in commercial-only mode refers to the scheduled
 # interval, not the unknowable elapsed time of dynamic noncommercial audio.
 s=rep(s,'((c.from!=0||c.to!=1440)&&(uncertain||e.seconds<0||begin<c.from*60||begin+e.seconds>c.to*60||begin>=c.to*60))','((c.from!=0||c.to!=1440)&&(opt.commercialTimeOnly?(moment.minute<c.from||moment.minute>=c.to):(uncertain||e.seconds<0||begin<c.from*60||begin+e.seconds>c.to*60||begin>=c.to*60)))')
 return s
edit('src/midia2.hpp',core)
def ui2(s):
 a=s.index('    bool candidate(');b=s.index('    void programAdvertiser(',a)
 s=s[:a]+r'''    bool candidate(int idx,const QString& token,std::vector<Block>& trial,QString& why){
      if(idx<0||idx>=int(trial.size())){why="Intervalo inexistente";return false;}
      auto day=currentDate;int m=trial[idx].minuteOfDay;
      if(day<QDate::currentDate()||(day==QDate::currentDate()&&m<=minute(QTime::currentTime()))){why="Horário já passou";return false;}
      if(closed(day,m)){why="Faixa sem comerciais";return false;}if(!catalogReady){why="Acervo indisponível";return false;}
      auto opt=options(day);auto audio=catalog();auto code=mapa::upper(u(groupCode(token)));mapa::Moment moment{u(iso(day)),day.dayOfWeek()-1,m};
      if(auto ci=opt.companies.find(code);ci!=opt.companies.end()){auto& c=ci->second;
        if(!c.enabled){why="Anunciante suspenso";return false;}if((!c.start.empty()&&moment.date<c.start)||(!c.end.empty()&&moment.date>c.end)){why="Contrato fora da vigência";return false;}
        if(!(c.days&(1u<<moment.weekday))){why="Dia da semana não contratado";return false;}if(m<c.from||m>=c.to){why="Fora da faixa de horário contratada";return false;}
      }
      int linked=0,eligible=0,exclusive=0,known=0;std::set<std::string> stems;
      for(auto& f:audio){auto n=mapa::resolve(f.filename,f.assigned);if(!n||n.code!=code)continue;++linked;if(!mapa::eligible(f.rule,moment))continue;++eligible;if(f.rule.exclusive)++exclusive;try{auto k=mapa::upper(midia::nameToken(f.filename));stems.insert(k);if(opt.duration.contains(k)&&opt.duration.at(k)>=0)++known;}catch(...){}}
      if(!linked&&!commands.contains(code)){why="Código "+token+" sem arquivo vinculado no acervo";return false;}if(linked&&!eligible){why="Nenhum áudio ativo do código "+token+" nesta data/horário";return false;}if(exclusive>1){why="Mais de um áudio exclusivo ativo no código "+token;return false;}
      if(linked&&!known&&opt.limits.contains(m)&&opt.limits.at(m).mode){why="Duração do áudio "+token+" ainda não identificada; atualize o acervo";return false;}
      auto original=maker::gradeTokens(trial[idx].codes);
      if(auto ci=opt.companies.find(code);ci!=opt.companies.end()&&!ci->second.repeat){for(auto& t:original){auto k=u(groupCode(q(t)));auto other=opt.companies.find(k);if(other!=opt.companies.end()&&other->second.name==ci->second.name){why="Anunciante já está neste intervalo";return false;}}}
      // Simulate only the edited block to isolate its rejection reason, then
      // verify the actual whole-day rotation and preserve all prior insertions.
      try{
        auto local=opt;local.positions.clear();if(!simple14())local.positions[m]=positions(day,m);
        auto evaluate=[&](const Block& block,const midia2::Options& o,std::map<int,midia2::BlockResult>& detail){return midia2::publish({block},audio,gaps,commands,u(iso(day)),o,-1,{},&detail);};
        std::map<int,midia2::BlockResult> baselineDetail;auto baseline=evaluate(trial[idx],local,baselineDetail);
        if(baselineDetail.contains(m)&&baselineDetail.at(m).conflict){why=baselineDetail.at(m).unknown?"Duração comercial desconhecida em item já existente":"FIXO ou limite comercial do intervalo incompatível";return false;}
        std::map<int,midia2::BlockResult> beforeDetails;auto before=midia2::publish(trial,audio,gaps,commands,u(iso(day)),opt,-1,{},&beforeDetails);
        int end=int(original.size())-suffix13(day,original);QStringList reasons;
        auto record=[&](QString message){if(!reasons.contains(message))reasons<<message;};
        for(int at=end;at>=0;--at){
          auto n=original;n.insert(n.begin()+at,u(token));
          bool simple=simple14()&&!settings.value(simpleSuspendKey14(day,m)).toBool();
          if(simple){auto o=standard14();bool timed=false;for(auto& x:original)if(matchesCode14(x,o.value("signal").toString())||matchesCode14(x,o.value("hour").toString()))timed=true;n=arrange14(n,o,timed);}
          else if(!midia5::matches(n,positions(day,m))||!keepSuffix13(day,original,n)){record("Posição FIXA protegida");continue;}
          if(!validPositions(idx,n)){record("Posição manual protegida");continue;}
          auto next=trial;next[idx].codes=mapa::join(n);std::map<int,midia2::BlockResult> detail;auto result=evaluate(next[idx],local,detail);
          if(!detail.contains(m)){record("Nenhum áudio resolvido no intervalo");continue;}
          auto& block=detail.at(m);if(block.conflict){record(block.unknown?"Duração comercial desconhecida":"Limite comercial ou FIXO incompatível");continue;}
          bool ok=result.counts[code]==baseline.counts[code]+1&&result.insertions==baseline.insertions+1;
          for(auto& [c,count]:baseline.counts)if(result.counts[c]<count)ok=false;
          if(!ok){for(auto& e:block.entries)if(!e.keep)record(q(e.code.empty()?e.token:e.code)+" — "+q(e.reason));if(result.counts[code]<=baseline.counts[code])record("Áudio do código não elegível ou nome duplicado");continue;}
          std::map<int,midia2::BlockResult> afterDetails;auto after=midia2::publish(next,audio,gaps,commands,u(iso(day)),opt,-1,{},&afterDetails);
          bool safe=after.insertions==before.insertions+1&&after.counts[code]==before.counts[code]+1;
          for(auto& [c,count]:before.counts)if(after.counts[c]<count)safe=false;
          for(auto& [time,d]:afterDetails)if(d.conflict&&(!beforeDetails.contains(time)||!beforeDetails.at(time).conflict))safe=false;
          if(!safe){for(auto& [time,d]:afterDetails){int prior=beforeDetails.contains(time)?beforeDetails.at(time).discarded:0;if(d.discarded>prior||d.conflict&&(!beforeDetails.contains(time)||!beforeDetails.at(time).conflict)){for(auto& e:d.entries)if(!e.keep)record(q(mapa::hour(time))+" • "+q(e.code.empty()?e.token:e.code)+" — "+q(e.reason));if(d.conflict)record(q(mapa::hour(time))+" • conflito após rodízio");}}record("Rodízio diário reduziria inserções existentes");continue;}
          trial=std::move(next);return true;
        }
        why=reasons.isEmpty()?"Não foi possível localizar posição elegível":reasons.mid(0,3).join("; ");return false;
      }catch(const std::exception& e){why=QString::fromUtf8(e.what());return false;}
    }
'''+s[b:]
 return s
edit('src/midia2_ui.inc',ui2)
def main(s):
 s=s.replace('Catarina Mídia — 1.0.16 | homologação','Catarina Mídia — 1.0.17 | homologação').replace('CATARINA MÍDIA  1.0.16','CATARINA MÍDIA  1.0.17')
 return s
edit('src/main.cpp',main)
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' {
 midia2::Options commercial;commercial.commercialTimeOnly=true;commercial.structuralCodes={"TTSHC","V"};commercial.commercialCodes={"DENIZE"};commercial.duration["DENIZE"]=35;commercial.limits[600]={390,1};
 midia2::Company denize;denize.name="DENIZE";denize.from=480;denize.to=1080;commercial.companies["DENIZE"]=denize;
 std::vector<midia2::Entry> entries={{"TTSHC",""},{"V","V"},{"DENIZE","DENIZE"}};
 auto within=midia2::filter(entries,commercial,{"2026-12-14",0,600});
 check(!within.conflict&&within.entries.back().keep&&within.actual==35&&within.totalUnknown,"scheduled commercial survives unknown structural duration");
 auto outside=midia2::filter(entries,commercial,{"2026-12-14",0,420});
 check(!outside.entries.back().keep,"contract interval restriction still enforced");
 }
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.16','VERSION 1.0.17'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.16 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.17 - HOMOLOGAÇÃO')+'\n1.0.17: faixa contratual validada pelo horário do intervalo, não pelo tempo indeterminado de vinhetas e TTS. Distribuidor apresenta motivos específicos de rejeição, simula o bloco e confere a rotação diária sem reduzir inserções existentes.\n')
