from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:160])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def core(s):
 # Keep legacy core behavior available to existing standalone consumers/tests.
 s=rep(s,'struct Options {','''struct Options {
 bool commercialTimeOnly=false;
 std::set<std::string> commercialMedia,commercialCodes,structuralCodes;
''')
 s=rep(s,'bool protect=false,keep=true;std::string reason;','bool protect=false,keep=true;std::string reason;bool countsTime=true;')
 s=rep(s,'bool unknown=false,conflict=false;};','bool unknown=false,conflict=false;int totalPlanned=0,totalActual=0;bool totalUnknown=false;};')
 s=rep(s,'inline BlockResult filter(',r'''inline bool countsCommercialTime(const Entry& e,const Options& opt){
 if(!opt.commercialTimeOnly)return true;
 auto token=mapa::upper(e.token),code=mapa::upper(e.code);
 if(protectedToken(token)||opt.structuralCodes.contains(token)||opt.structuralCodes.contains(code))return false;
 return opt.commercialMedia.contains(token)||opt.commercialCodes.contains(code)||opt.commercialCodes.contains(token)||opt.companies.contains(code)||opt.companies.contains(token);
}
inline BlockResult filter(''')
 s=rep(s,'if(e.seconds<0)r.unknown=true;else r.planned+=e.seconds;','''e.countsTime=countsCommercialTime(e,opt);if(e.seconds<0){r.totalUnknown=true;if(e.countsTime)r.unknown=true;}else{r.totalPlanned+=e.seconds;if(e.countsTime)r.planned+=e.seconds;}''')
 s=rep(s,'r.actual=elapsed;','r.totalActual=elapsed;r.actual=0;for(auto& e:r.entries)if(e.keep&&e.countsTime&&e.seconds>=0)r.actual+=e.seconds;')
 s=rep(s,'if(e.keep&&e.seconds<0){r.conflict=true;return r;}','if(e.keep&&e.countsTime&&e.seconds<0){r.conflict=true;return r;}')
 s=rep(s,'if(e.keep&&e.protect)protectedSeconds+=e.seconds;','if(e.keep&&e.protect&&e.countsTime)protectedSeconds+=e.seconds;')
 s=rep(s,'return e.keep&&!e.protect&&(&e-r.entries.data())>last;','return e.keep&&e.countsTime&&!e.protect&&(&e-r.entries.data())>last;')
 s=rep(s,'if(it==r.entries.rend()){if(lim.mode==1)r.conflict=true;break;}','if(it==r.entries.rend()){if(lim.mode==1||opt.commercialTimeOnly)r.conflict=true;break;}')
 s=rep(s,'if(lim.mode==2&&std::abs(r.actual-lim.seconds)<std::abs(next-lim.seconds))break;','if(!opt.commercialTimeOnly&&lim.mode==2&&std::abs(r.actual-lim.seconds)<std::abs(next-lim.seconds))break;')
 s=rep(s,'r.actual=next;++r.discarded;','r.actual=next;r.totalActual-=it->seconds;++r.discarded;')
 # In a diagnostic simulation, mark an invalid fixed block instead of aborting
 # all the other blocks. Actual strict publication still rejects it.
 s=rep(s,'for(auto& b:blocks)if(b.minuteOfDay>cutoff&&!midia::blocked(gaps,{date,midia::weekday(date),b.minuteOfDay})&&opt.positions.contains(b.minuteOfDay)&&!midia5::matches(maker::gradeTokens(b.codes),opt.positions.at(b.minuteOfDay)))throw std::runtime_error("Posicao FIXA alterada no bloco "+mapa::hour(b.minuteOfDay));','''std::set<int> invalidPositions;for(auto& b:blocks)if(b.minuteOfDay>cutoff&&!midia::blocked(gaps,{date,midia::weekday(date),b.minuteOfDay})&&opt.positions.contains(b.minuteOfDay)&&!midia5::matches(maker::gradeTokens(b.codes),opt.positions.at(b.minuteOfDay))){if(!details)throw std::runtime_error("Posicao FIXA alterada no bloco "+mapa::hour(b.minuteOfDay));invalidPositions.insert(b.minuteOfDay);(*details)[b.minuteOfDay].conflict=true;}''')
 s=rep(s,'if(minute<=cutoff){out.txt+=line+"\\r\\n";continue;}','if(minute<=cutoff){out.txt+=line+"\\r\\n";continue;}if(invalidPositions.contains(minute))continue;')
 # Missing whole protected block must also be visible in simulation.
 s=rep(s,'if(!details)throw std::runtime_error("Sequencia FIXA sem midia no bloco "+mapa::hour(m));','{if(!details)throw std::runtime_error("Sequencia FIXA sem midia no bloco "+mapa::hour(m));(*details)[m].conflict=true;}')
 return s
