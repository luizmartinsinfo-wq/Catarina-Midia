from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(p, fn):
 f=root/p;s=f.read_text(encoding='utf-8');f.write_text(fn(s),encoding='utf-8')
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:150])
 return s.replace(a,b,1)
def core(s):
 at=s.rfind('\n}')
 if at<0:raise RuntimeError('namespace end')
 return s[:at]+r'''
// Insert a separator after each N commercials only when another commercial follows.
// Never shift existing absolute anchors. Repeated separators at their expected
// positions are intentional, and applying the same unchanged rule is idempotent.
template<class Commercial,class Sequence>
std::vector<std::string> separate(std::vector<std::string> t,Slots& anchors,int every,Commercial isCommercial,Sequence sequence,bool fixed){
 if(every<1||!matches(t,anchors))throw std::runtime_error("Regra de separacao invalida");
 auto next=anchors;int total=0;for(auto& v:t)if(isCommercial(v))++total;
 int count=0,ordinal=0;
 for(int i=0;i<int(t.size());++i){
  if(!isCommercial(t[i]))continue;
  if(++count%every||count==total)continue;
  auto seq=sequence(ordinal++);if(seq.empty())throw std::runtime_error("Separador vazio");
  for(auto& v:seq)if(isCommercial(v))throw std::runtime_error("Separador nao pode ser comercial");
  int pos=i+1;bool present=pos+int(seq.size())<=int(t.size());
  if(present)for(int j=0;j<int(seq.size());++j)if(!same(t[pos+j],seq[j]))present=false;
  if(!present){
   if(next.lower_bound(pos)!=next.end())throw std::runtime_error("Separador deslocaria uma posicao FIXA");
   t.insert(t.begin()+pos,seq.begin(),seq.end());
  }
  if(fixed)for(int j=0;j<int(seq.size());++j){auto it=next.find(pos+j);if(it!=next.end()&&!same(it->second,seq[j]))throw std::runtime_error("Conflito de separador FIXO");next[pos+j]=seq[j];}
  i+=int(seq.size());
 }
 if(!matches(t,next))throw std::runtime_error("Separador deslocaria uma posicao FIXA");
 anchors=std::move(next);return t;
}
'''+s[at:]
edit('src/midia5.hpp',core)
def ui(s):
 s=rep(s,'freq->addItems({"Todos os blocos","Um sim, outro não","A cada três blocos","Uma vez por hora","Uma vez a cada duas horas","Horários específicos"});','freq->addItems({"Todos os blocos","Um sim, outro não","A cada três blocos","Uma vez por hora","Uma vez a cada duas horas","Horários específicos","A cada N comerciais (vinheta interna)"});')
 s=rep(s,'form->addRow("Frequência",freq);','''form->addRow("Frequência",freq);auto* every=new QSpinBox;every->setRange(1,100);every->setValue(obj.value("every").toInt(4));form->addRow("A cada quantos comerciais",every);auto configure=[=]{bool separator=freq->currentIndex()==6;pos->setEnabled(!separator);every->setEnabled(separator);};connect(freq,&QComboBox::currentIndexChanged,&d,[=](int){configure();});configure();''')
 s=rep(s,'{"freq",freq->currentIndex()},{"from"','{"freq",freq->currentIndex()},{"every",every->value()},{"from"')
 # Split calculation from UI, reuse for each date without changing current calendar.
 a=s.index('    void generateIntervalRules(){');b=s.index('    void intervalRuleCenter(){',a)
 s=s[:a]+r'''    struct RuleGeneration {std::vector<Block> blocks;std::map<int,midia5::Slots> fixed;QStringList issues;int applied=0;};
    bool commercialForSeparator(const std::string& t)const{
      auto c=groupCode(q(t));if(c.size()==4&&c.startsWith("C")&&c[1].isDigit()&&c[2].isDigit()&&c[3].isDigit())return true;
      if(maker::bracketToken(t)){auto stem=q(t).mid(1,q(t).size()-2);for(auto f:cachedFiles)if(categoryOf(f).section('/',0,0).compare("COMERCIAIS",Qt::CaseInsensitive)==0&&QFileInfo(f).completeBaseName().compare(stem,Qt::CaseInsensitive)==0)return true;}
      return false;
    }
    RuleGeneration calculateRules(QDate day,std::vector<Block> input){
      RuleGeneration result;result.blocks=std::move(input);auto& trial=result.blocks;auto& allSlots=result.fixed;
      auto cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;bool holiday=!settings.value("feriados/"+iso(day)).toString().isEmpty();
      for(auto& b:trial){auto ts=maker::gradeTokens(b.codes);allSlots[b.minuteOfDay]=positions(day,b.minuteOfDay);for(int j=0;j<int(ts.size());++j)if(pinned(day,b.minuteOfDay,q(ts[j]))&&!midia5::same(ts[j],"APOIOSAIDA"))allSlots[b.minuteOfDay][j]=ts[j];}
      auto ruleset=loadIntervalRules();
      // Position rules first, internal separators second; conflicts never displace anchors.
      for(int pass=0;pass<2;++pass)for(auto v:ruleset){auto rule=v.toObject();int frequency=rule.value("freq").toInt();if((frequency==6)!=(pass==1))continue;
        if(!rule.value("enabled").toBool(true)||!(rule.value("days").toInt(127)&(1<<(day.dayOfWeek()-1)))||(holiday&&!rule.value("holiday").toBool()))continue;
        std::set<int> seen,selected,satisfied;for(auto h:rule.value("hours").toString().split(',')){auto t=QTime::fromString(h.trimmed(),"HH:mm");if(t.isValid())selected.insert(minute(t));}int ordinal=0;
        for(auto& b:trial){int m=b.minuteOfDay;if(closed(day,m)||m<rule.value("from").toInt(0)||m>rule.value("until").toInt(1439))continue;int n=ordinal++;if(m<=cutoff)continue;
          if(frequency!=6&&!midia5::occurs(frequency,n,m/60,seen,selected,m))continue;
          try{auto t=maker::gradeTokens(b.codes);auto& anchors=allSlots[m];std::vector<std::string> changedTokens;
            if(frequency==6)changedTokens=midia5::separate(t,anchors,rule.value("every").toInt(4),[this](auto& token){return commercialForSeparator(token);},[&](int k){return ruleSequence(rule,day,m,n*101+k);},rule.value("fixed").toBool(true));
            else changedTokens=midia5::place(t,anchors,rule.value("position").toInt(2)-1,ruleSequence(rule,day,m,n),rule.value("fixed").toBool(true));
            b.codes=mapa::join(changedTokens);if(frequency!=6||changedTokens!=t)++result.applied;satisfied.insert(m);
          }catch(const std::exception& e){result.issues<<rule.value("name").toString()+" • "+q(mapa::hour(m))+" — "+QString::fromUtf8(e.what());}
        }
        if(frequency==5)for(int m:selected)if(m>cutoff&&!satisfied.contains(m))result.issues<<rule.value("name").toString()+" • "+q(mapa::hour(m))+" — sem intervalo disponível";
      }
      if(result.issues.isEmpty())try{auto opt=options(day);for(auto& [m,anchors]:allSlots){if(m<=cutoff)continue;opt.positions[m]=anchors;for(auto& [i,t]:anchors)opt.pinned[m].insert(u(groupCode(q(t))));}midia2::publish(trial,catalog(),gaps,commands,u(iso(day)),opt,cutoff);}
      catch(const std::exception& e){result.issues<<QString::fromUtf8(e.what());}
      return result;
    }
    bool saveGenerated(QDate day,const RuleGeneration& result,QString origin){
      auto cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;
      auto file=draft(day);QFile old(file);bool existed=old.exists();QByteArray prior;if(existed){if(!old.open(QIODevice::ReadOnly))return false;prior=old.readAll();old.close();}
      QMap<QString,QVariant> priorPositions;for(auto& [m,anchors]:result.fixed)if(m>cutoff&&!anchors.empty()){auto key=positionKey(day,m);priorPositions[key]=settings.value(key);storePositions(day,m,anchors);}
      settings.sync();
      QJsonArray a;for(auto& b:result.blocks)a.append(QJsonObject{{"minute",b.minuteOfDay},{"codes",q(b.codes)},{"program",q(b.program)},{"fixed",b.hardStart}});
      bool ok=settings.status()==QSettings::NoError&&write(file,QJsonDocument(QJsonObject{{"date",iso(day)},{"source",origin},{"blocks",a}}).toJson());
      if(!ok){for(auto it=priorPositions.cbegin();it!=priorPositions.cend();++it){if(it.value().isValid())settings.setValue(it.key(),it.value());else settings.remove(it.key());}settings.sync();if(existed)write(file,prior);else if(QFileInfo::exists(file))QFile::remove(file);return false;}
      return true;
    }
    void generateIntervalRules(){
      if(!catalogReady){warn("Acervo indisponível.");return;}if(currentDate<QDate::currentDate()){warn("Selecione hoje ou uma data futura.");return;}
      if(loadIntervalRules().isEmpty()){warn("Cadastre uma regra primeiro.");return;}
      if(QMessageBox::question(this,"Gerar regras","Aplicar as regras à data "+currentDate.toString("dd/MM/yyyy")+"? Auto MAPA será desligado para revisão.")!=QMessageBox::Yes)return;
      autoPublish->setChecked(false);auto result=calculateRules(currentDate,blocks);
      if(!result.issues.isEmpty()){warn("Nenhuma alteração salva. Revise os conflitos:\n"+result.issues.mid(0,25).join('\n'));return;}
      if(!result.applied){warn("Nenhuma nova inserção necessária ou nenhum intervalo atende às regras.");return;}
      if(!saveGenerated(currentDate,result,sourceFile)){warn("Falha ao salvar rascunho e posições. Verifique a base antes de publicar.");return;}
      blocks=std::move(result.blocks);dirty=false;render();state->setText(QString("%1 aplicações • rascunho diário salvo").arg(result.applied));
    }
    void generatePeriod(){
      if(!catalogReady||loadIntervalRules().isEmpty()){warn("Verifique o acervo e cadastre as regras.");return;}
      QDialog d(this);d.setWindowTitle("Gerar regras por período");auto* form=new QFormLayout(&d);auto first=qMax(currentDate,QDate::currentDate());auto* start=new QDateEdit(first);auto* end=new QDateEdit(first.addDays(6));for(auto* dateEdit:{start,end}){dateEdit->setCalendarPopup(true);dateEdit->setDisplayFormat("dd/MM/yyyy");dateEdit->setMinimumDate(QDate::currentDate());}
      form->addRow("De",start);form->addRow("Até",end);auto* skip=new QCheckBox("Preservar rascunhos diários já existentes");skip->setChecked(true);form->addRow(skip);auto* label=new QLabel("Usa o modelo semanal de cada dia quando não existir rascunho. Feriados vazios não recebem intervalos. Limite: 31 dias por operação. Auto MAPA será desligado.");label->setWordWrap(true);form->addRow(label);
      auto* box=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);form->addRow(box);connect(box,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(box,&QDialogButtonBox::rejected,&d,&QDialog::reject);
      if(d.exec()!=QDialog::Accepted)return;int days=start->date().daysTo(end->date())+1;if(days<1||days>31){warn("Selecione um período de 1 a 31 dias.");return;}
      autoPublish->setChecked(false);if(!saveDraft())return;std::map<QDate,RuleGeneration> staged;QStringList issues;int ignored=0;
      for(int offset=0;offset<days;++offset){auto day=start->date().addDays(offset);bool daily=QFileInfo::exists(draft(day));if((skip->isChecked()&&daily)||(!daily&&!QFileInfo::exists(modelPath(day)))||settings.value("feriados/"+iso(day)).toString()=="vazio"){++ignored;continue;}auto b=readSavedDay(day);if(b.empty()){++ignored;continue;}auto result=calculateRules(day,std::move(b));for(auto issue:result.issues)issues<<day.toString("dd/MM/yyyy")+" • "+issue;if(result.issues.isEmpty()&&result.applied)staged.emplace(day,std::move(result));else if(result.issues.isEmpty())++ignored;}
      if(!issues.isEmpty()){warn("Nenhuma data nova gravada. Conflitos:\n"+issues.mid(0,30).join('\n'));return;}
      if(staged.empty()){warn("Nenhuma data nova precisa ser gerada.");return;}
      if(QMessageBox::question(this,"Confirmar geração",QString("%1 datas serão gravadas. %2 datas preservadas ou sem alterações. Publicação automática permanece desligada.").arg(staged.size()).arg(ignored))!=QMessageBox::Yes)return;
      int saved=0;for(auto& [day,result]:staged){if(!saveGenerated(day,result,"GERADOR • "+day.toString("dd/MM/yyyy"))){warn(QString("Gravação interrompida em %1. %2 datas anteriores foram salvas; confira a base antes de publicar.").arg(day.toString("dd/MM/yyyy")).arg(saved));break;}++saved;if(day==currentDate){blocks=result.blocks;sourceFile="GERADOR • "+day.toString("dd/MM/yyyy");dirty=false;}}
      render();state->setText(QString("%1 datas geradas • %2 preservadas • Auto MAPA desligado").arg(saved).arg(ignored));
    }
'''+s[b:]
 s=rep(s,'button(row,"Aplicar à data",[&]{d.accept();generateIntervalRules();});','button(row,"Aplicar à data",[&]{d.accept();generateIntervalRules();});button(row,"Gerar período",[&]{d.accept();generatePeriod();});')
 return s
