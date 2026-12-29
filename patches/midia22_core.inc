// Snapshot of declared metadata. Unavailable declarations may prove an
// intentional pause, but are never passed to the resolver as available files.
inline std::vector<mapa::Audio> declarations22(const std::vector<mapa::Audio>& present,const std::vector<mapa::Audio>& declared){
 auto result=present;
 for(const auto& a:declared)if(std::none_of(present.begin(),present.end(),[&](const auto& b){return mapa::upper(a.filename)==mapa::upper(b.filename)&&mapa::resolve(a.filename,a.assigned).code==mapa::resolve(b.filename,b.assigned).code;})&&std::none_of(result.begin(),result.end(),[&](const auto& b){return mapa::upper(a.filename)==mapa::upper(b.filename)&&mapa::resolve(a.filename,a.assigned).code==mapa::resolve(b.filename,b.assigned).code;}))result.push_back(a);
 return result;
}
inline std::string tokenCode22(const std::string& t,const std::vector<mapa::Audio>& declared){
 if(!maker::bracketToken(t))return mapa::upper(t);
 std::string code;int count=0;for(const auto& a:declared)if(mapa::upper(midia::stem(a.filename))==mapa::upper(t.substr(1,t.size()-2))){++count;auto id=mapa::resolve(a.filename,a.assigned);if(id)code=id.code;}
 return count==1&&!code.empty()?code:mapa::upper(t);
}
inline bool companyEligible22(const Company& c,const mapa::Moment& m){
 return c.enabled&&(c.start.empty()||m.date>=c.start)&&(c.end.empty()||m.date<=c.end)&&(c.days&(1u<<m.weekday))&&m.minute>=c.from&&m.minute<c.to;
}
// A reason is returned ONLY for a known, deliberate omission. A missing
// enabled file, unknown token, ambiguous name or conflicting exclusive
// rule remains unresolved, and is reported by the normal validation.
inline std::string omission22(const std::string& token,const std::vector<mapa::Audio>& declared,const std::set<std::string>& commands,const Options& opt,const mapa::Moment& m){
 auto t=mapa::upper(token);if(commands.contains(t))return {};
 auto code=tokenCode22(token,declared);if(auto it=opt.companies.find(code);it!=opt.companies.end()){
   if(!it->second.enabled)return "ANUNCIANTE DESATIVADO";
   if(!companyEligible22(it->second,m))return "FORA DA VIGENCIA/HORARIO";
 }
 bool exact=maker::bracketToken(token);int matches=0,exclusive=0,eligible=0;const mapa::Audio* direct=nullptr;const mapa::Audio* exclusiveAudio=nullptr;bool hasGroup=false;
 for(const auto& a:declared){
   if(exact&&mapa::upper(midia::stem(a.filename))==mapa::upper(token.substr(1,token.size()-2))){++matches;direct=&a;}
   auto n=mapa::resolve(a.filename,a.assigned);if(!n||n.code!=code)continue;
   hasGroup=true;if(!mapa::valid(a.rule))return {};
   if(mapa::eligible(a.rule,m)){++eligible;if(a.rule.exclusive){++exclusive;exclusiveAudio=&a;}}
 }
 if(exclusive>1)return {};
 if(exact){
   if(matches!=1||!direct||!mapa::valid(direct->rule))return {};
   if(!direct->rule.enabled)return "AUDIO DESATIVADO";
   if(!mapa::eligible(direct->rule,m))return "FORA DA VIGENCIA/HORARIO";
   if(exclusive==1&&exclusiveAudio!=direct)return "OUTRO AUDIO EXCLUSIVO";
 }else if(hasGroup&&!eligible)return "AUDIOS DESATIVADOS OU FORA DA VIGENCIA";
 return {};
}
struct Effective22{std::vector<std::string> tokens;midia5::Slots anchors22;int omitted=0;};
inline Effective22 compact22(const std::vector<std::string>& tokens,const midia5::Slots& anchors22,const std::vector<mapa::Audio>& declared,const std::set<std::string>& commands,const Options& opt,const mapa::Moment& m){
 Effective22 result;for(int i=0;i<int(tokens.size());++i){
   if(!omission22(tokens[i],declared,commands,opt,m).empty()){++result.omitted;continue;}
   if(auto it=anchors22.find(i);it!=anchors22.end())result.anchors22[int(result.tokens.size())]=it->second;
   result.tokens.push_back(tokens[i]);
 }
 return result;
}
