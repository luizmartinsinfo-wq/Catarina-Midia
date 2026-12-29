#include "midia21_quick.hpp"
#include "automacao/legacy_txt_plan.hpp"
#include "midia2.hpp"
#include <fstream>
#include <iostream>
void check(bool value,const char* why){if(!value)throw std::runtime_error(why);}
int main(){
 const std::string txt="\xEF\xBB\xBF# HEADER\r\n09:00 [Sejolar A], C025\r\n10:00 [Sejolar A], [Outra], APOIOSAIDA\r\n!11:00 [Sejolar A], [A #1, B], C025 # PROGRAMA: teste\r\n12:00 [Sejolar A longa], C0250\r\n13:00 C025\r\n";
 auto match=[](const std::string& s){auto t=mapa::upper(s);return t=="C025"||t=="[SEJOLAR A]";};
 auto changed=midia21::suspend(txt,540,match);
 check(changed.removed==4,"only future matches");
 check(changed.txt=="\xEF\xBB\xBF# HEADER\r\n09:00 [Sejolar A], C025\r\n10:00 [Outra], APOIOSAIDA\r\n!11:00 [A #1, B] # PROGRAMA: teste\r\n12:00 [Sejolar A longa], C0250\r\n","past, exact matches, comments, other ads, locks");
 auto unchanged=midia21::suspend(changed.txt,540,match);check(unchanged.removed==0&&unchanged.txt==changed.txt,"idempotent");
 check(midia21::suspend("!08:00 C025\n", -1,match).txt.starts_with("#"),"empty map valid");
 auto legacy=midia21::suspend(" 8:00! C025 C099\n", -1,match);check(legacy.txt==" 8:00! C099\n","legacy time and code syntax");
 auto spacing=midia21::suspend("08:00 ABRE APOIO CULTURAL 01, C025, [Outra]  ;  VHT\n",-1,match);check(spacing.txt=="08:00 ABRE APOIO CULTURAL 01, [Outra]  ;  VHT\n","legacy untouched expressions preserved");
 auto rejected=false;try{midia21::suspend("08:00 C025, \"A, B\"\n",-1,match);}catch(...){rejected=true;}check(rejected,"ambiguous quotes fail closed");
 mapa::Rule paused;paused.enabled=false;mapa::Rule enabled;mapa::Rule monday;monday.scheduled=true;monday.days=1;
 mapa::Moment tue{"2026-12-29",1,600};
 std::vector<mapa::Audio> declared{{"Sejolar A.mp3",paused,"C025"},{"Sejolar B.mp3",monday,"C025"}};
 check(midia21::intentionalOmission(declared,"C025","C025",tue),"both intentionally not airing");
 declared.push_back({"Missing.mp3",enabled,"C025"});
 check(!midia21::intentionalOmission(declared,"C025","C025",tue),"enabled missing declaration still due");
 check(midia21::intentionalOmission(declared,"[Sejolar A]","C025",tue),"direct disabled audio");
 check(!midia21::intentionalOmission(declared,"[Absent]","C025",tue),"unknown exact name not intentional");
 using B=catarina::txt::PlannedBlock;
 std::vector<B> blocks{{"","2026-12-29",600,"MAPA","C025, C026","","",false}};
 std::vector<mapa::Audio> files{{"Sejolar A.mp3",paused,"C025"},{"Sejolar B.mp3",enabled,"C025"},{"Outro.mp3",enabled,"C026"}};
 midia2::Options opt;midia2::Company company;company.name="Sejolar";company.enabled=false;opt.companies["C025"]=company;
 auto disabled=midia2::publish(blocks,files,{},{},"2026-12-29",opt);check(disabled.txt.find("[Outro]")!=std::string::npos&&disabled.txt.find("Sejolar")==std::string::npos,"company paused, other retained");
 opt.companies["C025"].enabled=true;
 auto active=midia2::publish(blocks,files,{},{},"2026-12-29",opt);check(active.txt.find("[Sejolar B]")!=std::string::npos&&active.txt.find("[Sejolar A]")==std::string::npos&&active.txt.find("[Outro]")!=std::string::npos,"reactivation preserves individual pause");
 std::cout<<"MIDIA QUICK OK\n";
}
