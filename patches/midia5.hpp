#pragma once
#include "commercial.hpp"
#include <stdexcept>
namespace midia5 {
using Slots=std::map<int,std::string>; // zero-based absolute slot
inline bool same(const std::string& a,const std::string& b){return mapa::upper(a)==mapa::upper(b);}
inline bool matches(const std::vector<std::string>& t,const Slots& fixedSlots){
 for(auto& [p,v]:fixedSlots)if(p<0||p>=int(t.size())||!same(t[p],v))return false;return true;
}
// Insert a contiguous sequence, preserving existing absolute anchors and the closing ID.
// Reapplying an identical rule is idempotent. Existing occurrences elsewhere are a conflict,
// never silently duplicated or removed.
inline std::vector<std::string> place(const std::vector<std::string>& input,Slots& anchors,int pos,const std::vector<std::string>& sequence,bool fixed){
 if(sequence.empty()||pos<0||pos>999||!matches(input,anchors))throw std::runtime_error("Posicao fixa invalida ou alterada");
 bool present=pos+int(sequence.size())<=int(input.size());
 if(present)for(int j=0;j<int(sequence.size());++j)if(!same(input[pos+j],sequence[j]))present=false;
 auto next=anchors;
 for(int j=0;j<int(sequence.size());++j){if(auto i=next.find(pos+j);i!=next.end()&&!same(i->second,sequence[j]))throw std::runtime_error("Conflito de posicoes FIXAS");}
 if(present){if(fixed)for(int j=0;j<int(sequence.size());++j)next[pos+j]=sequence[j];anchors=std::move(next);return input;}
 for(auto& t:sequence)for(auto& v:input)if(same(t,v))throw std::runtime_error("Item ja existe em outra posicao; ajuste manualmente");
 int n=int(input.size()+sequence.size());if(pos+int(sequence.size())>n)throw std::runtime_error("Bloco curto para a posicao pedida");
 bool close=!input.empty()&&same(input.back(),"APOIOSAIDA");
 if(close&&pos+int(sequence.size())>=n)throw std::runtime_error("Sequencia invadiria o encerramento");
 std::vector<std::string> out(n);for(auto& [p,v]:next)out.at(p)=v;
 if(close){if(next.contains(int(input.size())-1))throw std::runtime_error("Encerramento com posicao absoluta");out.back()=input.back();}
 for(int j=0;j<int(sequence.size());++j)out[pos+j]=sequence[j];
 int at=0;for(int i=0;i<int(input.size());++i){if(next.contains(i)||(close&&i==int(input.size())-1))continue;while(at<n&&!out[at].empty())++at;if(at==n)throw std::runtime_error("Sem espaco para itens existentes");out[at++]=input[i];}
 for(auto& v:out)if(v.empty())throw std::runtime_error("Posicao sem preenchimento");
 if(fixed)for(int j=0;j<int(sequence.size());++j)next[pos+j]=sequence[j];anchors=std::move(next);return out;
}
inline bool occurs(int mode,int ordinal,int hour,std::set<int>& seen,const std::set<int>& selected,int minute){
 switch(mode){case 0:return true;case 1:return ordinal%2==0;case 2:return ordinal%3==0;case 3:return seen.insert(hour).second;case 4:return seen.insert(hour/2).second;case 5:return selected.contains(minute);default:return false;}
}
}