edit('src/midia5_ui.inc',ui)
def main(s):
 s=rep(s,'menuAction(smart,"Gerar regras nesta data",[this]{generateIntervalRules();});','menuAction(smart,"Gerar regras nesta data",[this]{generateIntervalRules();});menuAction(smart,"Gerar regras por período",[this]{generatePeriod();});')
 s=s.replace('Catarina Mídia — 1.0.5 | homologação','Catarina Mídia — 1.0.6 | homologação').replace('CATARINA MÍDIA  1.0.5','CATARINA MÍDIA  1.0.6')
 return s
edit('src/main.cpp',main)
edit('CMakeLists.txt',lambda s:s.replace('VERSION 1.0.5','VERSION 1.0.6'))
def tests(s):
 return rep(s,' std::cout<<"MIDIA RULES OK\\n";',r''' midia5::Slots separatorAnchors{{0,"APOIOCULT"}};
 std::vector<std::string> commercialList={"APOIOCULT","C001","C002","C003","C004","C005","APOIOSAIDA"};
 auto isCommercial=[](const std::string& t){return t.size()==4&&t[0]=='C';};
 auto vinheta=[](int){return std::vector<std::string>{"VINHETA"};};
 auto separated=midia5::separate(commercialList,separatorAnchors,2,isCommercial,vinheta,true);
 check(separated==std::vector<std::string>({"APOIOCULT","C001","C002","VINHETA","C003","C004","VINHETA","C005","APOIOSAIDA"}),"separator after N commercials");
 check(midia5::separate(separated,separatorAnchors,2,isCommercial,vinheta,true)==separated,"separator idempotence");
 midia5::Slots conflictAnchor{{5,"C005"}};bool separatorConflict=false;try{midia5::separate(commercialList,conflictAnchor,2,isCommercial,vinheta,true);}catch(...){separatorConflict=true;}check(separatorConflict,"separator cannot displace fixed position");
 std::cout<<"MIDIA RULES OK\n";''')
edit('tests/midia2_test.cpp',tests)
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.5 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.6 - HOMOLOGAÇÃO')
s+='\n1.0.6: regras por período de até 31 dias usando o modelo semanal ou rascunho existente; opção de preservar rascunhos, feriados sem comerciais respeitados. Desliga Auto MAPA para revisão; não publica automaticamente. Validação de todos os dias antes da gravação; uma falha de disco/rede durante a gravação pode deixar datas anteriores salvas e é informada. Frequência a cada N comerciais: considera códigos C000-C999 e arquivos por nome da pasta COMERCIAIS; insere antes do próximo comercial, sem vinheta extra no final. Preserva posições fixas e impede duplicação ao repetir regra inalterada. Mudanças de regra em MAPAs já gerados podem exigir revisão manual. Modelos semanais originais não são sobrescritos; regras têm seleção de dias. Homologue antes de usar no ar.\n'
p.write_text(s,encoding='utf-8')
