#include "midia2.hpp"
#include <iostream>
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
int main(){
 using namespace midia2;using B=catarina::txt::PlannedBlock;
 Options opt;opt.duration={{"APOIOCULT",5},{"APOIOSAIDA",5},{"[A]",60},{"[B]",60},{"[C]",45},{"[D]",40},{"[SPOT]",20}};
 std::vector<Entry> e={{"APOIOCULT",""},{"[A]","A"},{"[B]","B"},{"[C]","C"},{"[D]","D"},{"[SPOT]","SPOT"},{"APOIOSAIDA",""}};
 mapa::Moment m{"2026-12-09",2,510};
 opt.limits[510]={180,1};auto r=filter(e,opt,m);check(r.actual==175&&r.entries.back().keep&&!r.entries[4].keep&&!r.entries[5].keep,"rigid trim from end");
 opt.limits[510]={200,2};r=filter(e,opt,m);check(r.actual==215&&r.entries[4].keep&&!r.entries[5].keep,"flexible nearest");
 opt.limits.clear();Company a;a.name="a";a.segment="market";a.separation=2;Company b=a;b.name="b";opt.companies={{"A",a},{"B",b}};r=filter(e,opt,m);check(r.entries[1].keep&&!r.entries[2].keep,"competitors separated");
 b.segment="other";b.from=480;b.to=1080;opt.companies["B"]=b;r=filter(e,opt,{"2026-12-09",2,1078});check(!r.entries[2].keep,"actual end outside hours");
 opt.companies.clear();std::vector<mapa::Audio> audio={{"A.mp3",{},"A"},{"B.mp3",{},"B"},{"C.mp3",{},"C"},{"D.mp3",{},"D"},{"SPOT.mp3",{},"SPOT"}};
 std::vector<B> blocks={{"","2026-12-09",510,"MAPA","APOIOCULT, A, B, C, D, SPOT, MISSING, APOIOSAIDA","","",false}};
 opt.limits[510]={180,1};auto pub=midia2::publish(blocks,audio,{},{"APOIOCULT","APOIOSAIDA"},"2026-12-09",opt);check(pub.insertions==3&&pub.skipped==3&&pub.txt.find("APOIOSAIDA")!=std::string::npos&&pub.txt.find("[D]")==std::string::npos,"final TXT limit and absence");
 opt.duration.erase("APOIOSAIDA");bool failed=false;try{midia2::publish(blocks,audio,{},{"APOIOCULT","APOIOSAIDA"},"2026-12-09",opt);}catch(...){failed=true;}check(failed,"unknown protected duration suspends publication");
 std::cout<<"MIDIA RULES OK\n";
}
