from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(p,fn):
 f=root/p;s=f.read_text(encoding='utf-8');f.write_text(fn(s),encoding='utf-8')
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:160])
 return s.replace(a,b,1)
def core(s):
 at=s.rfind('\n}')
 return s[:at]+r'''
// Permanent position: relocate existing occurrences instead of duplicating them.
// A requested exact filename may replace its generic rotation code, but never
// a different explicitly named file. Other absolute anchors stay untouched.
template<class Match>
std::vector<std::string> permanent(const std::vector<std::string>& input,Slots& anchors,int pos,const std::vector<std::string>& sequence,Match match){
 if(sequence.empty()||pos<0||pos>999||!matches(input,anchors))throw std::runtime_error("Posicao FIXA anterior alterada");
 auto next=anchors;std::set<int> consumed;
 for(int j=0;j<int(sequence.size());++j){
  int p=pos+j;auto i=next.find(p);
  if(i!=next.end()&&!same(i->second,sequence[j]))throw std::runtime_error("Conflito entre posicoes FIXAS");
  for(int k=0;k<int(input.size());++k)if(k!=p&&next.contains(k)&&match(input[k],sequence[j]))throw std::runtime_error("Item FIXO ja reservado em outra posicao");
  if(p<int(input.size())&&!consumed.contains(p)&&match(input[p],sequence[j]))consumed.insert(p);
  else{
   int found=-1;for(int k=0;k<int(input.size());++k)if(!consumed.contains(k)&&!next.contains(k)&&match(input[k],sequence[j])){if(found>=0)throw std::runtime_error("Varias ocorrencias do audio; escolha a ocorrencia manualmente");found=k;}
   if(found>=0)consumed.insert(found);
  }
 }
 int n=int(input.size()+sequence.size()-consumed.size());
 if(pos+int(sequence.size())>n)throw std::runtime_error("Intervalo curto para a posicao FIXA");
 bool close=!input.empty()&&same(input.back(),"APOIOSAIDA");int closeIndex=int(input.size())-1;
 bool closingRequested=close&&consumed.contains(closeIndex);
 if(close&&!closingRequested&&pos+int(sequence.size())>=n)throw std::runtime_error("Posicao invadiria o encerramento");
 if(closingRequested&&(pos+int(sequence.size())!=n||!same(sequence.back(),"APOIOSAIDA")))throw std::runtime_error("APOIOSAIDA deve permanecer no final");
 std::vector<std::string> out(n);
 for(auto& [p,v]:next){if(p>=n)throw std::runtime_error("Posicao FIXA fora do intervalo");out[p]=v;}
 if(close&&!closingRequested){if(next.contains(closeIndex)&&closeIndex!=n-1)throw std::runtime_error("Encerramento com posicao absoluta");out.back()=input.back();}
 for(int j=0;j<int(sequence.size());++j){out[pos+j]=sequence[j];next[pos+j]=sequence[j];}
 int at=0;for(int i=0;i<int(input.size());++i){if(consumed.contains(i)||anchors.contains(i)||(close&&i==closeIndex))continue;while(at<n&&!out[at].empty())++at;if(at==n)throw std::runtime_error("Sem espaco para preservar todos os itens");out[at++]=input[i];}
 for(auto& v:out)if(v.empty())throw std::runtime_error("Posicao sem preenchimento");
 anchors=std::move(next);return out;
}
'''+s[at:]
edit('src/midia5.hpp',core)
# A direct reference must obey validity even for non-coded spots/vinhetas.
edit('src/publication.hpp',lambda s:rep(s,'if(n){groups[n.code].push_back(&f);direct[mapa::upper(stem(f.filename))]=&f;}','direct[mapa::upper(stem(f.filename))]=&f;if(n){groups[n.code].push_back(&f);}'))
def ui(s):
 s=rep(s,'midia5::Slots positions(QDate d,int m)const{','midia5::Slots rawPositions(QDate d,int m)const{')
 s=rep(s,'    void storePositions(QDate d,int m,','''    QDate permanentViewDate;
    std::map<int,midia5::Slots> permanentView;
    QString permanentError;
    midia5::Slots positions(QDate d,int m)const{auto out=rawPositions(d,m);if(d==permanentViewDate){auto it=permanentView.find(m);if(it!=permanentView.end())for(auto& [i,t]:it->second)out[i]=t;}return out;}
    bool hasPermanent()const{for(auto x:loadIntervalRules()){auto a=x.toObject();if(a.value("automatic").toBool()&&a.value("enabled").toBool(true))return true;}return false;}
    bool matchPermanent(const std::string& existing,const std::string& requested)const{return midia5::same(existing,requested)||(maker::bracketToken(requested)&&!maker::bracketToken(existing)&&!commands.contains(mapa::upper(existing))&&groupCode(q(requested))==groupCode(q(existing)));}
    void storePositions(QDate d,int m,''')
 s=rep(s,'form->addRow(enabled);','''form->addRow(enabled);auto* automatic=new QCheckBox("FIXO permanente: aplicar ao abrir e publicar cada data");automatic->setChecked(obj.value("automatic").toBool(false));form->addRow(automatic);''')
 s=rep(s,'form->addRow(fixed);','''form->addRow(fixed);auto syncFixed=[=]{if(automatic->isChecked())fixed->setChecked(true);fixed->setEnabled(!automatic->isChecked());};connect(automatic,&QCheckBox::toggled,&d,[=](bool){syncFixed();});syncFixed();''')
 s=rep(s,'bool valid=mask&&list->count()&&!name->text().trimmed().isEmpty()&&from->time()<=until->time();','bool valid=mask&&list->count()&&!name->text().trimmed().isEmpty()&&from->time()<=until->time()&&(!automatic->isChecked()||freq->currentIndex()!=6);')
 s=rep(s,'{"enabled",enabled->isChecked()},{"fixed"','{"enabled",enabled->isChecked()},{"automatic",automatic->isChecked()},{"fixed"')
 s=rep(s,'RuleGeneration calculateRules(QDate day,std::vector<Block> input){','RuleGeneration calculateRules(QDate day,std::vector<Block> input,bool permanentOnly=false){')
 s=rep(s,'allSlots[b.minuteOfDay]=positions(day,b.minuteOfDay);for(int j=0;j<int(ts.size());++j)if(pinned(day,b.minuteOfDay,q(ts[j]))&&!midia5::same(ts[j],"APOIOSAIDA"))','allSlots[b.minuteOfDay]=rawPositions(day,b.minuteOfDay);for(int j=0;j<int(ts.size());++j)if((midia2::protectedToken(ts[j])||pinList(day,b.minuteOfDay).contains(groupCode(q(ts[j])))||pinList(day,b.minuteOfDay).contains(q(ts[j]).toUpper()))&&!midia5::same(ts[j],"APOIOSAIDA"))')
 s=rep(s,'auto rule=v.toObject();int frequency=rule.value("freq").toInt();','auto rule=v.toObject();if(permanentOnly&&!rule.value("automatic").toBool())continue;int frequency=rule.value("freq").toInt();')
 s=rep(s,'for(auto& b:trial){int m=b.minuteOfDay;if(closed(day,m)||','''std::sort(trial.begin(),trial.end(),[](const Block& a,const Block& b){return a.minuteOfDay<b.minuteOfDay;});
        for(auto& b:trial){int m=b.minuteOfDay;if(closed(day,m)||''')
 s=rep(s,'int n=ordinal++;if(m<=cutoff)continue;\n          if(frequency!=6&&!midia5::occurs(frequency,n,m/60,seen,selected,m))continue;','''int n=ordinal++;
          if(m<=cutoff){if(frequency==3||frequency==4){auto ts=maker::gradeTokens(b.codes);try{auto seq=ruleSequence(rule,day,m,n);int p=rule.value("position").toInt(2)-1;bool present=p>=0&&p+int(seq.size())<=int(ts.size());if(present)for(int j=0;j<int(seq.size());++j)if(!matchPermanent(ts[p+j],seq[j]))present=false;if(present)seen.insert(frequency==3?m/60:m/120);}catch(...){} }continue;}
          if(frequency!=6&&!midia5::occurs(frequency,n,m/60,seen,selected,m))continue;''')
 s=rep(s,'else changedTokens=midia5::place(t,anchors,rule.value("position").toInt(2)-1,ruleSequence(rule,day,m,n),rule.value("fixed").toBool(true));','''else if(rule.value("automatic").toBool())changedTokens=midia5::permanent(t,anchors,rule.value("position").toInt(2)-1,ruleSequence(rule,day,m,n),[this](const auto& a,const auto& b){return matchPermanent(a,b);});
            else changedTokens=midia5::place(t,anchors,rule.value("position").toInt(2)-1,ruleSequence(rule,day,m,n),rule.value("fixed").toBool(true));''')
 # Specific-hour rule: when the template has no block, skip date rather than create one.
 s=rep(s,'if(frequency==5)for(int m:selected)','if(frequency==5&&!rule.value("automatic").toBool())for(int m:selected)')
 # Replace stale overlay validation with current result.
 s=rep(s,'auto opt=options(day);for(auto& [m,anchors]:allSlots)','auto opt=options(day);opt.positions.clear();for(auto& [m,anchors]:allSlots)')
 s=rep(s,'if(result.issues.isEmpty())try{','if(result.issues.isEmpty()&&(!permanentOnly||result.applied>0))try{')
 # Apply automatic rules in view and independently at publication time. No write just from navigation.
 s=rep(s,'    bool saveGenerated(QDate day,','''    void refreshPermanentView(){
      permanentViewDate=currentDate;permanentView.clear();permanentError.clear();
      if(!hasPermanent()||blocks.empty()||currentDate<QDate::currentDate()||!catalogReady)return;
      auto result=calculateRules(currentDate,blocks,true);
      if(!result.issues.isEmpty()){permanentError=result.issues.mid(0,8).join(" | ");if(autoPublish)autoPublish->setChecked(false);return;}
      if(result.applied){blocks=std::move(result.blocks);permanentView=std::move(result.fixed);}
    }
    midia::Result publishWithPermanent(QDate day,std::vector<Block> input,const std::vector<mapa::Audio>& audio,int cutoff,const std::vector<Block>& old){
      auto opt=options(day);
      if(hasPermanent()&&!input.empty()&&day>=QDate::currentDate()){
       auto result=calculateRules(day,input,true);
       if(!result.issues.isEmpty())throw std::runtime_error(u("FIXOS permanentes: "+result.issues.mid(0,8).join(" | ")));
       if(result.applied){input=std::move(result.blocks);opt.positions.clear();for(auto& [m,anchors]:result.fixed){if(anchors.empty())continue;opt.positions[m]=anchors;for(auto& [i,t]:anchors)opt.pinned[m].insert(u(groupCode(q(t))));}}
      }
      return midia2::publish(input,audio,gaps,commands,u(iso(day)),opt,cutoff,old);
    }
    void quickPermanent(int idx,int at,QString exact={}){
      QJsonArray seq;int position=1;int m=-1;
      if(idx>=0&&idx<int(blocks.size())&&at>=0){auto ts=maker::gradeTokens(blocks[idx].codes);if(at>=int(ts.size()))return;m=blocks[idx].minuteOfDay;position=at+1;bool ok=false;int count=QInputDialog::getInt(this,"Fixar posição permanente","Quantos itens consecutivos a partir do selecionado?",1,1,int(ts.size())-at,1,&ok);if(!ok)return;for(int j=0;j<count;++j)seq.append(q(ts[at+j]));}
      else if(!exact.isEmpty()){seq.append(exact);position=2;}
      else return;
      QJsonObject rule{{"name","FIXO • "+seq.at(0).toString()},{"position",position},{"freq",m<0?0:5},{"hours",m<0?QString():q(mapa::hour(m))},{"days",127},{"enabled",true},{"fixed",true},{"automatic",true},{"sequence",seq}};
      if(!editIntervalRule(rule))return;
      auto arr=loadIntervalRules();auto prior=arr;bool duplicate=false;for(auto v:arr)if(v.toObject()==rule)duplicate=true;if(!duplicate)arr.append(rule);
      auto oldBlocks=blocks;auto oldView=permanentView;auto oldDate=permanentViewDate;auto oldError=permanentError;autoPublish->setChecked(false);
      settings.setValue("regrasIntervalosV5",QJsonDocument(arr).toJson(QJsonDocument::Compact));settings.sync();
      refreshPermanentView();
      if(settings.status()!=QSettings::NoError||!permanentError.isEmpty()){auto why=permanentError;settings.setValue("regrasIntervalosV5",QJsonDocument(prior).toJson(QJsonDocument::Compact));settings.sync();blocks=std::move(oldBlocks);permanentView=std::move(oldView);permanentViewDate=oldDate;permanentError=oldError;warn("FIXO não cadastrado. Revise os conflitos: "+why);render();return;}
      render();state->setText("FIXO permanente cadastrado • revise e publique quando desejar");
    }
    void permanentFromLibrary(QListWidgetItem* item){
      if(!item)return;auto file=item->data(Qt::UserRole+1).toString();auto t=item->data(Qt::UserRole).toString();if(!file.isEmpty())try{t=q(midia::nameToken(u(QFileInfo(file).fileName())));}catch(...){warn("Nome de áudio não representável no MAPA.");return;}if(t.isEmpty())return;quickPermanent(-1,-1,t);
    }
    bool saveGenerated(QDate day,''')
 # Rule management includes automatic tag, and refreshes active view after edits. Don't silently save partial plan.
 s=rep(s,'(a.value("fixed").toBool()?" • FIXO":"")','(a.value("automatic").toBool()?" • PERMANENTE":a.value("fixed").toBool()?" • FIXO":"")')
 s=rep(s,'button(row,"Fechar",[&]{d.accept();});refresh();d.exec();}','button(row,"Fechar",[&]{d.accept();});refresh();d.exec();refreshPermanentView();render();}')
 return s
