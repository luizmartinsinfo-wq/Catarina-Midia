from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError("missing "+a[:160])
 return s.replace(a,b,1)
def edit(p,fn):
 f=root/p;s=f.read_text(encoding="utf-8");f.write_text(fn(s),encoding="utf-8")
def core(s):
 a=s.rfind('\n}')
 return s[:a]+r'''
// Preferred daytime is a scheduling preference, never a contract override.
inline int preferredTier18(int minute,int start,int end,bool fallback){
 if(minute>=start&&minute<end)return 0;
 return fallback?1:2;
}
inline int spacingScore18(int minute,int start,int end,int target,const std::vector<int>& existing){
 int gap=std::max(1,(end-start)/std::max(1,target));
 int score=std::min(minute-start+gap/2,end-minute+gap/2);
 for(int t:existing)score=std::min(score,std::abs(minute-t));
 return score;
}
'''+s[a:]
edit('src/midia2.hpp',core)
def ui(s):
 a=s.index('    void programAdvertiser(');b=s.index('    void advertiserCenter()',a)
 s=s[:a]+r'''    void programAdvertiser(int index){
      if(index<0||index>=advertisers.size())return;auto a=advertisers.at(index).toObject();QStringList codes;for(auto x:a.value("links").toArray()){auto c=x.toObject().value("code").toString();if(!codes.contains(c))codes<<c;}if(codes.isEmpty()){warn("Vincule os áudios primeiro.");return;}
      QDialog d(this);d.setWindowTitle("Programar "+a.value("name").toString()+" — "+currentDate.toString("dd/MM/yyyy"));d.resize(700,580);auto* l=new QVBoxLayout(&d);auto* form=new QFormLayout;l->addLayout(form);auto* code=new QComboBox;code->addItems(codes);form->addRow("Código",code);auto* target=new QSpinBox;target->setRange(1,999);auto metas=a.value("targets").toArray();target->setValue(qMax(1,metas.at(currentDate.dayOfWeek()-1).toInt(10)));form->addRow("Meta nesta data",target);
      auto* pref=new QComboBox;pref->addItems({"07:00 – 19:00 (padrão)","08:00 – 18:00","Toda a faixa contratada"});auto prefKey="distribuicao/preferencia/"+a.value("id").toString();pref->setCurrentIndex(qBound(0,settings.value(prefKey,0).toInt(),2));form->addRow("Priorizar horários",pref);
      auto* fallback=new QCheckBox("Usar outros horários permitidos somente se faltar espaço");auto fallbackKey="distribuicao/fora/"+a.value("id").toString();fallback->setChecked(settings.value(fallbackKey,true).toBool());l->addWidget(fallback);auto* reset=new QCheckBox("Redistribuir inserções já programadas deste código");l->addWidget(reset);
      auto* info=new QLabel("Espaçar durante o dia primeiro. Respeita contrato, concorrência, FIXOS e limite de tempo comercial. Não aumenta o limite automaticamente.");info->setWordWrap(true);l->addWidget(info);
      auto* list=new QListWidget;list->setSelectionMode(QAbstractItemView::ExtendedSelection);l->addWidget(list,1);for(auto& b:blocks){auto* it=new QListWidgetItem(q(mapa::hour(b.minuteOfDay))+" • "+QString::number(maker::gradeTokens(b.codes).size())+" itens"+(closed(currentDate,b.minuteOfDay)?" • bloqueado":""),list);if(closed(currentDate,b.minuteOfDay))it->setFlags(it->flags()&~Qt::ItemIsEnabled);}
      auto apply=[&](bool automatic){
        auto day=currentDate;auto trial=blocks;QString token=code->currentText();auto id=mapa::upper(u(groupCode(token)));auto opt=options(day);auto audio=catalog();int cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;
        auto co=opt.companies.find(id);int from=co==opt.companies.end()?0:co->second.from,to=co==opt.companies.end()?1440:co->second.to;
        int preferredStart=pref->currentIndex()==2?from:pref->currentIndex()==1?480:420,preferredEnd=pref->currentIndex()==2?to:pref->currentIndex()==1?1080:1140;
        auto identity=[&](const std::string& t){auto c=u(groupCode(q(t)));auto it=opt.companies.find(c);return co!=opt.companies.end()&&it!=opt.companies.end()?co->second.name==it->second.name:c==id;};
        auto countCode=[&](const std::vector<Block>& v){int n=0;for(auto& b:v)if(!closed(day,b.minuteOfDay))for(auto& t:maker::gradeTokens(b.codes))if(groupCode(q(t)).compare(token,Qt::CaseInsensitive)==0)++n;return n;};
        int originalCount=countCode(trial),removed=0;
        if(automatic&&reset->isChecked()){
          for(int i=0;i<int(trial.size());++i){auto& b=trial[i];int m=b.minuteOfDay;if(m<=cutoff||closed(day,m))continue;auto before=maker::gradeTokens(b.codes),after=before;after.erase(std::remove_if(after.begin(),after.end(),[&](auto& t){return groupCode(q(t)).compare(token,Qt::CaseInsensitive)==0&&!pinned(day,m,q(t));}),after.end());
            if(after==before)continue;if(simple14()&&!settings.value(simpleSuspendKey14(day,m)).toBool()){auto o=standard14();bool timed=false;for(auto& x:before)if(matchesCode14(x,o.value("signal").toString())||matchesCode14(x,o.value("hour").toString()))timed=true;after=arrange14(after,o,timed);}if(!validPositions(i,after))continue;removed+=int(before.size()-after.size());b.codes=mapa::join(after);}
        }
        int existing=countCode(trial),goal=qMax(target->value(),automatic&&reset->isChecked()?originalCount:0),need=qMax(0,goal-existing),added=0,inside=0,outside=0;QStringList rejected;QList<int> placed;std::set<int> attempted;
        if(automatic){
          // Existing placements of the same advertiser count toward spacing,
          // including other codes and the earlier part of today's schedule.
          std::vector<int> positions;for(auto& b:trial)if(!closed(day,b.minuteOfDay))for(auto& t:maker::gradeTokens(b.codes))if(identity(t)){positions.push_back(b.minuteOfDay);break;}
          std::vector<unsigned> randomRanks(trial.size());std::mt19937 rng(unsigned(day.toJulianDay())^unsigned(qHash(token)));for(auto& r:randomRanks)r=rng();
          QProgressDialog progress("Distribuindo "+token+"...","Cancelar",0,qMax(1,need),&d);progress.setWindowModality(Qt::WindowModal);progress.setMinimumDuration(300);progress.setAutoClose(false);progress.setAutoReset(false);
          while(added<need){
            std::vector<int> order;for(int i=0;i<int(trial.size());++i){int m=trial[i].minuteOfDay;if(attempted.contains(i)||m<=cutoff||m<from||m>=to||closed(day,m)||midia2::preferredTier18(m,preferredStart,preferredEnd,fallback->isChecked())==2)continue;order.push_back(i);}
            if(order.empty())break;
            std::map<int,midia2::BlockResult> detail;try{midia2::publish(trial,audio,gaps,commands,u(iso(day)),opt,-1,{},&detail);}catch(...){}
            auto score=[&](int i){int m=trial[i].minuteOfDay,tier=midia2::preferredTier18(m,preferredStart,preferredEnd,fallback->isChecked());int lo=tier==0?qMax(preferredStart,from):from,hi=tier==0?qMin(preferredEnd,to):to;int space=midia2::spacingScore18(m,lo,hi,goal,positions);int occupied=detail.contains(m)?detail.at(m).planned:0;return std::make_tuple(tier,-space,occupied,randomRanks[i]);};
            std::stable_sort(order.begin(),order.end(),[&](int x,int y){return score(x)<score(y);});
            bool found=false;for(int i:order){progress.setValue(added);if(progress.wasCanceled()){progress.close();return;}int m=trial[i].minuteOfDay;attempted.insert(i);QString why;if(candidate(i,token,trial,why)){++added;positions.push_back(m);placed<<m;if(mid ia2::preferredTier18(m,preferredStart,preferredEnd,true)==0)++inside;else ++outside;found=true;break;}rejected<<q(mapa::hour(m))+" — "+why;}
            if(!found)break;
          }
          progress.close();
        }else{for(auto* it:list->selectedItems()){int i=list->row(it);QString why;if(candidate(i,token,trial,why)){++added;placed<<trial[i].minuteOfDay;}else rejected<<q(mapa::hour(trial[i].minuteOfDay))+" — "+why;}}
        int total=countCode(trial);
        if(automatic&&reset->isChecked()&&total<originalCount){warn("Redistribuição cancelada: não foi possível preservar todas as inserções anteriores. Nenhum item foi removido.\n"+rejected.mid(0,10).join('\n'));return;}
        std::sort(placed.begin(),placed.end());QStringList times;for(int m:placed)times<<q(mapa::hour(m));QString summary=QString("%1 inserções nesta data • meta %2 • faltam %3.\n%4").arg(total).arg(goal).arg(qMax(0,goal-total)).arg(times.join(" • "));
        if(automatic)summary+=QString("\nNovas: %1 na faixa preferencial; %2 fora.").arg(inside).arg(outside);if(removed)summary+=QString("\n%1 inserções antigas redistribuídas.").arg(removed);
        if(total<goal)summary+="\n\nPendências:\n"+rejected.mid(0,12).join('\n');
        if(!added&&!removed){QMessageBox::information(&d,"Programação",summary);return;}
        if(QMessageBox::question(&d,"Conferir distribuição",summary+"\n\nAplicar ao rascunho? Nenhum MAPA será publicado agora.")!=QMessageBox::Yes)return;
        if(day!=currentDate||day<QDate::currentDate()||(day==QDate::currentDate()&&cutoff!=minute(QTime::currentTime()))){warn("Horário mudou durante a distribuição; tente novamente.");return;}
        autoPublish->setChecked(false);autoDates.clear();settings.setValue(prefKey,pref->currentIndex());settings.setValue(fallbackKey,fallback->isChecked());settings.sync();blocks=std::move(trial);changed();render();d.accept();
      };
      auto* row=new QHBoxLayout;l->addLayout(row);button(row,"Inserir nos selecionados",[&]{apply(false);});button(row,"Distribuir automaticamente",[&]{apply(true);});d.exec();
    }
'''+s[b:]
 return s.replace('mid ia2::','midia2::')
