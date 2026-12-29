#include "midia2.hpp"
#include <iostream>
using namespace midia2;
using B=catarina::txt::PlannedBlock;
void check(bool b,const char* s){if(!b)throw std::runtime_error(s);}
int main(){
 std::string date="2026-12-29";
 mapa::Rule off;off.enabled=false;mapa::Rule tueOff;tueOff.scheduled=true;tueOff.days=1;
 std::vector<mapa::Audio> files={{"Abre.mp3",{},"ABRE"},{"Jany Natal.mp3",off,"JANY"},{"Outro.mp3",{},"OUTRO"},{"V.mp3",{},"V"},{"Fecha.mp3",{},"FECHA"},{"Manas.mp3",tueOff,"MANAS"}};
 B b{"",date,570,"MAPA","ABRE, JANY, OUTRO, V, MANAS, FECHA","","",false};Options opt;
 opt.positions[570]={{0,"ABRE"},{3,"V"},{5,"FECHA"}};opt.structuralCodes={"ABRE","V","FECHA"};
 Company j;j.name="Jany";opt.companies["JANY"]=j;
 Company a;a.name="Manas";opt.companies["MANAS"]=a;
 auto good=publish({b},files,{}, {},date,opt,-1,{},nullptr,true);
 check(good.txt=="09:30 [Abre], [Outro], [V], [Fecha]\r\n","disabled and out of week before anchors");
 check(good.skipped==2,"deliberate omissions counted");
 opt.companies["JANY"].enabled=false;files[1].rule={};good=publish({b},files,{}, {},date,opt,-1,{},nullptr,true);
 check(good.txt.find("Jany")==std::string::npos,"company pause before anchor");
 opt.companies["JANY"].enabled=true;good=publish({b},files,{}, {},date,opt,-1,{},nullptr,true);
 check(good.txt=="09:30 [Abre], [Jany Natal], [Outro], [V], [Fecha]\r\n","reactivation restores original placement");
 auto missing=files;missing.erase(missing.begin()+3);opt.declared=files;
 bool failure=false;try{publish({b},missing,{}, {},date,opt,-1,{},nullptr,true);}catch(const std::exception&e){failure=std::string(e.what()).find("09:30: V")!=std::string::npos;}check(failure,"real missing fixed code identified");
 missing=files;missing.erase(missing.begin()+1);failure=false;try{publish({b},missing,{}, {},date,opt,-1,{},nullptr,true);}catch(const std::exception&e){failure=std::string(e.what()).find("09:30: JANY")!=std::string::npos;}check(failure,"enabled linked file unavailable is not pause");
 opt.declared[1].rule.enabled=false;good=publish({b},missing,{}, {},date,opt,-1,{},nullptr,true);check(good.txt.find("Jany")==std::string::npos,"disabled linked file unavailable intentionally silent");
 opt.declared.clear();files[5].rule={};opt.companies["MANAS"].enabled=false;opt.positions[570]={{0,"ABRE"},{3,"V"},{4,"MANAS"},{5,"FECHA"}};good=publish({b},files,{}, {},date,opt,-1,{},nullptr,true);check(good.txt.find("[Fecha]")!=std::string::npos&&good.txt.find("Manas")==std::string::npos,"paused fixed commercial does not block closing");
 auto wrong=opt;wrong.positions[570][0]="OTHER";failure=false;try{publish({b},files,{}, {},date,wrong,-1,{},nullptr,true);}catch(...){failure=true;}check(failure,"genuine altered master anchor still blocked");
 B explicitB=b;explicitB.codes="ABRE, [Jany Natal], V, FECHA";opt.positions[570]={{0,"ABRE"},{2,"V"},{3,"FECHA"}};files[1].rule.enabled=false;
 good=publish({explicitB},files,{}, {},date,opt,-1,{},nullptr,true);check(good.txt=="09:30 [Abre], [V], [Fecha]\r\n","exact filename intentional pause");
 auto newfiles=files;newfiles.push_back({"Jany Novo.mp3",{},"JANY"});b.codes="ABRE, JANY, V, FECHA";good=publish({b},newfiles,{}, {},date,opt,-1,{},nullptr,true);check(good.txt.find("[Jany Novo]")!=std::string::npos,"eligible alternative still resolves");
 auto h=publish({b},files,{}, {},date,opt,570,{b},nullptr,true);check(h.txt.find("JANY")!=std::string::npos,"past historical line preserved");
 std::cout<<"MIDIA OMISSIONS OK\n";
}
