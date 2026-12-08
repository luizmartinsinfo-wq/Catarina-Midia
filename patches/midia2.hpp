#pragma once
#include "publication.hpp"
namespace midia2 {
struct Company {
 std::string name,segment,competition,start,end; int from=0,to=1440; unsigned days=127; bool enabled=true,repeat=false; int separation=3;
};
struct Limit {int seconds=0; int mode=0;}; // 0 livre, 1 rigido, 2 flexivel
struct Options {
 std::map<std::string,Company> companies; // code -> company, same name identity within local registry
 std::map<std::string,int> duration; // upper token (brackets or command), seconds
 std::map<int,Limit> limits;
};
struct Entry {std::string token,code;int seconds=-1;bool protect=false,keep=true;std::string reason;};
struct BlockResult {std::vector<Entry> entries;int planned=0,actual=0,discarded=0;bool unknown=false,conflict=false;};
inline bool protectedToken(const std::string& t){return mapa::upper(t)=="APOIOCULT"||mapa::upper(t)=="APOIOSAIDA";}
inline std::string category(const Company& c){return c.competition.empty()?c.segment:c.competition;}
inline BlockResult filter(std::vector<Entry> entries,const Options& opt,const mapa::Moment& moment){
 BlockResult r; r.entries=std::move(entries);auto lim=opt.limits.contains(moment.minute)?opt.limits.at(moment.minute):Limit{};
 for(auto& e:r.entries){e.protect=protectedToken(e.token);auto it=opt.duration.find(mapa::upper(e.token));if(it!=opt.duration.end())e.seconds=it->second;if(e.seconds<0)r.unknown=true;else r.planned+=e.seconds;}
 // Validate at estimated playout time, and compare positions among retained commercial entries.
 int elapsed=0;bool uncertain=false;std::vector<std::pair<int,const Company*>> accepted;int position=0;
 for(auto& e:r.entries){
  if(auto it=opt.companies.find(e.code);it!=opt.companies.end()){
   const auto& c=it->second;int begin=moment.minute*60+elapsed;
   if(!c.enabled||(!c.start.empty()&&moment.date<c.start)||(!c.end.empty()&&moment.date>c.end)||!(c.days&(1u<<moment.weekday))||
      ((c.from!=0||c.to!=1440)&&(uncertain||e.seconds<0||begin<c.from*60||begin+e.seconds>c.to*60||begin>=c.to*60))){
    e.keep=false;e.reason="Fora da vigencia ou horario";
   }
   if(e.keep)for(auto [p,other]:accepted){bool same=c.name==other->name;bool rival=!category(c).empty()&&category(c)==category(*other);
    if((same&&!c.repeat)||(!same&&rival&&position-p-1<std::max(c.separation,other->separation))){e.keep=false;e.reason="Conflito de anunciante/segmento";break;}}
   if(e.keep){accepted.emplace_back(position,&c);++position;}
  }else if(!e.code.empty())++position;
  if(e.keep){if(e.seconds<0)uncertain=true;else elapsed+=e.seconds;}else ++r.discarded;
 }
 r.actual=elapsed;
 if(lim.mode&&lim.seconds>0){
  // Unknown command duration cannot be treated as zero. Require configuration before exporting.
  for(auto& e:r.entries)if(e.keep&&e.seconds<0){r.conflict=true;return r;}
  int protectedSeconds=0;for(auto& e:r.entries)if(e.keep&&e.protect)protectedSeconds+=e.seconds;
  if(lim.mode==1&&protectedSeconds>lim.seconds){r.conflict=true;return r;}
  while(r.actual>lim.seconds){
   auto it=std::find_if(r.entries.rbegin(),r.entries.rend(),[](auto& e){return e.keep&&!e.protect;});
   if(it==r.entries.rend())break;
   int next=r.actual-it->seconds;
   if(lim.mode==2&&std::abs(r.actual-lim.seconds)<std::abs(next-lim.seconds))break;
   it->keep=false;it->reason="Excesso de duracao";r.actual=next;++r.discarded;
  }
 }
 return r;
}
inline midia::Result publish(std::vector<catarina::txt::PlannedBlock> blocks,const std::vector<mapa::Audio>& files,const std::vector<midia::Gap>& gaps,const std::set<std::string>& commands,const std::string& date,const Options& opt,int cutoff=-1,const std::vector<catarina::txt::PlannedBlock>& old={},std::map<int,BlockResult>* details=nullptr){
 // Use original deterministic rotation and exclusivity engine once for the full date.
 auto resolved=midia::publish(blocks,files,gaps,commands,date,cutoff,old);
 midia::Result out;out.skipped=resolved.skipped;out.gaps=resolved.gaps;
 std::map<std::string,std::string> codes;
 for(auto& a:files){auto n=mapa::resolve(a.filename,a.assigned);try{codes[mapa::upper(midia::nameToken(a.filename))]=n?n.code:midia::nameToken(a.filename);}catch(...){}}
 // Parse only the resolved TXT, using the same token grammar. Keep historical lines unchanged.
 std::istringstream input(resolved.txt);std::string line;
 while(std::getline(input,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();
  if(line.empty()||line[0]=='#')continue;
  bool fixed=line[0]=='!';size_t p=fixed?1:0;if(line.size()<p+6)continue;
  int minute=std::stoi(line.substr(p,2))*60+std::stoi(line.substr(p+3,2));
  if(minute<=cutoff){out.txt+=line+"\r\n";continue;}
  auto b=std::find_if(blocks.begin(),blocks.end(),[&](auto& x){return x.minuteOfDay==minute;});if(b==blocks.end())continue;
  auto raw=line.substr(p+6);auto marker=raw.find(" # PROGRAMA: ");if(marker!=std::string::npos)raw.resize(marker);
  std::vector<Entry> entries;for(auto& t:maker::gradeTokens(raw)){auto it=codes.find(mapa::upper(t));entries.push_back({t,it==codes.end()?std::string{}:it->second});}
  auto r=filter(std::move(entries),opt,{date,midia::weekday(date),minute});
  if(details)(*details)[minute]=r;
  if(r.conflict)throw std::runtime_error("Bloco "+mapa::hour(minute)+": duracao desconhecida ou itens protegidos acima do limite");
  std::vector<std::string> keep;for(auto& e:r.entries){if(!e.keep){++out.skipped;continue;}keep.push_back(e.token);if(!e.code.empty()){++out.insertions;++out.counts[e.code];}}
  if(!keep.empty())out.txt+=midia::line(*b,mapa::join(keep));
 }
 if(out.txt.empty())out.txt="# CATARINA MIDIA - DIA SEM INTERVALOS COMERCIAIS\r\n";
 return out;
}
}