edit('src/midia2_ui.inc',ui)
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' {
 check(midia2::preferredTier18(420,420,1140,true)==0&&midia2::preferredTier18(1100,420,1140,true)==0,"07-19 preferred");
 check(midia2::preferredTier18(419,420,1140,true)==1&&midia2::preferredTier18(1140,420,1140,false)==2,"outside fallback only");
 check(midia2::spacingScore18(780,420,1140,10,{})>midia2::spacingScore18(420,420,1140,10,{}),"starts at spread center");
 check(midia2::spacingScore18(600,420,1140,10,{570,780})<midia2::spacingScore18(960,420,1140,10,{570,780}),"prefers space over cluster");
 }
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
edit('src/main.cpp',lambda s:s.replace('Catarina Mídia — 1.0.17 | homologação','Catarina Mídia — 1.0.18 | homologação').replace('CATARINA MÍDIA  1.0.17','CATARINA MÍDIA  1.0.18'))
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.17','VERSION 1.0.18'))
edit('LEIA_PRIMEIRO.txt',lambda s:s.replace('CATARINA MÍDIA 1.0.17 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.18 - HOMOLOGAÇÃO')+'\n1.0.18: distribuição por anunciante prioriza 07–19, com alternativa 08–18 ou faixa contratada. Espaçamento antes da ocupação comercial, horários externos somente como fallback permitido. Redistribuição opcional por código, preserva passado, FIXOS e inserções existentes. Revisão antes de aplicar; não publica automaticamente.\n')