edit('src/midia5_ui.inc',ui)
def main(s):
 # Ensure automatic rules also operate on the original daily draft, not only weekly templates.
 s=rep(s,'if(!daily&&catalogReady)blocks=varied(blocks,d);return true;','if(!daily&&catalogReady&&!hasPermanent())blocks=varied(blocks,d);refreshPermanentView();return true;')
 s=rep(s,'return daily?result:varied(result,day);','return daily||hasPermanent()?result:varied(result,day);')
 s=rep(s,'auto result=midia2::publish(readSavedDay(day),audio,gaps,commands,u(iso(day)),options(day),cutoff,old);','auto result=publishWithPermanent(day,readSavedDay(day),audio,cutoff,old);')
 s=rep(s,'currentDate=d;blocks.clear();sourceFile.clear();','currentDate=d;permanentView.clear();permanentViewDate=d;permanentError.clear();blocks.clear();sourceFile.clear();')
 s=rep(s,'loadDraft(d);render();state->setText("MAPA local de "+d.toString("dd/MM/yyyy"));','loadDraft(d);render();state->setText(permanentError.isEmpty()?"MAPA local de "+d.toString("dd/MM/yyyy"):"FIXOS • "+permanentError);')
 s=rep(s,'blocks=std::move(r.blocks);sourceFile=f;','blocks=std::move(r.blocks);sourceFile=f;refreshPermanentView();')
 s=rep(s,'auto* tts=menu.addAction("Inserir Hora Certa TTS");','auto* permanent=menu.addAction("Fixar posição permanente...");permanent->setEnabled(at>=0);auto* tts=menu.addAction("Inserir Hora Certa TTS");')
 s=rep(s,'else if(a==pin){togglePin(i,item->data(Qt::UserRole).toString());}','else if(a==permanent){quickPermanent(i,at);}else if(a==pin){togglePin(i,item->data(Qt::UserRole).toString());}')
 s=rep(s,'if(!i||i->data(Qt::UserRole+1).toString().isEmpty())return;library->setCurrentItem(i);QMenu m;','if(!i||i->data(Qt::UserRole).toString().isEmpty())return;library->setCurrentItem(i);QMenu m;')
 s=rep(s,'auto* code=m.addAction("Editar código");auto* a=m.exec','auto* code=m.addAction("Editar código");auto* fixed=m.addAction("Fixar posição permanente...");bool file=!i->data(Qt::UserRole+1).toString().isEmpty();listen->setEnabled(file);rule->setEnabled(file);code->setEnabled(file);auto* a=m.exec')
 s=rep(s,'else if(a==code)editCode();});','else if(a==code)editCode();else if(a==fixed)permanentFromLibrary(i);});')
 # Do not let viewing an older template accidentally overwrite a daily map.
 s=rep(s,'if(pinned(currentDate,m,token))shown="🔒 "+shown;','if(pinned(currentDate,m,token))shown="🔒 "+shown;')
 s=s.replace('Catarina Mídia — 1.0.6 | homologação','Catarina Mídia — 1.0.7 | homologação').replace('CATARINA MÍDIA  1.0.6','CATARINA MÍDIA  1.0.7')
 return s
