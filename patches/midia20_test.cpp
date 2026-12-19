#include "midia20_links.hpp"
#include "publication.hpp"
#include <iostream>
static void check(bool b,const char* error){if(!b)throw std::runtime_error(error);}
int main(){
 using namespace midia20;
 std::vector<Link> pending{{"comerciais/a.mp3","C025","Sejolar"}},other{{"comerciais/x.mp3","C026","Outro"}};
 std::set<std::string> commands{"APOIOSAIDA"};
 check(validate({"comerciais/b.mp3","C025","Sejolar"},pending,other,commands).error==Error::none,"same advertiser, two audios");
 check(validate({"comerciais/a.mp3","C025","Sejolar"},pending,other,commands).error==Error::duplicateFile,"same file duplicate");
 check(validate({"comerciais/b.mp3","c026","Sejolar"},pending,other,commands).error==Error::foreignCode,"foreign code");
 check(validate({"comerciais/x.mp3","C025","Sejolar"},pending,other,commands).error==Error::foreignFile,"foreign file");
 check(validate({"comerciais/b.mp3","APOIOSAIDA","Sejolar"},pending,other,commands).error==Error::reserved,"reserved");
 check(validate({"comerciais/b.mp3","","Sejolar"},pending,other,commands).error==Error::invalidCode,"empty code");
 mapa::Rule old; old.scheduled=true;old.start="2026-12-01";old.end="2026-12-31";
 auto removed=unlink(old);check(!removed.enabled,"unlink stops rotation");
 check(link(removed,false).enabled&&link(removed,false).start==old.start,"relink resumes without losing dates");
 check(!link(removed,true).enabled,"unchanged disabled link remains disabled");
 using B=catarina::txt::PlannedBlock;
 std::vector<B> blocks{{"","2026-12-21",600,"MAPA","C025","","",false},{"","2026-12-21",660,"MAPA","C025","","",false}};
 auto rotated=midia::publish(blocks,{{"Sejolar A.mp3",old,"C025"},{"Sejolar B.mp3",old,"C025"}},{},commands,"2026-12-21");
 check(rotated.counts.at("C025")==2&&rotated.txt.find("[Sejolar A]")!=std::string::npos&&rotated.txt.find("[Sejolar B]")!=std::string::npos,"rotation maintains two slots");
 auto replaced=midia::publish(blocks,{{"Sejolar A.mp3",removed,"C025"},{"Sejolar B.mp3",link(old,false),"C025"}},{},commands,"2026-12-21");
 check(replaced.counts.at("C025")==2&&replaced.txt.find("[Sejolar A]")==std::string::npos&&replaced.txt.find("10:00 [Sejolar B]")!=std::string::npos&&replaced.txt.find("11:00 [Sejolar B]")!=std::string::npos,"replacement keeps all scheduled times");
 // File-specific rules affect publication, not the advertiser's code or hours.
 mapa::Rule weekly;weekly.scheduled=true;weekly.days=1u<<0;weekly.from=600;weekly.to=660;weekly.start="2026-12-21";weekly.end="2026-12-28";
 mapa::Rule always;always.enabled=false;
 std::vector<mapa::Audio> linked{{"Sejolar A.mp3",weekly,"C025"},{"Sejolar B.mp3",always,"C025"}};
 auto monday=midia::publish(blocks,linked,{},commands,"2026-12-21");
 check(monday.counts.at("C025")==1&&monday.txt.find("10:00 [Sejolar A]")!=std::string::npos&&monday.txt.find("11:00")==std::string::npos,"weekly audio honors day and hour, other audio disabled");
 auto tuesday=midia::publish(blocks,linked,{},commands,"2026-12-22");
 check(tuesday.insertions==0,"weekly audio does not air Tuesday");
 auto outside=midia::publish(blocks,linked,{},commands,"2027-01-04");
 check(outside.insertions==0,"date range respected");
 linked[1].rule.enabled=true;
 auto resumed=midia::publish(blocks,linked,{},commands,"2026-12-22");
 check(resumed.counts.at("C025")==2&&resumed.txt.find("[Sejolar A]")==std::string::npos&&resumed.txt.find("[Sejolar B]")!=std::string::npos,"reactivating linked audio preserves slots");
 linked[0].rule.exclusive=true;
 auto exclusive=midia::publish(blocks,linked,{},commands,"2026-12-21");
 check(exclusive.txt.find("10:00 [Sejolar A]")!=std::string::npos&&exclusive.txt.find("11:00 [Sejolar B]")!=std::string::npos,"exclusive only during allowed window");
 std::cout<<"MIDIA LINKS OK\n";
}
