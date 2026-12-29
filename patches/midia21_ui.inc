    // Central de anunciantes: quick changes act on the existing published days.
    struct Update21 {int examined=0,changed=0,removed=0;QStringList errors;};
    QString summary21(const Update21& result,bool pause)const{
      QString msg=pause?QString("%1 inserções retiradas • %2 MAPAs alterados de %3 conferidos").arg(result.removed).arg(result.changed).arg(result.examined):
         QString("%1 de %2 MAPAs atualizados").arg(result.changed).arg(result.examined);
      if(!result.errors.isEmpty())msg+=" • "+QString::number(result.errors.size())+" pendência(s)";
      if(!result.examined&&result.errors.isEmpty())msg="Nenhum MAPA diário publicado para hoje ou datas futuras";
      return msg;
    }
    std::vector<std::pair<QDate,QString>> publishedMaps21()const{
      QDir dir(destination);
      if(destination.isEmpty()||!dir.exists()||!QFileInfo(destination).isReadable())throw std::runtime_error("Destino MAPAS indisponivel; confira a pasta de rede.");
      std::vector<std::pair<QDate,QString>> result;std::set<QDate> seen;
      for(const auto& file:dir.entryInfoList(QDir::Files|QDir::NoDotAndDotDot|QDir::NoSymLinks,QDir::Name)){
        auto n=file.fileName();if(n.size()!=18||!n.startsWith("Mapa",Qt::CaseInsensitive)||!n.endsWith(".txt",Qt::CaseInsensitive))continue;
        auto day=QDate::fromString(n.mid(4,10),"dd-MM-yyyy");if(!day.isValid()||day.toString("dd-MM-yyyy")!=n.mid(4,10)||day<QDate::currentDate())continue;
        if(!seen.insert(day).second)throw std::runtime_error("Mais de um MAPA diario para "+u(iso(day)));
        result.emplace_back(day,file.absoluteFilePath());
      }
      std::sort(result.begin(),result.end(),[](const auto& a,const auto& b){return a.first<b.first;});return result;
    }
    QSet<QString> advertiserTokens21(int index)const{
      QSet<QString> codes,targets,otherCodes,otherNames;auto a=advertisers.at(index).toObject();
      auto fold=[](QString s){return s.trimmed().toCaseFolded();};
      auto nameKey=[&](QString file){return fold("["+QFileInfo(file).completeBaseName()+"]");};
      for(int i=0;i<advertisers.size();++i){
        if(i==index)continue;for(auto x:advertisers.at(i).toObject().value("links").toArray()){
          auto link=x.toObject();otherCodes.insert(fold(link.value("code").toString()));otherNames.insert(nameKey(link.value("file").toString()));
        }
      }
      auto addName=[&](QString file){
        auto exact=nameKey(file);if(otherNames.contains(exact))throw std::runtime_error("Nome de audio tambem vinculado a outro anunciante: "+u(file));
        targets.insert(exact);
      };
      for(auto x:a.value("links").toArray()){
        auto link=x.toObject();auto code=fold(link.value("code").toString());if(code.isEmpty()||commands.contains(u(code.toUpper()))||otherCodes.contains(code))throw std::runtime_error("Codigo invalido, reservado ou compartilhado com outro anunciante: "+u(code));
        codes.insert(code);targets.insert(code);addName(link.value("file").toString());
      }
      // Known retired file identities cover MAPAs generated before a link
      // was replaced. Never remove an identity reassigned to another company.
      for(auto x:a.value("formerLinks21").toArray()){
        auto file=x.toObject().value("file").toString();auto exact=nameKey(file);auto n=resolved(file);
        if(!otherNames.contains(exact)&&(!n||!otherCodes.contains(fold(q(n.code)))))targets.insert(exact);
      }
      // Include other files already registered under the same rotation code.
      // This also identifies names in published maps if the acervo is offline.
      auto prefix=portableSetting(sourceFolder).toCaseFolded()+"|";
      for(auto it=registered.cbegin();it!=registered.cend();++it)if(it.key().startsWith(prefix)&&codes.contains(fold(it.value())))addName(it.key().mid(prefix.size()));
      for(const auto& file:cachedFiles){auto n=resolved(file);if(n&&codes.contains(fold(q(n.code))))addName(file);}
      return targets;
    }
    Update21 suspendPublished21(const QSet<QString>& targets,QWidget* parent){
      Update21 result;if(targets.isEmpty()){result.errors<<"Não há códigos ou áudios vinculados neste cadastro para localizar os anúncios.";return result;}
      std::vector<std::pair<QDate,QString>> files;try{files=publishedMaps21();}catch(const std::exception& e){result.errors<<q(e.what());return result;}
      if(files.empty())return result;
      periodBusy=true;struct Guard{bool& busy;~Guard(){busy=false;}} guard{periodBusy};autoDates.clear();
      QProgressDialog progress("Retirando comerciais dos MAPAs publicados...",QString(),0,int(files.size()),parent);progress.setWindowModality(Qt::WindowModal);progress.setCancelButton(nullptr);progress.setMinimumDuration(600);progress.setAutoClose(false);
      auto matches=[&](const std::string& token){return targets.contains(q(token).trimmed().toCaseFolded());};
      for(const auto& [day,file]:files){
        progress.setLabelText("Conferindo "+day.toString("dd/MM/yyyy"));progress.setValue(result.examined);++result.examined;
        try{
          bool finished=false;
          for(int attempt=0;attempt<3&&!finished;++attempt){
            auto now=QDateTime::currentDateTime();if(day<now.date()){finished=true;break;}int cutoff=day==now.date()?minute(now.time()):-1;
            QFile f(file);if(!f.open(QIODevice::ReadOnly)||f.size()>1024*1024)throw std::runtime_error("MAPA indisponivel ou maior que 1 MB");auto before=f.readAll();f.close();
            if(f.error()!=QFileDevice::NoError)throw std::runtime_error("Falha ao ler MAPA");
            auto parsed=catarina::txt::readMapFile(path(file),u(iso(day)));if(!parsed.errors.empty())throw std::runtime_error(parsed.errors.front());
            int expected=0;for(auto& block:parsed.blocks)if(block.minuteOfDay>cutoff)for(auto& t:maker::gradeTokens(block.codes))if(matches(t))++expected;
            auto patched=midia21::suspend(std::string(before.constData(),size_t(before.size())),cutoff,matches);
            if(patched.removed!=expected)throw std::runtime_error("Formato de MAPA nao corresponde ao resultado do leitor; arquivo preservado");
            if(!patched.removed){finished=true;break;}
            auto bytes=QByteArray(patched.txt.data(),qsizetype(patched.txt.size()));
            backupPublication(day,before);
            if(!f.open(QIODevice::ReadOnly)||f.readAll()!=before)throw std::runtime_error("MAPA alterado por outro processo; tente novamente");f.close();
            auto after=QDateTime::currentDateTime();if(day<after.date()||(day==after.date()&&minute(after.time())!=cutoff))continue;
            if(!write(file,bytes))throw std::runtime_error("Falha na gravacao atomica; MAPA anterior preservado");
            ++result.changed;result.removed+=patched.removed;finished=true;
          }
          if(!finished)throw std::runtime_error("Horario mudou durante a publicacao; tente novamente");
        }catch(const std::exception& e){result.errors<<day.toString("dd/MM/yyyy")+" • "+q(e.what());}
      }
      progress.close();autoVersions.clear();return result;
    }
    Update21 republishPublished21(QWidget* parent){
      Update21 result;
      std::vector<std::pair<QDate,QString>> files;try{files=publishedMaps21();}catch(const std::exception& e){result.errors<<q(e.what());return result;}
      if(files.empty())return result;
      if(!ready||!catalogReady||!saveDraft()){result.errors<<"Acervo ou programação indisponível. Atualize o acervo e tente republicar.";return result;}
      periodBusy=true;struct Guard{bool& busy;~Guard(){busy=false;}} guard{periodBusy};autoDates.clear();
      QProgressDialog progress("Atualizando MAPAs publicados...","Cancelar",0,int(files.size()),parent);progress.setWindowModality(Qt::WindowModal);progress.setMinimumDuration(600);progress.setAutoClose(false);
      for(const auto& [day,file]:files){
        progress.setLabelText("Atualizando "+day.toString("dd/MM/yyyy"));progress.setValue(result.examined);
        if(progress.wasCanceled()){result.errors<<"Operação cancelada: datas restantes não foram atualizadas.";break;}
        ++result.examined;
        try{
          if(day<QDate::currentDate())continue;
          if(QFileInfo(file).fileName().compare("Mapa"+day.toString("dd-MM-yyyy")+".txt",Qt::CaseInsensitive)!=0)throw std::runtime_error("Nome de MAPA nao reconhecido");
          publishDay(day,destination,catalog(),false,false);++result.changed;
        }catch(const std::exception& e){result.errors<<day.toString("dd/MM/yyyy")+" • "+q(e.what());}
      }
      progress.close();autoVersions.clear();return result;
    }
    void reportUpdate21(QWidget* parent,QLabel* feedback,const Update21& result,bool pause){
      auto msg=summary21(result,pause);
      if(feedback)feedback->setText(msg);
      state->setText(msg);perfLog("CENTRAL "+msg);
      if(!result.errors.isEmpty())QMessageBox::warning(parent,"Atualização pendente",msg+"\n\n"+result.errors.mid(0,25).join('\n')+"\n\nO cadastro foi salvo. Confira as pendências e use Atualizar MAPAs. Arquivos não atualizados mantêm a programação anterior.");
    }
    void advertiserCenter(){
      QDialog d(this);d.setWindowTitle("Central de anunciantes");d.resize(1060,610);auto* l=new QVBoxLayout(&d);
      auto* searchBox=new QLineEdit;searchBox->setPlaceholderText("Pesquisar empresa ou segmento");l->addWidget(searchBox);
      auto* table=new QTableWidget(0,5);table->setHorizontalHeaderLabels({"Empresa","Segmento","Áudios","Valor","Situação / ação"});
      auto* header=table->horizontalHeader();header->setSectionResizeMode(0,QHeaderView::Stretch);header->setSectionResizeMode(1,QHeaderView::Stretch);
      for(int col:{2,3,4})header->setSectionResizeMode(col,QHeaderView::ResizeToContents);
      table->setSelectionBehavior(QAbstractItemView::SelectRows);table->setSelectionMode(QAbstractItemView::SingleSelection);table->setEditTriggers(QAbstractItemView::NoEditTriggers);table->verticalHeader()->setDefaultSectionSize(34);l->addWidget(table,1);
      auto* feedback=new QLabel("A desativação retira os comerciais dos próximos intervalos já publicados. O áudio em execução não é interrompido.");feedback->setWordWrap(true);l->addWidget(feedback);
      bool busy=false;int selection=-1;
      auto selected=[&]{int row=table->currentRow();auto* item=row>=0?table->item(row,0):nullptr;return item?item->data(Qt::UserRole).toInt():-1;};
      std::function<void()> refresh;
      auto editQuick=[&](int i){
        if(busy||i<0)return;busy=true;selection=i;bool update=false;
        if(editAdvertiser(i,true,&update)){refresh();if(update){auto result=republishPublished21(&d);reportUpdate21(&d,feedback,result,false);}else feedback->setText("Áudios salvos. Use Atualizar MAPAs para publicar as alterações.");}busy=false;
      };
      auto toggle=[&](int i,bool wasEnabled){
        if(busy||i<0||i>=advertisers.size())return;
        auto a=advertisers.at(i).toObject();if(a.value("enabled").toBool(true)!=wasEnabled)return;
        QSet<QString> targets;try{if(wasEnabled)targets=advertiserTokens21(i);}catch(const std::exception& e){QMessageBox::warning(&d,"Não foi possível desativar",q(e.what()));return;}
        busy=true;selection=i;auto previous=a;a["enabled"]=!wasEnabled;advertisers.replace(i,a);saveAdvertisers();
        if(settings.status()!=QSettings::NoError){advertisers.replace(i,previous);busy=false;QMessageBox::warning(&d,"Não foi possível salvar","Base de anunciantes indisponível. A operação não foi aplicada aos MAPAs.");return;}
        autoVersions.clear();autoDates.clear();refreshLibrary();render();updateNotices();refresh();
        auto result=wasEnabled?suspendPublished21(targets,&d):republishPublished21(&d);
        reportUpdate21(&d,feedback,result,wasEnabled);busy=false;
      };
      auto retryPause=[&](int i){
        if(busy||i<0||i>=advertisers.size()||advertisers.at(i).toObject().value("enabled").toBool(true))return;
        try{auto targets=advertiserTokens21(i);busy=true;reportUpdate21(&d,feedback,suspendPublished21(targets,&d),true);busy=false;}
        catch(const std::exception& e){busy=false;QMessageBox::warning(&d,"Suspensão pendente",q(e.what()));}
      };
      refresh=[&]{
        if(selection<0)selection=selected();QSignalBlocker guard(table);table->setRowCount(0);
        for(int i=0;i<advertisers.size();++i){
          auto a=advertisers.at(i).toObject();auto n=a.value("name").toString(),s=a.value("segment").toString();
          if(!(n+" "+s).contains(searchBox->text(),Qt::CaseInsensitive))continue;
          int row=table->rowCount();table->insertRow(row);bool active=a.value("enabled").toBool(true);auto links=a.value("links").toArray();
          int enabled=0;for(auto x:links){auto file=x.toObject().value("file").toString();if(rules.value(key(file),mapa::Rule{!resolved(file).inactive}).enabled)++enabled;}
          QStringList vals{n,s,QString::number(links.size()),QString::number(a.value("value").toDouble(),'f',2),active?"Ativo":"Desativado"};
          for(int col=0;col<5;++col){auto* item=new QTableWidgetItem(vals[col]);item->setData(Qt::UserRole,i);if(col==4)item->setForeground(QColor(active?"#15803d":"#b45309"));table->setItem(row,col,item);}
          auto* audios=new QPushButton(QString("%1/%2 • Editar").arg(enabled).arg(links.size()));audios->setToolTip("Gerenciar áudios vinculados (ativos / total)");audios->setMinimumWidth(115);table->setCellWidget(row,2,audios);
          connect(audios,&QPushButton::clicked,&d,[&,i]{QTimer::singleShot(0,&d,[&,i]{editQuick(i);});});
          auto* action=new QPushButton(active?"Desativar":"Ativar");action->setMinimumWidth(112);action->setStyleSheet(active?"QPushButton{background:#b45309;color:white;border-radius:5px;padding:5px 9px;font-weight:600;}":"QPushButton{background:#16803c;color:white;border-radius:5px;padding:5px 9px;font-weight:600;}");
          action->setAccessibleName(active?"Anunciante ativo: Desativar":"Anunciante desativado: Ativar");action->setToolTip(active?"Ativo • Retirar todos os comerciais do anunciante dos próximos intervalos publicados.":"Desativado • Reativar o anunciante e atualizar os MAPAs já publicados conforme os horários e regras.");
          table->setCellWidget(row,4,action);connect(action,&QPushButton::clicked,&d,[&,i,active]{QTimer::singleShot(0,&d,[&,i,active]{toggle(i,active);});});
          if(!active){action->setContextMenuPolicy(Qt::CustomContextMenu);connect(action,&QPushButton::customContextMenuRequested,&d,[&,action,i](QPoint point){QMenu menu;auto* retry=menu.addAction("Reaplicar suspensão aos MAPAs");if(menu.exec(action->mapToGlobal(point))==retry)QTimer::singleShot(0,&d,[&,i]{retryPause(i);});});}
          if(i==selection)table->selectRow(row);
        }
      };
      connect(table,&QTableWidget::currentCellChanged,&d,[&](int row,int,int,int){if(row>=0&&table->item(row,0))selection=table->item(row,0)->data(Qt::UserRole).toInt();});
      connect(searchBox,&QLineEdit::textChanged,&d,[&]{refresh();});
      auto* row=new QHBoxLayout;l->addLayout(row);
      button(row,"Novo anunciante",[&]{if(!busy&&editAdvertiser(-1)){selection=int(advertisers.size())-1;refresh();}});
      button(row,"Editar cadastro",[&]{int i=selected();if(!busy&&i>=0&&editAdvertiser(i)){selection=i;refresh();}});
      button(row,"Áudios",[&]{editQuick(selected());});
      button(row,"Programar",[&]{int i=selected();if(!busy&&i>=0)programAdvertiser(i);});
      button(row,"Atualizar MAPAs",[&]{if(busy)return;if(QMessageBox::question(&d,"Atualizar MAPAs","Republicar todos os MAPAs diários existentes a partir de hoje, com o cadastro e a programação atuais?")!=QMessageBox::Yes)return;busy=true;reportUpdate21(&d,feedback,republishPublished21(&d),false);busy=false;});
      button(row,"Fechar",[&]{if(!busy)d.accept();});
      connect(table,&QTableWidget::cellDoubleClicked,&d,[&](int r,int col){auto* item=table->item(r,0);if(!item)return;int i=item->data(Qt::UserRole).toInt();if(col==2)editQuick(i);else if(col!=4&&!busy&&editAdvertiser(i)){selection=i;refresh();}});
      refresh();d.exec();
    }
