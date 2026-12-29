#pragma once
#include "publication.hpp"
#include <functional>
#include <regex>
namespace midia21 {
struct PatchResult {std::string txt;int removed=0;};
inline std::size_t commentAt(const std::string& s){
 bool bracket=false,quote=false;
 for(std::size_t i=0;i<s.size();++i){char c=s[i];
  if(c=='"'&&!bracket){if(quote&&i+1<s.size()&&s[i+1]=='"'){++i;continue;}quote=!quote;}
  else if(!quote&&c=='[')bracket=true;else if(!quote&&c==']'&&(i==0||s[i-1]!='\\'))bracket=false;
  else if(c=='#'&&!bracket&&!quote)return i;
 }return std::string::npos;
}
struct Span {std::size_t begin,end;};
inline std::vector<Span> spans(const std::string& expr){
 std::vector<Span> out;std::size_t start=std::string::npos;bool bracket=false;
 auto push=[&](std::size_t end){if(start!=std::string::npos){out.push_back({start,end});start=std::string::npos;}};
 for(std::size_t i=0;i<expr.size();++i){unsigned char c=expr[i];
  if(c=='['&&!bracket){push(i);start=i;bracket=true;}
  else if(c==']'&&bracket){if(i==0||expr[i-1]!='\\'){bracket=false;push(i+1);}}
  else if(!bracket&&(std::isspace(c)||c==','||c==';'||c=='|'))push(i);
  else if(start==std::string::npos)start=i;
 }
 push(expr.size());return out;
}
inline std::string joinRemaining(const std::string& expr,const std::vector<Span>& all,const std::vector<std::size_t>& keep){
 std::string result;
 for(std::size_t n=0;n<keep.size();++n){auto i=keep[n];if(n){
   auto prev=keep[n-1];auto sep=expr.substr(all[prev].end,all[prev+1].begin-all[prev].end);
   if(i==prev+1)result+=sep;
   else{if(sep.empty())sep=expr.substr(all[i-1].end,all[i].begin-all[i-1].end);if(sep.empty())sep=", ";result+=sep;}
  }result+=expr.substr(all[i].begin,all[i].end-all[i].begin);
 }return result;
}
// Only rewrite future lines containing an exact target. Other lines and
// comments, including the current minute, retain their original bytes.
inline PatchResult suspend(const std::string& txt,int cutoff,const std::function<bool(const std::string&)>& matches){
 static const std::regex time(R"(^(\s*!?\d{1,2}:\d{2}!?)([ \t,;|:\-]+)(.*)$)");
 PatchResult out;std::size_t start=0;
 while(start<txt.size()){
  auto end=txt.find('\n',start);if(end==std::string::npos)end=txt.size();
  auto original=txt.substr(start,end-start),line=original;bool cr=!line.empty()&&line.back()=='\r';if(cr)line.pop_back();
  std::string bom;if(start==0&&line.starts_with("\xEF\xBB\xBF")){bom=line.substr(0,3);line.erase(0,3);}
  std::smatch m;bool keepLine=true,changed=false;
  if(std::regex_match(line,m,time)){
   auto hour=m[1].str();auto n=hour.find_first_of("0123456789");auto colon=hour.find(':',n);
   int h=std::stoi(hour.substr(n,colon-n)),min=std::stoi(hour.substr(colon+1,2));
   if(h<24&&min<60&&h*60+min>cutoff){
    auto raw=m[3].str();auto hash=commentAt(raw);auto expr=raw.substr(0,hash);
    auto tokens=spans(expr);std::vector<std::size_t> remain;
    for(std::size_t i=0;i<tokens.size();++i){auto t=expr.substr(tokens[i].begin,tokens[i].end-tokens[i].begin);if(matches(t)){++out.removed;changed=true;}else remain.push_back(i);}
    if(changed){
     // The application exports bracketed names and code tokens. Decline
     // ambiguous foreign quoted expressions instead of rewriting them.
     if(expr.find('"')!=std::string::npos)throw std::runtime_error("Expressao com aspas nao suportada na suspensao rapida");
     if(remain.empty())keepLine=false;
     else line=hour+m[2].str()+joinRemaining(expr,tokens,remain)+(hash==std::string::npos?"":" "+raw.substr(hash));
    }
   }
  }
  if(keepLine){out.txt+=changed?bom+line+(cr?"\r":""):original;if(end<txt.size())out.txt+='\n';}
  else if(!bom.empty())out.txt+=bom;
  start=end+1;
 }
 if(out.txt.empty()||out.txt=="\xEF\xBB\xBF")out.txt+="# CATARINA MIDIA - DIA SEM INTERVALOS COMERCIAIS\r\n";
 return out;
}
// Intentional silence is different from a missing file. Declarations include
// linked files even when offline: an enabled but missing file remains due.
inline bool intentionalOmission(const std::vector<mapa::Audio>& declared,const std::string& token,const std::string& code,const mapa::Moment& m){
 bool exact=maker::bracketToken(token);bool hasGroup=false,hasExact=false,exactEligible=false,groupEligible=false,exclusiveOther=false,exclusiveExact=false;
 for(auto& a:declared){auto n=mapa::resolve(a.filename,a.assigned);if(!n||n.code!=mapa::upper(code))continue;hasGroup=true;if(!mapa::valid(a.rule))return false;
  bool same=false;if(exact)try{same=mapa::upper(midia::nameToken(a.filename))==mapa::upper(token);}catch(...){}
  if(same)hasExact=true;if(!mapa::eligible(a.rule,m))continue;
  groupEligible=true;if(same)exactEligible=true;
  if(a.rule.exclusive){if(same)exclusiveExact=true;else exclusiveOther=true;}
 }
 if(exact)return hasExact&&(!exactEligible||(exclusiveOther&&!exclusiveExact));
 return hasGroup&&!groupEligible;
}
}