# Compatibility experiment: only strip the outer delimiters of the two
# standard edge jingles, after normal validation, on future MAPA lines.
def export_edges(s):
 anchor='    ExportCheck verifyExport('
 helper=r'''    std::string exportEdgeNames18(const std::string& txt,int cutoff)const{
      if(!simple14())return txt;
      auto o=standard14();auto first=o.value("first").toString(),last=o.value("last").toString();
      std::string out;std::size_t start=0;
      while(start<txt.size()){
        auto end=txt.find('\n',start);if(end==std::string::npos)end=txt.size();
        auto original=txt.substr(start,end-start);auto line=original;bool cr=!line.empty()&&line.back()=='\r';if(cr)line.pop_back();
        size_t p=!line.empty()&&line[0]=='!'?1:0;
        if(line.size()>=p+6&&line[0]!='#'&&line[p+2]==':'&&line[p]>='0'&&line[p]<='9'&&line[p+1]>='0'&&line[p+1]<='9'&&line[p+3]>='0'&&line[p+3]<='9'&&line[p+4]>='0'&&line[p+4]<='9'){
          int m=std::stoi(line.substr(p,2))*60+std::stoi(line.substr(p+3,2));
          if(m>cutoff){
            auto raw=line.substr(p+6);auto mark=raw.find(" # PROGRAMA: ");std::string suffix;if(mark!=std::string::npos){suffix=raw.substr(mark);raw.resize(mark);}
            auto tokens=maker::gradeTokens(raw);bool changed=false;
            auto strip=[&](std::string& t,const QString& code){
              if(code.isEmpty()||!maker::bracketToken(t)||!matchesCode14(t,code))return;
              auto name=t.substr(1,t.size()-2);
              // Do not produce an ambiguous CSV field or a reserved command.
              if(name.empty()||name.find_first_of(",;|\"[]#\r\n")!=std::string::npos)return;
              t=std::move(name);changed=true;
            };
            if(!tokens.empty()){strip(tokens.front(),first);if(tokens.size()>1)strip(tokens.back(),last);}
            if(changed){line=line.substr(0,p+6);for(size_t i=0;i<tokens.size();++i){if(i)line+=", ";line+=tokens[i];}line+=suffix;original=line+(cr?"\r":"");}
          }
        }
        out+=original;if(end<txt.size())out+='\n';start=end+1;
      }
      return out;
    }
'''
 s=rep(s,anchor,helper+anchor)
 return rep(s,'auto bytes=q(result.txt).toUtf8();','auto bytes=q(exportEdgeNames18(result.txt,cutoff)).toUtf8();')
edit('src/main.cpp',export_edges)
edit('LEIA_PRIMEIRO.txt',lambda s:s+'\n1.0.18 (revisão compatibilidade): somente abertura/encerramento do padrão do MAPA são exportados por nome sem colchetes, em linha separada por vírgulas, após validação normal. Outros áudios e comandos, rodízio, limites e posições preservados. A compatibilidade de categoria depende da Automação instalada.\n')