edit('src/midia2.hpp',core)
def ui2(s):
 s=rep(s,'midia2::Options o;','''midia2::Options o;o.commercialTimeOnly=true;
      if(simple14()){auto standard=standard14();for(auto k:{"first","middle","last","signal","hour"}){auto c=standard.value(k).toString().toUpper();if(!c.isEmpty())o.structuralCodes.insert(u(c));}}
      for(auto f:cachedFiles){bool counted=false;for(auto part:categoryOf(f).split('/',Qt::SkipEmptyParts)){auto folder=normalized(part);if(folder=="comerciais"||folder=="comercial"||folder=="spots"||folder=="spot"||folder=="chamadas"||folder=="chamada"||folder.startsWith("chamadas ")||folder.startsWith("spots ")||folder.startsWith("comerciais "))counted=true;if(folder.startsWith("vinheta")||folder.startsWith("hora certa")||folder.startsWith("sinal da hora")){counted=false;break;}}
        if(!counted)continue;try{o.commercialMedia.insert(mapa::upper(midia::nameToken(u(QFileInfo(f).fileName()))));auto n=resolved(f);if(n){o.commercialCodes.insert(n.code);if(lengths.value(f,-1)>=0)o.duration[n.code]=qMax(o.duration[n.code],lengths.value(f));}}catch(...){}
      }
      // TTS whose title explicitly identifies a commercial, spot or chamada.
      for(auto it=ttsEntries.cbegin();it!=ttsEntries.cend();++it){auto a=it.value();auto name=normalized(a.value("nome").toString());if(!a.value("hora_certa").toBool()&&(name.startsWith("comercial ")||name.startsWith("spot ")||name.startsWith("chamada ")))o.commercialCodes.insert(u(it.key()));}
''')
 s=rep(s,'auto before=midia2::publish(trial,audio,gaps,commands,u(iso(currentDate)),opt);','''std::map<int,midia2::BlockResult> beforeDetails;auto before=midia2::publish(trial,audio,gaps,commands,u(iso(currentDate)),opt,-1,{},&beforeDetails);int m=trial[idx].minuteOfDay;
        if(beforeDetails.contains(m)&&beforeDetails.at(m).conflict){why="Este intervalo tem duração comercial desconhecida ou FIXO incompatível";return false;}''')
 s=rep(s,'auto after=midia2::publish(next,audio,gaps,commands,u(iso(currentDate)),opt);bool preserved=','''std::map<int,midia2::BlockResult> afterDetails;auto after=midia2::publish(next,audio,gaps,commands,u(iso(currentDate)),opt,-1,{},&afterDetails);if(!afterDetails.contains(m)||afterDetails.at(m).conflict||afterDetails.at(m).discarded>(beforeDetails.contains(m)?beforeDetails.at(m).discarded:0))continue;
        bool newConflict=false;for(auto& [time,detail]:afterDetails)if(detail.conflict&&(!beforeDetails.contains(time)||!beforeDetails.at(time).conflict))newConflict=true;if(newConflict)continue;
        bool preserved=''')
 s=s.replace('Tempo do intervalo "+q(mapa::hour(m))','Tempo comercial do intervalo "+q(mapa::hour(m))').replace('f->addRow("Tempo alvo",seconds);','f->addRow("Tempo comercial alvo",seconds);')
 return s
edit('src/midia2_ui.inc',ui2)
def main(s):
 s=rep(s,'footer+=" • "+fmt(p.planned);if(p.unknown)footer+=" + ?";if(p.discarded)footer+=" → "+fmt(p.actual);if(p.conflict)footer+=" • REVISAR";','footer+=" • COM "+fmt(p.planned);if(p.unknown)footer+=" + ?";if(p.discarded)footer+=" → "+fmt(p.actual);if(p.conflict)footer+=" • REVISAR";footer+=" • TOTAL "+fmt(p.totalPlanned);if(p.totalUnknown)footer+=" + ?";')
 s=s.replace('Catarina Mídia — 1.0.15 | homologação','Catarina Mídia — 1.0.16 | homologação').replace('CATARINA MÍDIA  1.0.15','CATARINA MÍDIA  1.0.16')
 return s
edit('src/main.cpp',main)
edit('src/midia10_ui.inc',lambda s:s.replace('Limite padrão dos intervalos','Limite de tempo comercial dos intervalos').replace('f->addRow("Tempo padrão",target);','f->addRow("Tempo comercial padrão",target);f->addRow(new QLabel("Comerciais, spots e chamadas. Vinhetas, sinal e Hora Certa não entram no limite."));'))
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' {
 midia2::Options commercial;commercial.commercialTimeOnly=true;commercial.commercialCodes={"C001","SPOT","CHAMADA"};commercial.structuralCodes={"ABRE","FECHA","SINAL","TTSHC","V"};
 commercial.duration={{"ABRE",15},{"C001",180},{"SPOT",120},{"CHAMADA",90},{"FECHA",10}};
 commercial.limits[510]={390,1};
 std::vector<midia2::Entry> items={{"ABRE","ABRE"},{"SINAL","SINAL"},{"TTSHC",""},{"C001","C001"},{"V","V"},{"SPOT","SPOT"},{"CHAMADA","CHAMADA"},{"FECHA","FECHA"}};
 auto scoped=midia2::filter(items,commercial,{"2026-12-14",0,510});
 check(!scoped.conflict&&!scoped.unknown&&scoped.totalUnknown&&scoped.planned==390&&scoped.actual==390&&scoped.totalPlanned==415&&scoped.discarded==0,"commercial scope excludes unknown jingles and hour commands");
 commercial.duration["CHAMADA"]=91;
 auto overflow=midia2::filter(items,commercial,{"2026-12-14",0,510});
 check(overflow.discarded==1&&overflow.entries.back().keep&&overflow.actual==300,"commercial overflow never trims closing jingle");
 commercial.duration.erase("SPOT");
 auto unknown=midia2::filter(items,commercial,{"2026-12-14",0,510});
 check(unknown.conflict&&unknown.unknown,"unknown commercial duration still protected");
 }
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.15','VERSION 1.0.16'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.15 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.16 - HOMOLOGAÇÃO')+'\n1.0.16: limites contam comerciais, spots e chamadas identificados por pasta/cadastro; excluem a estrutura de vinhetas e Hora Certa. Rodapé separa tempo comercial e total estimado. Duração comercial desconhecida continua bloqueando o intervalo afetado, não todos os demais na simulação. Publicação permanece estrita. Cadastros e limites existentes preservados.\n')