edit('src/main.cpp',main)
def ui2(s):
 # Include transient fixed positions in options even without stored daily keys.
 s=rep(s,'return o;\n    }','''if(day==permanentViewDate)for(auto& [m,anchors]:permanentView)if(!anchors.empty()){o.positions[m]=positions(day,m);for(auto& [i,t]:anchors)o.pinned[m].insert(u(groupCode(q(t))));}
      return o;
    }''')
 s=rep(s,'void refreshDays(){if(!originLabel)return;','void refreshDays(){if(!originLabel)return;originLabel->setToolTip(permanentError);')
 s=rep(s,'originLabel->setText(day+" • "+','originLabel->setText((permanentError.isEmpty()?QString():QString("⚠ FIXOS • "))+day+" • "+')
 s=rep(s,'blocks=std::move(special);sourceFile=source;settings.setValue("feriados/"+iso(currentDate),idx==0?"vazio":"modelo");','blocks=std::move(special);sourceFile=source;settings.setValue("feriados/"+iso(currentDate),idx==0?"vazio":"modelo");refreshPermanentView();')
 return s
edit('src/midia2_ui.inc',ui2)
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' auto eq=[](const std::string& a,const std::string& b){return midia5::same(a,b);};
 midia5::Slots permanentAnchors{{0,"APOIOCULT"}};
 auto rearranged=midia5::permanent({"APOIOCULT","C010","C011","SINAL","TTSHC","C030","APOIOSAIDA"},permanentAnchors,1,{"SINAL","TTSHC","C030"},eq);
 check(rearranged==std::vector<std::string>({"APOIOCULT","SINAL","TTSHC","C030","C010","C011","APOIOSAIDA"}),"relocate existing sponsored sequence without duplication");
 check(midia5::permanent(rearranged,permanentAnchors,1,{"SINAL","TTSHC","C030"},eq)==rearranged,"permanent idempotent");
 midia5::Slots exactAnchors{{0,"APOIOCULT"}};
 auto exactMatch=[](const std::string& a,const std::string& b){return a==b||(a=="C030"&&b=="[C030 Ceprag Natal]");};
 auto exact=midia5::permanent({"APOIOCULT","C010","C030","APOIOSAIDA"},exactAnchors,1,{"[C030 Ceprag Natal]"},exactMatch);
 check(exact==std::vector<std::string>({"APOIOCULT","[C030 Ceprag Natal]","C010","APOIOSAIDA"}),"exact audio replaces rotation occurrence");
 bool clash=false;try{midia5::permanent(exact,exactAnchors,1,{"C099"},eq);}catch(...){clash=true;}check(clash,"permanent collision blocked");
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.6','VERSION 1.0.7'))
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.6 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.7 - HOMOLOGAÇÃO')
s+='\n1.0.7: botão direito no áudio ou TTS: Fixar posição permanente. No bloco, selecione o primeiro item e a quantidade de itens consecutivos; no acervo, escolha um arquivo específico (por nome) ou TTS. Configure posição, dias, horário específico/todos/alternados/por hora, e marque FIXO permanente. Regras permanentes são aplicadas ao abrir uma data e antes de publicar, sem alterar blocos passados. Se já existir a ocorrência, ela é realocada sem duplicação; conflitos suspendem a publicação. Com regras permanentes ativas o sorteio automático do modelo semanal fica desligado; use Variar sequência desta data para itens livres. Regras não criam intervalos inexistentes e respeitam feriados sem comerciais. Excluir uma regra não exclui áudios já salvos nos rascunhos; posições diárias anteriormente geradas podem precisar ser destravadas no cabeçalho. Auto MAPA desligado ao cadastrar FIXO. Testar no notebook antes de utilizar no ar.\n'
p.write_text(s,encoding='utf-8')
