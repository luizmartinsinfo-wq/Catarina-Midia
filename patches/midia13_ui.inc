    bool libraryRefreshPending13=false;
    void finishDrag13(bool active){
      dragging=active;
      if(!active&&libraryRefreshPending13){libraryRefreshPending13=false;QTimer::singleShot(0,this,[this]{if(dragging){libraryRefreshPending13=true;return;}refreshLibrary();render();});}
    }
    // A closing sequence remains relative to the end, not an absolute index.
    int suffix13(QDate day,const std::vector<std::string>& t)const{
      int best=!t.empty()&&midia5::same(t.back(),"APOIOSAIDA")?1:0;
      for(auto v:loadIntervalRules()){auto a=v.toObject();if(!a.value("enabled").toBool(true)||a.value("positionMode").toString()!="last"||!(a.value("days").toInt(127)&(1<<(day.dayOfWeek()-1))))continue;auto seq=a.value("sequence").toArray();int n=int(seq.size());if(n<1||n>int(t.size()))continue;bool match=true;for(int j=0;j<n;++j)if(!matchPermanent(t[t.size()-n+j],u(seq[j].toString())))match=false;if(match)best=qMax(best,n);}
      return best;
    }
    bool keepSuffix13(QDate day,const std::vector<std::string>& before,const std::vector<std::string>& after)const{
      int n=suffix13(day,before);if(n>int(after.size()))return false;for(int j=0;j<n;++j)if(!midia5::same(before[before.size()-n+j],after[after.size()-n+j]))return false;return true;
    }
    bool tailPinned13(QDate day,int m,QString token)const{
      if(day!=currentDate)return false;for(auto& b:blocks)if(b.minuteOfDay==m){auto t=maker::gradeTokens(b.codes);int n=suffix13(day,t);for(int i=int(t.size())-n;i<int(t.size());++i)if(midia5::same(t[i],u(token)))return true;break;}return false;
    }
    midia5::Slots tailAnchors13(QDate day,const std::vector<std::string>& t)const{midia5::Slots out;int n=suffix13(day,t);for(int i=int(t.size())-n;i<int(t.size());++i)out[i]=t[i];return out;}
    int safeInsert13(int idx,const std::vector<std::string>& original,int desired,const std::string& token){
      int end=int(original.size())-suffix13(currentDate,original);int begin=!original.empty()&&midia5::same(original.front(),"APOIOCULT")?1:0;
      if(begin>end)return -1;desired=std::clamp(desired,begin,end);
      for(int distance=0;distance<=end-begin;++distance)for(int p:{desired+distance,desired-distance}){if(p<begin||p>end)continue;auto trial=original;trial.insert(trial.begin()+p,token);if(validPositions(idx,trial))return p;}return -1;
    }
    void programAudio13(QListWidgetItem* item,bool exact){
      if(!item)return;auto token=item->data(Qt::UserRole).toString();auto file=item->data(Qt::UserRole+1).toString();
      if(exact&&!file.isEmpty())try{token=q(midia::nameToken(u(QFileInfo(file).fileName())));}catch(...){warn("Nome de áudio não representável no MAPA.");return;}
      if(token.isEmpty())return;QJsonObject rule{{"name",QString("Programar • ")+token},{"position",1},{"freq",0},{"days",127},{"enabled",true},{"fixed",true},{"automatic",true},{"sequence",QJsonArray{token}}};
      if(!editIntervalRule(rule))return;auto arr=loadIntervalRules();bool duplicate=false;for(auto v:arr)if(v.toObject()==rule)duplicate=true;if(!duplicate)arr.append(rule);settings.setValue("regrasIntervalosV5",QJsonDocument(arr).toJson(QJsonDocument::Compact));settings.sync();autoPublish->setChecked(false);autoVersions.clear();refreshPermanentView();render();if(!permanentError.isEmpty())warn("Regra cadastrada. Revise a estrutura na Central de regras antes de gerar:\n"+permanentError);else{changed();state->setText("Regra cadastrada • revise o MAPA e publique quando desejar");}
    }
    struct CodeGoal13{QString code,label;int goal=0;};
    QList<CodeGoal13> goals13(){
      QMap<QString,QString> labels;QMap<QString,int> defaults;
      for(auto c:names.keys())if(!commands.contains(u(c)))labels[c]=names.value(c,c);
      for(auto v:advertisers){auto a=v.toObject();auto start=QDate::fromString(a.value("start").toString(),Qt::ISODate),end=QDate::fromString(a.value("end").toString(),Qt::ISODate);if(!a.value("enabled").toBool(true)||(start.isValid()&&currentDate<start)||(end.isValid()&&currentDate>end)||!(a.value("days").toInt(127)&(1<<(currentDate.dayOfWeek()-1))))continue;QStringList codes;for(auto x:a.value("links").toArray()){auto c=x.toObject().value("code").toString();if(!c.isEmpty()&&!codes.contains(c))codes<<c;}auto targets=a.value("targets").toArray();int goal=targets.size()>=7?targets.at(currentDate.dayOfWeek()-1).toInt():0;bool explicitGoal=false;for(auto c:codes)if(settings.contains("metas/"+QString::number(currentDate.dayOfWeek())+"/"+c))explicitGoal=true;for(auto c:codes)labels[c]=a.value("name").toString();if(!codes.isEmpty()&&!explicitGoal)defaults[codes.front()]=goal;}
      QList<CodeGoal13> out;for(auto it=labels.cbegin();it!=labels.cend();++it){auto c=it.key();int n=settings.value("metas/"+QString::number(currentDate.dayOfWeek())+"/"+c,defaults.value(c)).toInt();out.append({c,it.value(),qBound(0,n,999)});}return out;
    }
    void completeMap13(){
      if(!catalogReady||currentDate<QDate::currentDate()||blocks.empty()){warn("Selecione hoje ou uma data futura, cadastre os horários e aguarde o acervo.");return;}
      QDialog d(this);d.setWindowTitle("Gerar MAPA completo • "+currentDate.toString("dd/MM/yyyy"));d.resize(760,570);auto* l=new QVBoxLayout(&d);auto* note=new QLabel("Primeiro as regras de vinhetas, sinais e Hora Certa; depois a distribuição por código. As inserções existentes são preservadas. Metas são totais por dia da semana, não por bloco.");note->setWordWrap(true);l->addWidget(note);
      auto* rulesCheck=new QCheckBox("Aplicar regras dos intervalos (abertura, encerramento, TTS e vinhetas)");rulesCheck->setChecked(true);l->addWidget(rulesCheck);auto* rotateCheck=new QCheckBox("Rodízio de posições dos anunciantes (manter horários)");rotateCheck->setChecked(localSettings.value("rodizio/posicoes",true).toBool());l->addWidget(rotateCheck);
      auto* find=new QLineEdit;find->setPlaceholderText("Pesquisar código ou anunciante...");l->addWidget(find);auto goals=goals13();auto* table=new QTableWidget(goals.size(),3);table->setHorizontalHeaderLabels({"Código","Áudio / anunciante","Inserções por dia"});table->horizontalHeader()->setSectionResizeMode(1,QHeaderView::Stretch);table->setEditTriggers(QAbstractItemView::NoEditTriggers);l->addWidget(table,1);QList<QSpinBox*> spins;for(int i=0;i<goals.size();++i){auto g=goals[i];table->setItem(i,0,new QTableWidgetItem(g.code));table->setItem(i,1,new QTableWidgetItem(g.label));auto* n=new QSpinBox;n->setRange(0,999);n->setValue(g.goal);table->setCellWidget(i,2,n);spins<<n;}
      connect(find,&QLineEdit::textChanged,&d,[&](QString q){for(int i=0;i<goals.size();++i)table->setRowHidden(i,searchRank(normalized(goals[i].code+" "+goals[i].label),q)<0);});
      auto* buttons=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);buttons->button(QDialogButtonBox::Ok)->setText("Simular MAPA");l->addWidget(buttons);connect(buttons,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&d,&QDialog::reject);if(d.exec()!=QDialog::Accepted)return;for(int i=0;i<goals.size();++i)goals[i].goal=spins[i]->value();
      auto day=currentDate;auto original=blocks;auto audio=catalog();autoPublish->setChecked(false);periodBusy=true;
      struct Reset{bool& b;~Reset(){b=false;}} reset{periodBusy};
      RuleGeneration plan;plan.blocks=original;if(rulesCheck->isChecked())plan=calculateRules(day,original);else for(auto& block:original)plan.fixed[block.minuteOfDay]=positions(day,block.minuteOfDay);
      if(!plan.issues.isEmpty()){warn("Estrutura não gerada. Revise as regras:\n"+plan.issues.mid(0,25).join('\n'));return;}
      auto opt=options(day);opt.positions=plan.fixed;for(auto& [m,anchors]:plan.fixed)for(auto& [i,t]:anchors)opt.pinned[m].insert(u(groupCode(q(t))));
      auto cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;
      auto tokens=[&](const Block& b){return maker::gradeTokens(b.codes);};
      auto count=[&](QString code){int n=0;for(auto& b:plan.blocks)if(!closed(day,b.minuteOfDay))for(auto& t:tokens(b))if(groupCode(q(t))==code)++n;return n;};
      auto valid=[&](int i,const std::vector<std::string>& t){auto m=plan.blocks[i].minuteOfDay;return midia5::matches(t,plan.fixed[m])&&keepSuffix13(day,tokens(plan.blocks[i]),t);};
      struct Check{bool ok=false;int seconds=0;midia::Result result;QString error;};
      auto evaluate=[&](int i,const std::vector<std::string>& t)->Check{Check c;auto block=plan.blocks[i];int m=block.minuteOfDay;block.codes=mapa::join(t);auto localOpt=opt;localOpt.positions.clear();localOpt.positions[m]=plan.fixed[m];for(auto& [p,v]:tailAnchors13(day,t)){localOpt.positions[m][p]=v;localOpt.pinned[m].insert(u(groupCode(q(v))));}std::map<int,midia2::BlockResult> details;try{c.result=midia2::publish({block},audio,gaps,commands,u(iso(day)),localOpt,-1,{},&details);if(details.contains(m)){auto& x=details.at(m);c.seconds=x.planned;if(x.unknown&&localOpt.limits.contains(m)&&localOpt.limits.at(m).mode){c.error="Duração desconhecida";return c;}if(x.conflict){c.error="FIXO ou limite";return c;}if(localOpt.limits.contains(m)&&localOpt.limits.at(m).mode&&x.planned>localOpt.limits.at(m).seconds){c.error="Limite de duração";return c;}}c.ok=true;}catch(const std::exception& e){c.error=QString::fromUtf8(e.what());}return c;};
      std::vector<Check> cache(plan.blocks.size());for(int i=0;i<int(plan.blocks.size());++i)if(plan.blocks[i].minuteOfDay>cutoff&&!closed(day,plan.blocks[i].minuteOfDay))cache[i]=evaluate(i,tokens(plan.blocks[i]));
      QStringList pending;int added=0;std::map<std::string,int> expected;
      // Spread one insertion per code per round, starting with the largest deficit.
      std::stable_sort(goals.begin(),goals.end(),[&](auto a,auto b){return a.goal-count(a.code)>b.goal-count(b.code);});
      QProgressDialog progress("Distribuindo inserções...","Cancelar",0,qMax(1,int(goals.size())),this);progress.setWindowModality(Qt::WindowModal);progress.setMinimumDuration(0);progress.setAutoClose(false);progress.setAutoReset(false);
      for(int gi=0;gi<goals.size();++gi){auto g=goals[gi];progress.setValue(gi);progress.setLabelText("Distribuindo "+g.code+" • "+g.label);if(progress.wasCanceled()){progress.close();return;}if(g.goal<=0)continue;int need=qMax(0,g.goal-count(g.code));int placed=0;
        for(int k=0;k<need;++k){std::vector<int> order;for(int i=0;i<int(plan.blocks.size());++i)if(cache[i].ok)order.push_back(i);std::stable_sort(order.begin(),order.end(),[&](int a,int b){return cache[a].seconds<cache[b].seconds;});bool found=false;for(int i:order){auto before=tokens(plan.blocks[i]);if(std::any_of(before.begin(),before.end(),[&](auto& t){return groupCode(q(t))==g.code;})){auto co=opt.companies.find(u(g.code));if(co==opt.companies.end()||!co->second.repeat)continue;}
            int first=!before.empty()&&midia5::same(before.front(),"APOIOCULT")?1:0;int end=int(before.size())-suffix13(day,before);
            for(int p=end;p>=first;--p){auto next=before;next.insert(next.begin()+p,u(g.code));if(!valid(i,next))continue;auto c=evaluate(i,next);if(!c.ok||c.result.skipped>cache[i].result.skipped||c.result.insertions!=cache[i].result.insertions+1)continue;bool same=true;for(auto [code,n]:cache[i].result.counts)if(c.result.counts[code]<n)same=false;if(!same||c.result.counts[u(g.code)]!=cache[i].result.counts[u(g.code)]+1)continue;plan.blocks[i].codes=mapa::join(next);cache[i]=std::move(c);++placed;++added;found=true;break;}if(found)break;}if(!found)break;}
        if(placed<need)pending<<g.code+" • "+g.label+" — "+QString::number(need-placed)+" inserção(ões) sem espaço elegível";
      }
      progress.close();
      int rotated=rotateCheck->isChecked()?rotatePositions13(day,plan,previousDraft13(day),audio):0;
      // Validate full-day resolution, including the daily rotation and all fixed positions.
      try{auto finalOpt=opt;for(auto& block:plan.blocks){auto t=tokens(block);for(auto& [p,v]:tailAnchors13(day,t)){finalOpt.positions[block.minuteOfDay][p]=v;finalOpt.pinned[block.minuteOfDay].insert(u(groupCode(q(v))));}}
        auto result=midia2::publish(plan.blocks,audio,gaps,commands,u(iso(day)),finalOpt,cutoff);std::map<std::string,int> planned;
        for(auto& block:plan.blocks)if(block.minuteOfDay>cutoff&&!closed(day,block.minuteOfDay))for(auto& t:tokens(block))if(!commands.contains(mapa::upper(t)))++planned[u(groupCode(q(t)))];for(auto& [c,n]:planned)if(result.counts[c]<n)pending<<q(c)+" • "+QString::number(n-result.counts[c])+" inserção(ões) futuras não elegíveis na conferência final";if(result.skipped)pending<<QString::number(result.skipped)+" item(ns) não elegíveis na simulação de publicação; confira antes de publicar.";
      }catch(const std::exception& e){pending<<QString("Conferência final: ")+QString::fromUtf8(e.what());}
      QDialog review(this);review.setWindowTitle("Resultado da geração");review.resize(690,480);auto* rl=new QVBoxLayout(&review);auto* summary=new QLabel(QString("%1 regras aplicadas • %2 novas inserções • %3 pendências • %4 blocos em rodízio").arg(plan.applied).arg(added).arg(pending.size()).arg(rotated));rl->addWidget(summary);auto* report=new QPlainTextEdit(pending.isEmpty()?"Sem pendências identificadas. Revise e publique quando desejar.":pending.join('\n'));report->setReadOnly(true);rl->addWidget(report);auto* consent=new QCheckBox("Salvar rascunho mesmo com pendências (não publicar)");consent->setVisible(!pending.isEmpty());rl->addWidget(consent);auto* rb=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);rb->button(QDialogButtonBox::Save)->setText("Aplicar ao MAPA");rb->button(QDialogButtonBox::Save)->setEnabled(pending.isEmpty());rl->addWidget(rb);connect(consent,&QCheckBox::toggled,rb->button(QDialogButtonBox::Save),&QPushButton::setEnabled);connect(rb,&QDialogButtonBox::accepted,&review,&QDialog::accept);connect(rb,&QDialogButtonBox::rejected,&review,&QDialog::reject);if(review.exec()!=QDialog::Accepted)return;
      if(day<QDate::currentDate()||(day==QDate::currentDate()&&cutoff!=minute(QTime::currentTime()))){warn("O horário mudou durante a simulação. Gere novamente para preservar os blocos passados.");return;}
      if(!saveDraft()||!saveGenerated(day,plan,"GERAÇÃO COMPLETA • "+iso(day))){warn("Falha ao salvar o rascunho.");return;}localSettings.setValue("rodizio/posicoes",rotateCheck->isChecked());for(auto g:goals)settings.setValue("metas/"+QString::number(day.dayOfWeek())+"/"+g.code,g.goal);settings.sync();blocks=std::move(plan.blocks);sourceFile="GERAÇÃO COMPLETA • "+iso(day);dirty=false;autoVersions.clear();refreshPermanentView();render();state->setText(QString("%1 novas inserções • %2 pendências • rascunho salvo").arg(added).arg(pending.size()));
    }

    QString suspendKey13(QDate day,int m)const{return "regrasIntervalosSuspensas/"+iso(day)+"/"+QString::number(m);}
    void resumeRules13(){
      if(currentDate<QDate::currentDate()){warn("Selecione hoje ou data futura.");return;}
      auto day=currentDate;int cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;QList<int> times;for(auto& b:blocks)if(b.minuteOfDay>cutoff&&settings.value(suspendKey13(day,b.minuteOfDay)).toBool())times<<b.minuteOfDay;
      if(times.isEmpty()){warn("Não há regras suspensas nos intervalos futuros desta data.");return;}
      if(QMessageBox::question(this,"Reativar regras",QString("Reativar regras em %1 intervalos desta data? Revise o resultado antes de publicar.").arg(times.size()))!=QMessageBox::Yes)return;
      autoPublish->setChecked(false);for(int m:times)settings.remove(suspendKey13(day,m));settings.sync();autoVersions.clear();refreshPermanentView();changed();render();if(!permanentError.isEmpty())warn(permanentError);
    }
    void bulkEdit13(QString initial={}){
      if(currentDate<QDate::currentDate()||blocks.empty()){warn("Selecione hoje ou uma data futura com intervalos.");return;}
      auto day=currentDate;QDialog d(this);d.setWindowTitle("Editar itens em vários intervalos");d.resize(650,430);auto* f=new QFormLayout(&d);
      auto* note=new QLabel("Altera o rascunho da data selecionada. Os horários dos intervalos, o passado, os cadastros e os contratos são preservados.");note->setWordWrap(true);f->addRow(note);
      auto* op=new QComboBox;op->addItems({"Remover ocorrências","Substituir por outro código ou áudio","Mover para outra posição","Limpar todos os itens (manter horários)"});f->addRow("Operação",op);
      auto* match=new QComboBox;match->addItems({"Código (inclui arquivos vinculados)","Nome exato do áudio no MAPA","Posição numérica","Última posição"});f->addRow("Localizar por",match);
      auto* value=new QComboBox;value->setEditable(true);QStringList choices;for(auto& block:blocks)for(auto& t:maker::gradeTokens(block.codes)){auto a=q(t);if(!choices.contains(a))choices<<a;auto c=groupCode(a);if(!c.isEmpty()&&!choices.contains(c))choices<<c;}choices.sort(Qt::CaseInsensitive);value->addItems(choices);value->setCurrentText(initial);f->addRow("Código / nome",value);
      auto* position=new QSpinBox;position->setRange(1,999);f->addRow("Posição a localizar",position);
      auto* replacement=new QComboBox;replacement->setEditable(true);QStringList available;for(auto c:commands)available<<q(c);for(auto c:names.keys())if(!available.contains(c))available<<c;for(auto file:cachedFiles)try{auto t=q(midia::nameToken(u(QFileInfo(file).fileName())));if(!available.contains(t))available<<t;}catch(...){}available.sort(Qt::CaseInsensitive);replacement->addItems(available);replacement->setCurrentIndex(-1);f->addRow("Substituir por",replacement);
      auto* dest=new QSpinBox;dest->setRange(1,999);auto* last=new QCheckBox("Última posição");f->addRow("Nova posição",dest);f->addRow(last);
      auto* from=new QTimeEdit(QTime(0,0));auto* until=new QTimeEdit(QTime(23,59));for(auto* t:{from,until})t->setDisplayFormat("HH:mm");f->addRow("Intervalos a partir das",from);f->addRow("Até (inclusive)",until);
      auto* unlock=new QCheckBox("Liberar FIXOS e suspender as regras apenas nos intervalos alterados desta data");unlock->setToolTip("Use somente quando necessário. As regras continuam cadastradas e podem ser reativadas no menu MAPA.");f->addRow(unlock);
      auto* buttons=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);buttons->button(QDialogButtonBox::Ok)->setText("Simular");f->addRow(buttons);connect(buttons,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&d,&QDialog::reject);
      auto configure=[&]{int o=op->currentIndex(),m=match->currentIndex();match->setEnabled(o!=3);value->setEnabled(o!=3&&m<2);position->setEnabled(o!=3&&m==2);replacement->setEnabled(o==1);last->setEnabled(o==2);dest->setEnabled(o==2&&!last->isChecked());};connect(op,qOverload<int>(&QComboBox::currentIndexChanged),&d,[&](int){configure();});connect(match,qOverload<int>(&QComboBox::currentIndexChanged),&d,[&](int){configure();});connect(last,&QCheckBox::toggled,&d,[&](bool){configure();});configure();if(d.exec()!=QDialog::Accepted)return;
      int o=op->currentIndex(),m=match->currentIndex();QString needle=value->currentText().trimmed();auto repl=replacement->currentText().trimmed();if(o!=3&&m<2&&needle.isEmpty()){warn("Informe o código ou nome.");return;}if(from->time()>until->time()){warn("Faixa de horários inválida.");return;}
      if(o==1&&!available.contains(repl,Qt::CaseInsensitive)){warn("Escolha um código, comando ou áudio do acervo.");return;}if(o==1)for(auto t:available)if(t.compare(repl,Qt::CaseInsensitive)==0){repl=t;break;}
      autoPublish->setChecked(false);periodBusy=true;struct ResetBulk13{bool& flag;~ResetBulk13(){flag=false;}} reset{periodBusy};
      int cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;auto original=blocks;RuleGeneration trial;trial.blocks=original;QStringList report,issues;QList<int> affected;int changedItems=0;
      for(int i=0;i<int(original.size());++i){auto& b=original[i];int min=b.minuteOfDay;if(min<=cutoff||min<minute(from->time())||min>minute(until->time()))continue;auto before=maker::gradeTokens(b.codes),after=before;std::vector<int> hit;
        for(int j=0;j<int(before.size());++j){auto t=q(before[j]);bool yes=o==3||(m==0&&groupCode(t).compare(needle,Qt::CaseInsensitive)==0)||(m==1&&maker::bracketToken(before[j])&&(t.compare(needle,Qt::CaseInsensitive)==0||t.mid(1,t.size()-2).compare(needle,Qt::CaseInsensitive)==0))||(m==2&&j==position->value()-1)||(m==3&&j==int(before.size())-1);if(yes)hit.push_back(j);}
        if(hit.empty())continue;bool protectedHit=false;for(int j:hit)if(pinned(day,min,q(before[j])))protectedHit=true;
        if(o==0||o==3)for(auto j=hit.rbegin();j!=hit.rend();++j)after.erase(after.begin()+*j);
        else if(o==1)for(int j:hit)after[j]=u(repl);
        else{std::vector<std::string> moving;for(int j:hit)moving.push_back(before[j]);for(auto j=hit.rbegin();j!=hit.rend();++j)after.erase(after.begin()+*j);int p=last->isChecked()?int(after.size()):std::clamp(dest->value()-1,0,int(after.size()));after.insert(after.begin()+p,moving.begin(),moving.end());}
        if(after==before)continue;
        if(!unlock->isChecked()&&(protectedHit||!validPositions(i,after))){issues<<q(mapa::hour(min))+" • FIXO ou posição protegida; nenhuma alteração neste intervalo";continue;}
        trial.blocks[i].codes=mapa::join(after);affected<<min;changedItems+=int(hit.size());if(unlock->isChecked())trial.fixed[min]={};
        report<<q(mapa::hour(min))+" • "+QString::number(hit.size())+" item(ns)\n   Antes: "+q(mapa::join(before))+"\n   Depois: "+q(mapa::join(after));
      }
      if(affected.isEmpty()){warn("Nenhum intervalo alterado.\n"+issues.mid(0,20).join('\n'));return;}
      if(!unlock->isChecked()&&hasPermanent()){auto check=calculateRules(day,trial.blocks,true,false);if(!check.issues.isEmpty()){warn("As regras permanentes entram em conflito com a edição. Edite/suspenda a regra primeiro ou marque a liberação explícita.\n"+check.issues.mid(0,10).join('\n'));return;}for(auto& x:check.blocks)if(affected.contains(x.minuteOfDay)){auto it=std::find_if(trial.blocks.begin(),trial.blocks.end(),[&](auto& z){return z.minuteOfDay==x.minuteOfDay;});if(it!=trial.blocks.end()&&it->codes!=x.codes){warn("Uma regra permanente recolocaria ou moveria os itens. Edite a regra ou marque a suspensão dos intervalos alterados.");return;}}}
      QDialog review(this);review.setWindowTitle("Conferir edição em massa");review.resize(740,530);auto* l=new QVBoxLayout(&review);auto* summary=new QLabel(QString("%1 intervalos • %2 itens afetados • %3 intervalos protegidos não modificados").arg(affected.size()).arg(changedItems).arg(issues.size()));summary->setWordWrap(true);l->addWidget(summary);auto* text=new QPlainTextEdit(report.join("\n\n")+(issues.isEmpty()?QString():"\n\nNÃO ALTERADOS:\n"+issues.join('\n')));text->setReadOnly(true);l->addWidget(text);auto* accept=new QCheckBox(unlock->isChecked()?"Confirmo a alteração, a liberação dos FIXOS e a suspensão das regras nos intervalos listados.":"Confirmo a alteração dos itens listados. As metas contratadas não serão reduzidas.");l->addWidget(accept);auto* rb=new QDialogButtonBox(QDialogButtonBox::Apply|QDialogButtonBox::Cancel);rb->button(QDialogButtonBox::Apply)->setEnabled(false);l->addWidget(rb);connect(accept,&QCheckBox::toggled,rb->button(QDialogButtonBox::Apply),&QPushButton::setEnabled);connect(rb->button(QDialogButtonBox::Apply),&QPushButton::clicked,&review,&QDialog::accept);connect(rb,&QDialogButtonBox::rejected,&review,&QDialog::reject);if(review.exec()!=QDialog::Accepted)return;
      if(day!=currentDate||day<QDate::currentDate()||(day==QDate::currentDate()&&std::any_of(affected.begin(),affected.end(),[&](int t){return t<=minute(QTime::currentTime());}))){warn("O horário mudou. Simule novamente.");return;}
      if(!saveDraft()){warn("Não foi possível salvar o rascunho anterior.");return;}
      QMap<QString,QVariant> prior;auto set=[&](QString key,QVariant v){prior[key]=settings.value(key);settings.setValue(key,v);};
      if(unlock->isChecked())for(int min:affected){set(suspendKey13(day,min),true);set("fixos/data/"+iso(day)+"/"+QString::number(min),QStringList{});}
      if(!saveGenerated(day,trial,"EDIÇÃO EM MASSA • "+iso(day))){for(auto it=prior.cbegin();it!=prior.cend();++it){if(it.value().isValid())settings.setValue(it.key(),it.value());else settings.remove(it.key());}settings.sync();warn("Falha ao salvar. MAPA publicado não foi alterado.");return;}
      blocks=std::move(trial.blocks);sourceFile="EDIÇÃO EM MASSA • "+iso(day);dirty=false;autoVersions.clear();refreshPermanentView();render();state->setText(QString("%1 itens alterados • rascunho salvo; confira as metas e publique").arg(changedItems));
    }

    // Compare the same interval on consecutive calendar days, not the last
    // execution of this routine. A saved daily draft is never shuffled on open.
    int rotatePositions13(QDate day,RuleGeneration& plan,const std::vector<Block>& previous,const std::vector<mapa::Audio>& audio){
      if(day<QDate::currentDate())return 0;int changedBlocks=0;
      int cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;
      auto optionsBase=options(day);
      auto identity=[&](const std::string& t){auto code=u(groupCode(q(t)));auto it=optionsBase.companies.find(code);return it!=optionsBase.companies.end()&&!it->second.name.empty()?it->second.name:code;};
      for(auto& block:plan.blocks){
        int m=block.minuteOfDay;if(m<=cutoff||closed(day,m)||settings.value(suspendKey13(day,m)).toBool())continue;
        auto original=maker::gradeTokens(block.codes);
        auto anchors=plan.fixed.contains(m)?plan.fixed.at(m):rawPositions(day,m);
        auto tail=tailAnchors13(day,original);for(auto& [i,t]:tail)anchors[i]=t;
        auto local=optionsBase;local.positions.clear();local.positions[m]=anchors;for(auto& [i,t]:anchors)local.pinned[m].insert(u(groupCode(q(t))));
        auto pins=pinList(day,m);std::vector<int> free;std::vector<std::string> pool;
        for(int i=0;i<int(original.size());++i){auto& t=original[i];auto c=groupCode(q(t));if(anchors.contains(i)||midia2::protectedToken(t)||commands.contains(mapa::upper(t))||pins.contains(c)||pins.contains(q(t).toUpper()))continue;if(!commercialForSeparator(t)&&!local.companies.contains(u(c)))continue;free.push_back(i);pool.push_back(t);}
        if(free.size()<2)continue;
        auto prior=std::find_if(previous.begin(),previous.end(),[&](const auto& x){return x.minuteOfDay==m;});
        auto prev=prior==previous.end()?std::vector<std::string>{}:maker::gradeTokens(prior->codes);
        auto cost=[&](const std::vector<std::string>& t){int same=0;for(int i:free)if(i<int(prev.size())&&identity(t[i])==identity(prev[i]))++same;return same;};
        auto check=[&](const std::vector<std::string>& t,midia::Result& result)->bool{if(!midia5::matches(t,anchors))return false;auto candidate=block;candidate.codes=mapa::join(t);std::map<int,midia2::BlockResult> details;try{result=midia2::publish({candidate},audio,gaps,commands,u(iso(day)),local,-1,{},&details);if(details.contains(m)&&details.at(m).conflict)return false;return true;}catch(...){return false;}};
        midia::Result baseline;if(!check(original,baseline))continue;
        auto best=original;int bestCost=prev.empty()?int(free.size())+1:cost(original);
        // Sorting first makes the date seed deterministic across equivalent
        // input permutations. Try rotations and individual swaps for constraints.
        std::stable_sort(pool.begin(),pool.end(),[&](const auto& a,const auto& b){auto x=identity(a),y=identity(b);return x==y?a<b:x<y;});
        auto consider=[&](const std::vector<std::string>& t){int c=cost(t);if(c>=bestCost||t==best)return;midia::Result result;if(!check(t,result)||result.skipped!=baseline.skipped||result.insertions!=baseline.insertions||result.counts!=baseline.counts)return;best=t;bestCost=c;};
        int start=int((day.toJulianDay()+m)%pool.size());
        for(int k=0;k<int(pool.size());++k){auto t=original;int shift=(start+k)%int(pool.size());for(int j=0;j<int(free.size());++j)t[free[j]]=pool[(j+shift)%pool.size()];consider(t);if(bestCost==0)break;}
        if(bestCost>0&&!prev.empty()){int attempts=0;for(int a=0;a<int(free.size())&&attempts<100;++a)for(int b=a+1;b<int(free.size())&&attempts<100;++b){auto t=best;std::swap(t[free[a]],t[free[b]]);++attempts;consider(t);}}
        if(best!=original){block.codes=mapa::join(best);++changedBlocks;}
      }
      return changedBlocks;
    }
    std::vector<Block> previousDraft13(QDate day){auto prev=day.addDays(-1);return QFileInfo::exists(draft(prev))?readSavedDay(prev):std::vector<Block>{};}
