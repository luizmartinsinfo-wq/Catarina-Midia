    QJsonObject standard14()const{return QJsonDocument::fromJson(settings.value("padraoBlocos14").toByteArray()).object();}
    bool simple14()const{return standard14().value("enabled").toBool();}
    QString simpleSuspendKey14(QDate day,int m)const{return "padraoSuspenso14/"+iso(day)+"/"+QString::number(m);}
    QStringList managed14(const QJsonObject& o)const{QStringList r;for(auto v:o.value("managed").toArray())if(!v.toString().isEmpty()&&!r.contains(v.toString()))r<<v.toString();for(auto k:{"first","middle","last","signal","hour"}){auto v=o.value(k).toString();if(!v.isEmpty()&&!r.contains(v))r<<v;}return r;}
    bool matchesCode14(const std::string& t,QString code)const{return !code.isEmpty()&&(q(t).compare(code,Qt::CaseInsensitive)==0||groupCode(q(t)).compare(code,Qt::CaseInsensitive)==0);}
    bool isManaged14(const std::string& t,const QJsonObject& o)const{for(auto c:managed14(o))if(matchesCode14(t,c))return true;return false;}
    bool managedPin14(QDate day,int m,QString token)const{if(!simple14()||settings.value(suspendKey13(day,m)).toBool())return false;auto o=standard14();for(auto k:{"first","middle","last","signal","hour"})if(matchesCode14(u(token),o.value(k).toString()))return true;return false;}
    std::vector<std::string> arrange14(const std::vector<std::string>& source,const QJsonObject& o,bool timed)const{
      std::vector<std::string> out;for(auto& t:source)if(!isManaged14(t,o))out.push_back(t);
      auto append=[&](const char* key,std::vector<std::string>& dest){auto code=o.value(key).toString();if(!code.isEmpty())dest.push_back(u(code));};
      std::vector<std::string> first;append("first",first);if(timed){append("signal",first);append("hour",first);}
      auto middle=o.value("middle").toString();if(!middle.isEmpty())out.insert(out.begin()+int((out.size()+1)/2),u(middle));
      out.insert(out.begin(),first.begin(),first.end());append("last",out);return out;
    }
    RuleGeneration simpleRules14(QDate day,std::vector<Block> input,const QJsonObject& o){
      RuleGeneration r;r.blocks=std::move(input);if(day<QDate::currentDate())return r;
      int cutoff=day==QDate::currentDate()?minute(QTime::currentTime()):-1;int ordinal=0;bool holiday=settings.value("feriados/"+iso(day)).toString()=="vazio";if(holiday)return r;
      auto opt=options(day);for(auto code:managed14(o))if(opt.companies.contains(u(code))){r.issues<<"Código do padrão vinculado a anunciante: "+code+" • revise antes de aplicar";return r;}
      for(auto& b:r.blocks){int m=b.minuteOfDay;if(closed(day,m))continue;int n=ordinal++;if(m<=cutoff||settings.value(simpleSuspendKey14(day,m)).toBool())continue;
        auto before=maker::gradeTokens(b.codes);int frequency=o.value("frequency").toInt(1);bool timed=frequency==0||(frequency==1&&n%2==0)||(frequency==2&&n%2==1);
        auto after=arrange14(before,o,timed);
        // Legacy generated locks are not imported into the simple structure.
        // Manual commercial pins are checked separately, never silently moved.
        auto pins=pinList(day,m);bool safe=true;for(int i=0;i<int(before.size());++i)if(!isManaged14(before[i],o)&&(pins.contains(groupCode(q(before[i])))||pins.contains(q(before[i]).toUpper()))){if(i>=int(after.size())||!midia5::same(before[i],after[i]))safe=false;else r.fixed[m][i]=before[i];}
        if(!safe){r.issues<<q(mapa::hour(m))+" • posição manual protegida; revise este intervalo";continue;}
        b.codes=mapa::join(after);++r.applied;
        // Editor anchors only for manually pinned audio. Publication derives
        // structural protection at actual relative positions after all edits.
        for(int i=0;i<int(after.size());++i)if(isManaged14(after[i],o))r.tail[m][i]=after[i];
      }return r;
    }
    bool validSimple14(int idx,const std::vector<std::string>& after){
      if(idx<0||idx>=int(blocks.size()))return false;auto& b=blocks[idx];auto before=maker::gradeTokens(b.codes);auto o=standard14();
      if(settings.value(suspendKey13(currentDate,b.minuteOfDay)).toBool())return true;
      std::map<std::string,int> a,c;for(auto& t:before)if(isManaged14(t,o))++a[t];for(auto& t:after)if(isManaged14(t,o))++c[t];if(a!=c)return false;
      auto pins=pinList(currentDate,b.minuteOfDay);for(int j=0;j<int(before.size());++j)if(!isManaged14(before[j],o)&&(pins.contains(groupCode(q(before[j])))||pins.contains(q(before[j]).toUpper()))&&(j>=int(after.size())||!midia5::same(before[j],after[j])))return false;
      return true;
    }
    QStringList codeChoices14()const{QStringList list;for(auto c:commands)list<<q(c);for(auto c:names.keys())if(!list.contains(c))list<<c;list.sort(Qt::CaseInsensitive);return list;}
    void standardCenter14(QString selected={},QString selectedSlot={}){
      if(!catalogReady){warn("Aguarde a indexação do acervo.");return;}auto prior=standard14();QDialog d(this);d.setWindowTitle("Padrão dos blocos • todos os dias");d.resize(650,420);auto* l=new QVBoxLayout(&d);auto* note=new QLabel("Escolha o CÓDIGO do rodízio, não o arquivo. Vazio = não utilizar. O padrão vale para todos os horários da semana; só os intervalos futuros são atualizados.");note->setWordWrap(true);l->addWidget(note);
      auto* form=new QFormLayout;l->addLayout(form);QMap<QString,QComboBox*> fields;auto choices=codeChoices14();
      for(auto pair:QList<QPair<QString,QString>>{{"first","Primeiro • abertura"},{"signal","Sinal da hora (depois da abertura)"},{"hour","Hora Certa (junto do sinal)"},{"middle","Meio • vinheta interna"},{"last","Último • encerramento"}}){auto* c=new QComboBox;c->setEditable(true);c->addItem("");c->addItems(choices);c->setCurrentText(pair.first==selectedSlot?selected:prior.value(pair.first).toString());form->addRow(pair.second,c);fields[pair.first]=c;}
      auto* freq=new QComboBox;freq->addItems({"Todos os intervalos","Um sim, outro não (começa no primeiro)","Um não, outro sim"});freq->setCurrentIndex(qBound(0,prior.value("frequency").toInt(1),2));form->addRow("Sinal + Hora Certa",freq);
      auto* old=new QComboBox;old->setEditable(true);old->addItem("");old->addItems(choices);form->addRow("Retirar código antigo (opcional)",old);
      if(!prior.value("enabled").toBool()){auto* migration=new QLabel("Ao salvar, o modo simples substitui as regras avançadas na geração. Elas ficam guardadas, mas inativas. Os códigos antigos já inseridos só serão removidos se você os escolher acima ou em um dos campos.");migration->setWordWrap(true);l->addWidget(migration);}
      auto* preview=new QLabel;preview->setWordWrap(true);l->addWidget(preview);auto update=[&]{QStringList p;auto get=[&](QString k){return fields[k]->currentText().trimmed();};for(auto k:{"first","signal","hour"})if(!get(k).isEmpty())p<<get(k);p<<"COMERCIAIS";if(!get("middle").isEmpty())p<<get("middle")<<"COMERCIAIS";if(!get("last").isEmpty())p<<get("last");preview->setText("Exemplo: "+p.join("  →  "));};for(auto c:fields)connect(c,&QComboBox::currentTextChanged,&d,[&](QString){update();});update();
      auto* buttons=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);buttons->button(QDialogButtonBox::Save)->setText("Aplicar padrão");l->addWidget(buttons);connect(buttons,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&d,&QDialog::reject);if(d.exec()!=QDialog::Accepted)return;
      QJsonObject next{{"enabled",true},{"frequency",freq->currentIndex()}};QStringList seen,managed=managed14(prior);auto opt=options(currentDate);
      auto valid=[&](QString c){return choices.contains(c,Qt::CaseInsensitive)&&mapa::token(u(c))&&!opt.companies.contains(u(c));};
      for(auto i=fields.cbegin();i!=fields.cend();++i){auto c=i.value()->currentText().trimmed().toUpper();if(!c.isEmpty()){if(!valid(c)||seen.contains(c)){warn("Use códigos cadastrados, diferentes entre si e não vinculados a contratos comerciais: "+c);return;}seen<<c;if(!managed.contains(c))managed<<c;}next[i.key()]=c;}
      auto retire=old->currentText().trimmed().toUpper();if(!retire.isEmpty()){if(!mapa::token(u(retire))||opt.companies.contains(u(retire))||seen.contains(retire)){warn("O código a retirar deve existir, não ser comercial e não estar no novo padrão.");return;}if(!managed.contains(retire))managed<<retire;}
      QJsonArray history;for(auto c:managed)history.append(c);next["managed"]=history;
      auto trial=simpleRules14(currentDate,blocks,next);if(!trial.issues.isEmpty()){warn("Padrão não alterado:\n"+trial.issues.mid(0,15).join('\n'));return;}
      if(QMessageBox::question(this,"Salvar padrão semanal","Aplicar o padrão aos horários futuros de todas as datas? As regras anteriores ficam inativas, os comerciais e o passado são mantidos. Nenhum TXT será publicado agora.")!=QMessageBox::Yes)return;
      if(!saveDraft())return;autoPublish->setChecked(false);autoDates.clear();settings.setValue("padraoBlocos14",QJsonDocument(next).toJson(QJsonDocument::Compact));settings.sync();if(settings.status()!=QSettings::NoError){warn("Falha ao salvar padrão.");return;}blocks=std::move(trial.blocks);autoVersions.clear();changed();saveDraft();render();state->setText("Padrão semanal salvo • aplicado aos próximos intervalos • revise antes de publicar");
    }
    void quickStandard14(QListWidgetItem* item,QString slot){
      if(!item)return;auto c=item->data(Qt::UserRole).toString();if(c.isEmpty()||!mapa::token(u(c))){warn("Cadastre um código de rodízio para este áudio antes de usar no padrão.");return;}standardCenter14(c,slot);
    }
    void weeklyHours14(){
      QDialog d(this);d.setWindowTitle("Horários padrão da semana");d.resize(750,560);auto* l=new QVBoxLayout(&d);auto* note=new QLabel("Importe os horários ou use os 47 horários da Catarina e desmarque as exceções. As faixas sem comerciais já cadastradas continuam valendo. Rascunhos diários existentes não serão apagados.");note->setWordWrap(true);l->addWidget(note);auto* table=new QTableWidget(0,8);table->setHorizontalHeaderLabels({"Horário","Seg","Ter","Qua","Qui","Sex","Sáb","Dom"});table->horizontalHeader()->setSectionResizeMode(QHeaderView::Stretch);l->addWidget(table,1);
      std::map<int,unsigned> mask;std::array<QJsonObject,7> models;std::array<QMap<int,QJsonObject>,7> oldRows;for(int k=0;k<7;++k){auto day=QDate(2026,12,14).addDays(k);QFile f(modelPath(day));if(f.exists()){if(!f.open(QIODevice::ReadOnly)){warn("Modelo semanal indisponível.");return;}QJsonParseError e;auto doc=QJsonDocument::fromJson(f.readAll(),&e);if(e.error!=QJsonParseError::NoError||!doc.isObject()||!doc.object().value("blocks").isArray()){warn("Modelo semanal inválido; nenhuma alteração.");return;}models[k]=doc.object();for(auto v:models[k].value("blocks").toArray()){auto a=v.toObject();int m=a.value("minute").toInt(-1);if(m>=0&&m<1440){mask[m]|=1u<<k;oldRows[k][m]=a;}}}}
      auto fill=[&]{table->setRowCount(int(mask.size()));int r=0;for(auto [m,bits]:mask){auto* it=new QTableWidgetItem(q(mapa::hour(m)));it->setFlags(Qt::ItemIsEnabled|Qt::ItemIsSelectable);it->setData(Qt::UserRole,m);table->setItem(r,0,it);for(int k=0;k<7;++k){auto* ck=new QTableWidgetItem;ck->setFlags(Qt::ItemIsEnabled|Qt::ItemIsUserCheckable);ck->setCheckState(bits&(1u<<k)?Qt::Checked:Qt::Unchecked);table->setItem(r,k+1,ck);}++r;}};
      auto capture=[&]{mask.clear();for(int r=0;r<table->rowCount();++r){unsigned bits=0;for(int k=0;k<7;++k)if(table->item(r,k+1)->checkState()==Qt::Checked)bits|=1u<<k;mask[table->item(r,0)->data(Qt::UserRole).toInt()]=bits;}};
      auto* tools=new QHBoxLayout;l->addLayout(tools);button(tools,"Horários Catarina (47)",[&]{mask.clear();for(int m:{0,255,285,300,320,340,360,380,395,420,470,510,540,570,600,620,640,670,725,745,765,780,795,833,860,880,900,920,940,960,980,1000,1025,1030,1080,1095,1110,1125,1140,1155,1170,1185,1200,1215,1230,1340,1360})mask[m]=127;fill();});button(tools,"Importar horários TXT",[&]{auto path=QFileDialog::getOpenFileName(&d,"Horários padrão",QString(),"TXT (*.txt)");if(path.isEmpty())return;QFile f(path);if(!f.open(QIODevice::ReadOnly)){warn("Não foi possível ler o TXT.");return;}std::map<int,unsigned> next;for(auto line:QString::fromUtf8(f.readAll()).split('\n')){line=line.trimmed();if(line.isEmpty())continue;auto t=QTime::fromString(line,"HH:mm");if(!t.isValid()){warn("Horário inválido: "+line);return;}next[minute(t)]=127;}if(next.empty()){warn("TXT vazio.");return;}mask=std::move(next);fill();});
      button(tools,"Adicionar horário",[&]{bool ok=false;auto s=QInputDialog::getText(&d,"Novo horário","HH:mm",QLineEdit::Normal,"08:00",&ok);if(!ok)return;auto t=QTime::fromString(s,"HH:mm");if(!t.isValid()){warn("Horário inválido.");return;}capture();mask[minute(t)]=127;fill();});
      button(tools,"Marcar todos",[&]{for(int r=0;r<table->rowCount();++r)for(int k=1;k<=7;++k)table->item(r,k)->setCheckState(Qt::Checked);});
      auto* buttons=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);buttons->button(QDialogButtonBox::Save)->setText("Salvar semana");l->addWidget(buttons);connect(buttons,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&d,&QDialog::reject);fill();if(d.exec()!=QDialog::Accepted)return;capture();
      int excluded=0;for(int k=0;k<7;++k)for(auto i=oldRows[k].cbegin();i!=oldRows[k].cend();++i)if(!(mask[i.key()]&(1u<<k))&&!i.value().value("codes").toString().isEmpty())++excluded;
      if(QMessageBox::question(this,"Atualizar modelos",QString("Salvar os horários dos sete dias? %1 intervalo(s) preenchidos serão retirados dos modelos semanais. Rascunhos diários e MAPAs publicados ficam intactos.").arg(excluded))!=QMessageBox::Yes)return;
      if(!saveDraft())return;autoPublish->setChecked(false);autoDates.clear();QMap<QString,QByteArray> backups;QStringList absent;for(int k=0;k<7;++k){auto day=QDate(2026,12,14).addDays(k);auto path=modelPath(day);QFile f(path);if(f.exists()){if(!f.open(QIODevice::ReadOnly)){warn("Falha ao abrir modelo anterior.");return;}backups[path]=f.readAll();}else absent<<path;}
      for(int k=0;k<7;++k){auto day=QDate(2026,12,14).addDays(k);QJsonArray rows;for(auto [m,bits]:mask)if(bits&(1u<<k)){auto a=oldRows[k].value(m,QJsonObject{{"minute",m},{"codes",""},{"program",""},{"fixed",false}});rows.append(a);}auto obj=models[k];obj["source"]="HORÁRIOS SEMANAIS";obj["blocks"]=rows;if(!write(modelPath(day),QJsonDocument(obj).toJson())){for(auto i=backups.cbegin();i!=backups.cend();++i)write(i.key(),i.value());for(auto path:absent)QFile::remove(path);warn("Falha ao salvar semana; tente novamente.");return;}}
      autoVersions.clear();if(!QFileInfo::exists(draft(currentDate))){blocks.clear();loadDraft(currentDate);render();}state->setText("Sete modelos semanais salvos • rascunhos existentes preservados");
    }
