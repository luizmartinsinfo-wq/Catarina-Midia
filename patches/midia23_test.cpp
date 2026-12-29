#include "midia2.hpp"
#include <iostream>
using namespace midia2;
using B=catarina::txt::PlannedBlock;
void check(bool b,const char* why){if(!b)throw std::runtime_error(why);}
int main(){
 // Reproduce the 08:30 block in the report: five active commercials,
 // several disabled ones, and middle/closing jingles.
 std::vector<std::string> master={"ABREAPOIOS","CRESOL","DENIZE","GENIO","BRESSAN","AGROSUL","LUMERTZ","OTICASJ","V","DELLART","DILU","OTICAVS","SEJOLAR","FECHAAPOIOS"};
 std::vector<mapa::Audio> files;Options opt;opt.commercialTimeOnly=true;
 opt.structuralCodes={"ABREAPOIOS","V","FECHAAPOIOS"};
 std::set<std::string> disabled={"DENIZE","GENIO","AGROSUL","OTICASJ","DELLART","OTICAVS"};
 for(auto& t:master){if(t=="V")continue;files.push_back({t+".mp3",{},t});if(opt.structuralCodes.contains(t)){opt.duration["["+t+"]"]=10;continue;}Company c;c.name=t;c.segment=(t=="LUMERTZ"||t=="SEJOLAR")?"construcao":t;c.enabled=!disabled.contains(t);opt.companies[t]=c;opt.duration["["+t+"]"]=40;}
 opt.limits[510]={530,1};opt.positions[510]={{0,"ABREAPOIOS"},{8,"V"},{13,"FECHAAPOIOS"}};
 const std::set<std::string> commands={"V"};
 B b{"","2026-12-29",510,"MAPA",mapa::join(master),"","",false};
 // Old validator would blame FECHAAPOIOS after dropping SEJOLAR. The
 // automatic distribution must still reject the competing placement.
 bool failed=false;try{publish({b},files,{},commands,"2026-12-29",opt,-1,{},nullptr,true);}catch(const std::exception& e){auto s=std::string(e.what());failed=s.find("SEJOLAR")!=std::string::npos&&s.find("Conflito de anunciante/segmento")!=std::string::npos;}
 check(failed,"automatic rule remains strict, real cause named");
 opt.reviewCompetition=true;
 const std::string wanted="08:30 [ABREAPOIOS], [CRESOL], [BRESSAN], [LUMERTZ], V, [DILU], [SEJOLAR], [FECHAAPOIOS]\r\n";
 for(auto day:{"2026-12-29","2026-12-30","2026-12-31","2027-01-01","2027-01-02","2027-01-03"}){
   auto result=publish({b},files,{},commands,day,opt,-1,{},nullptr,true);
   check(result.txt==wanted,"all six future dates, no active ad removed, edges maintained");
   check(result.counts.at("LUMERTZ")==1&&result.counts.at("SEJOLAR")==1&&result.skipped==6,"active contracts preserved");
   check(result.advisories.size()==1&&result.advisories[0].find("LUMERTZ / SEJOLAR")!=std::string::npos,"specific proximity advisory");
 }
 // Reproduce a separator as a media code (not a command), including the
 // master recalculating its index before publication.
 auto withMedia=files;withMedia.push_back({"VINHETA.mp3",{},"V"});
 auto active=compact22(master,opt.positions[510],files,commands,opt,{"2026-12-29",1,510});
 auto after=b;after.codes=mapa::join(active.tokens);auto daily=opt;daily.positions[510]=active.anchors22;
 auto result=publish({after},withMedia,{},{},"2026-12-29",daily,-1,{},nullptr,true);
 check(result.txt.find("[VINHETA]")!=std::string::npos&&result.txt.find("[SEJOLAR]")!=std::string::npos,"relative V media and closing");
 // Repeated advertiser also remains deliberately on the approved master,
 // but is reported. Automatic distribution continues rejecting repeats.
 auto repeat=b;repeat.codes="ABREAPOIOS, LUMERTZ, LUMERTZ, FECHAAPOIOS";auto repeatOpt=opt;repeatOpt.positions[510]={{0,"ABREAPOIOS"},{3,"FECHAAPOIOS"}};
 result=publish({repeat},files,{},commands,"2026-12-29",repeatOpt,-1,{},nullptr,true);check(result.counts["LUMERTZ"]==2&&result.advisories.size()==1,"duplicate warning, no silent removal");
 // Real structural missing media / real capacity are still errors.
 auto missing=files;missing.pop_back();failed=false;try{publish({b},missing,{},commands,"2026-12-29",opt,-1,{},nullptr,true);}catch(const std::exception&e){failed=std::string(e.what()).find("FECHAAPOIOS")!=std::string::npos;}check(failed,"real missing edge blocked");
 auto tight=opt;tight.limits[510]={190,1};failed=false;try{publish({b},files,{},commands,"2026-12-29",tight,-1,{},nullptr,true);}catch(const std::exception&e){failed=std::string(e.what()).find("Limite comercial")!=std::string::npos;}check(failed,"real rigid limit blocked explicitly");
 auto unknown=opt;unknown.duration.erase("[LUMERTZ]");failed=false;try{publish({b},files,{},commands,"2026-12-29",unknown,-1,{},nullptr,true);}catch(const std::exception&e){failed=std::string(e.what()).find("Duracao do comercial desconhecida")!=std::string::npos;}check(failed,"actual unknown duration blocked explicitly");
 auto wrong=opt;wrong.positions[510][0]="FECHAAPOIOS";failed=false;try{publish({b},files,{},commands,"2026-12-29",wrong,-1,{},nullptr,true);}catch(const std::exception&e){failed=std::string(e.what()).find("Posicao FIXA alterada")!=std::string::npos;}check(failed,"genuine incorrect fixed arrangement blocked");
 auto blocked=publish({b},files,{{127,480,540,""}},commands,"2026-12-29",opt,-1,{},nullptr,true);check(blocked.gaps==1&&blocked.advisories.empty()&&blocked.txt.starts_with("#"),"closed interval still excluded");
 std::cout<<"MIDIA MASTER PUBLICATION OK\n";
}
