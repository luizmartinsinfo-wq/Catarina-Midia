#pragma once
#include "commercial.hpp"
namespace midia20 {
// File keys are canonicalized by the caller (relative path, case folded).
// A code belongs to the advertiser, not a particular audio. Multiple different
// file keys may use the same code to rotate within that advertiser.
struct Link { std::string file, code, company; };
enum class Error { none, invalidCode, reserved, duplicateFile, foreignFile, foreignCode };
struct Validation { Error error=Error::none; std::string company; };
inline Validation validate(const Link& proposed,const std::vector<Link>& pending,const std::vector<Link>& other,const std::set<std::string>& commands){
 if(!mapa::codeValid(proposed.code))return {Error::invalidCode,{}};
 auto code=mapa::upper(proposed.code);
 if(commands.contains(code))return {Error::reserved,{}};
 for(auto& x:pending)if(x.file==proposed.file)return {Error::duplicateFile,{}};
 for(auto& x:other)if(x.file==proposed.file)return {Error::foreignFile,x.company};
 for(auto& x:other)if(mapa::upper(x.code)==code)return {Error::foreignCode,x.company};
 return {};
}
inline mapa::Rule unlink(mapa::Rule rule){rule.enabled=false;return rule;}
// An explicit new link reactivates a previously removed file. Existing linked
// files retain deliberate enable/disable and scheduling choices.
inline mapa::Rule link(mapa::Rule rule,bool existing){if(!existing)rule.enabled=true;return rule;}
}
