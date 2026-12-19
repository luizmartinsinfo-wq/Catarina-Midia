from pathlib import Path
import sys, shutil
root=Path(sys.argv[1])
patch_dir=Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError("missing "+a[:180])
    return s.replace(a,b,1)
def edit(p,fn):
    f=root/p;f.write_text(fn(f.read_text(encoding="utf-8")),encoding="utf-8")
for file, out in [("midia20_links.hpp","src"),("midia20_test.cpp","tests")]:
    shutil.copyfile(patch_dir/file,root/out/file)
def main(s):
    s=rep(s,'#include "midia2.hpp"','#include "midia2.hpp"\n#include "midia20_links.hpp"')
    return s.replace("1.0.19","1.0.20")
edit("src/main.cpp",main)

def editor(s):
    a=s.index('      auto* media=new QWidget;auto* ml=new QVBoxLayout(media);')
    b=s.index('      auto* ok=new QDialogButtonBox',a)
    s=s[:a]+r'''
      d.resize(1000,720);
      auto* media=new QWidget;auto* ml=new QVBoxLayout(media);tabs->addTab(media,"Áudios vinculados");
      auto* hint=new QLabel("Mesmo código = rodízio entre os áudios ativos e dentro da vigência. Desmarque Ativo para pausar um áudio sem desvincular.");hint->setWordWrap(true);ml->addWidget(hint);
      auto* table=new QTableWidget(0,5);table->setHorizontalHeaderLabels({"Arquivo","Código comercial","Duração","Ativo","Vigência do áudio"});
      table->horizontalHeader()->setSectionResizeMode(0,QHeaderView::Stretch);table->horizontalHeader()->setSectionResizeMode(4,QHeaderView::Stretch);
      table->setSelectionBehavior(QAbstractItemView::SelectRows);table->setSelectionMode(QAbstractItemView::SingleSelection);ml->addWidget(table,1);
      auto canonical=[](QString file){return QDir::cleanPath(file.replace('\\','/')).toCaseFolded();};
      QMap<QString,mapa::Rule> draftRules;
      auto summary=[&](const mapa::Rule& rule){
        QStringList days;for(int i=0;i<7;++i)if(rule.days&(1u<<i))days<<weekdayNames[i];
        QString result=rule.scheduled?(days.join("/")+" • "+q(mapa::hour(rule.from))+"–"+q(mapa::hour(rule.to))):QString("Todos os dias / horários");
        if(rule.scheduled&&(!rule.start.empty()||!rule.end.empty()))result+=" • "+(rule.start.empty()?QString("Sem início"):q(rule.start))+" a "+(rule.end.empty()?QString("Sem fim"):q(rule.end));
        if(rule.exclusive)result+=" • Exclusivo";return result;
      };
      auto showRule=[&](int row,const mapa::Rule& rule){
        QSignalBlocker guard(table);draftRules[canonical(table->item(row,0)->text())]=rule;
        auto* status=table->item(row,3);status->setCheckState(rule.enabled?Qt::Checked:Qt::Unchecked);status->setText(rule.enabled?"Ativo":"Desativado");
        auto* timing=table->item(row,4);auto text=summary(rule);timing->setText(text);timing->setToolTip(text);
      };
      auto add=[&](QString file,QString code,const mapa::Rule& rule,int replace=-1){
        QSignalBlocker guard(table);int row=replace>=0?replace:table->rowCount();if(replace<0)table->insertRow(row);
        auto* item=new QTableWidgetItem(file);item->setFlags(item->flags()&~Qt::ItemIsEditable);table->setItem(row,0,item);
        table->setItem(row,1,new QTableWidgetItem(code));auto* duration=new QTableWidgetItem(fmt(lengths.value(file,-1)));duration->setFlags(duration->flags()&~Qt::ItemIsEditable);table->setItem(row,2,duration);
        auto* status=new QTableWidgetItem;status->setFlags(Qt::ItemIsEnabled|Qt::ItemIsSelectable|Qt::ItemIsUserCheckable);table->setItem(row,3,status);
        auto* timing=new QTableWidgetItem;timing->setFlags(timing->flags()&~Qt::ItemIsEditable);table->setItem(row,4,timing);showRule(row,rule);
      };
      auto ruleFor=[&](QString file){return rules.value(key(file),mapa::Rule{!resolved(file).inactive});};
      for(auto x:old.value("links").toArray()){auto link=x.toObject();auto file=link.value("file").toString();add(file,link.value("code").toString(),ruleFor(file));}
      if(table->rowCount())table->setCurrentCell(0,0);
      connect(table,&QTableWidget::itemChanged,&d,[&](QTableWidgetItem* item){
        if(item->column()!=3)return;int row=item->row();auto k=canonical(table->item(row,0)->text());auto rule=draftRules.value(k);rule.enabled=item->checkState()==Qt::Checked;showRule(row,rule);
      });
      auto editAudioRule=[&](int row){
        if(row<0){QMessageBox::information(&d,"Regras do áudio","Selecione um áudio vinculado.");return;}
        auto file=table->item(row,0)->text();auto rule=draftRules.value(canonical(file));
        QDialog dlg(&d);dlg.setWindowTitle("Regras do áudio — "+QFileInfo(file).fileName());dlg.resize(560,400);auto* form=new QFormLayout(&dlg);
        auto* active=new QCheckBox("Ativo no rodízio");active->setChecked(rule.enabled);form->addRow(active);
        auto* scheduled=new QCheckBox("Limitar por datas, dias da semana e horário");scheduled->setChecked(rule.scheduled);form->addRow(scheduled);
        auto* exclusive=new QCheckBox("Exclusivo quando elegível (suspende os demais áudios deste código)");exclusive->setChecked(rule.exclusive);form->addRow(exclusive);
        auto* fields=new QWidget;auto* detail=new QFormLayout(fields);detail->setContentsMargins(0,0,0,0);form->addRow(fields);
        auto* begin=new QLineEdit(q(rule.start));auto* endDate=new QLineEdit(q(rule.end));begin->setPlaceholderText("AAAA-MM-DD (opcional)");endDate->setPlaceholderText("AAAA-MM-DD (opcional)");detail->addRow("De",begin);detail->addRow("Até (inclusive)",endDate);
        auto* week=new QWidget;auto* rowLayout=new QHBoxLayout(week);rowLayout->setContentsMargins(0,0,0,0);QList<QCheckBox*> days;
        for(int i=0;i<7;++i){auto* check=new QCheckBox(weekdayNames[i]);check->setChecked(rule.days&(1u<<i));days<<check;rowLayout->addWidget(check);}detail->addRow("Dias da semana",week);
        auto* from=new QLineEdit(q(mapa::hour(rule.from)));auto* to=new QLineEdit(q(mapa::hour(rule.to)));detail->addRow("Das (HH:mm)",from);detail->addRow("Até (HH:mm, 24:00 permitido)",to);
        fields->setEnabled(scheduled->isChecked());connect(scheduled,&QCheckBox::toggled,fields,&QWidget::setEnabled);
        auto* buttons=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);form->addRow(buttons);connect(buttons,&QDialogButtonBox::accepted,&dlg,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&dlg,&QDialog::reject);
        while(dlg.exec()==QDialog::Accepted){
          auto next=rule;next.enabled=active->isChecked();next.scheduled=scheduled->isChecked();next.exclusive=exclusive->isChecked();
          if(next.scheduled){
            next.start=u(begin->text().trimmed());next.end=u(endDate->text().trimmed());next.days=0;
            for(int i=0;i<7;++i)if(days[i]->isChecked())next.days|=1u<<i;
            auto first=QTime::fromString(from->text(),"HH:mm"),last=QTime::fromString(to->text(),"HH:mm");
            next.from=first.isValid()?minute(first):-1;next.to=to->text().trimmed()=="24:00"?1440:last.isValid()?minute(last):-1;
          }
          if(!mapa::valid(next)){QMessageBox::warning(&d,"Regras do áudio","Verifique as datas, selecione pelo menos um dia e informe uma faixa de horário válida (sem atravessar a meia-noite).");continue;}
          showRule(row,next);return;
        }
      };
      connect(table,&QTableWidget::cellDoubleClicked,&d,[&](int row,int column){if(column==4)editAudioRule(row);});
      auto rowFor=[&](QString file){for(int r=0;r<table->rowCount();++r)if(canonical(table->item(r,0)->text())==canonical(file))return r;return -1;};
      auto oldCodes=[&]{QStringList result;for(auto x:old.value("links").toArray()){auto c=x.toObject().value("code").toString().trimmed().toUpper();if(!c.isEmpty()&&!result.contains(c))result<<c;}for(auto x:old.value("lastCodes20").toArray()){auto c=x.toString().trimmed().toUpper();if(!c.isEmpty()&&!result.contains(c))result<<c;}return result;};
      auto chooseCode=[&](QString file,QString suggested,bool& ok)->QString{
        if(!suggested.isEmpty()){ok=true;return suggested;}
        QStringList choices;for(int r=0;r<table->rowCount();++r){auto c=table->item(r,1)->text().trimmed().toUpper();if(!c.isEmpty()&&!choices.contains(c))choices<<c;}
        if(choices.isEmpty())choices=oldCodes();
        if(choices.size()==1){ok=true;return choices.first();}
        auto n=resolved(file);auto detected=n?q(n.code):QString{};
        if(choices.size()>1){return QInputDialog::getItem(&d,"Código do comercial","Usar qual código deste anunciante?",choices,qMax(0,int(choices.indexOf(detected))),false,&ok);}
        return QInputDialog::getText(&d,"Código do comercial","Código interno para o áudio:",QLineEdit::Normal,detected,&ok).trimmed().toUpper();
      };
      auto pickFiles=[&](bool single)->QStringList{
        QDialog pick(&d);pick.setWindowTitle(single?"Escolher áudio substituto":"Selecionar áudios do acervo");pick.resize(720,480);
        auto* l=new QVBoxLayout(&pick);auto* filter=new QLineEdit;filter->setPlaceholderText("Buscar áudio");l->addWidget(filter);
        auto* list=new QListWidget;list->setSelectionMode(single?QAbstractItemView::SingleSelection:QAbstractItemView::ExtendedSelection);
        list->addItems(cachedFiles);l->addWidget(list,1);
        connect(filter,&QLineEdit::textChanged,&pick,[=](QString t){for(int i=0;i<list->count();++i)list->item(i)->setHidden(searchRank(normalized(list->item(i)->text()),t)<0);});
        auto* box=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);l->addWidget(box);
        box->button(QDialogButtonBox::Ok)->setText(single?"Substituir":"Vincular selecionados");
        connect(box,&QDialogButtonBox::accepted,&pick,&QDialog::accept);connect(box,&QDialogButtonBox::rejected,&pick,&QDialog::reject);
        connect(list,&QListWidget::itemDoubleClicked,&pick,[&](QListWidgetItem*){if(single)pick.accept();});
        QStringList result;if(pick.exec()==QDialog::Accepted)for(auto* i:list->selectedItems())if(!i->isHidden())result<<i->text();return result;
      };
      auto* buttons=new QHBoxLayout;ml->addLayout(buttons);
      button(buttons,"Vincular do acervo",[&]{
        int row=table->currentRow();QString preferred=row>=0?table->item(row,1)->text().trimmed().toUpper():QString{};
        for(auto file:pickFiles(false)){if(rowFor(file)>=0)continue;bool ok=false;auto code=chooseCode(file,preferred,ok);if(!ok)continue;add(file,code,midia20::link(ruleFor(file),false));table->setCurrentCell(table->rowCount()-1,0);}
      });
      button(buttons,"Substituir áudio",[&]{
        int row=table->currentRow();if(row<0){QMessageBox::information(&d,"Substituir áudio","Selecione primeiro o áudio antigo.");return;}
        auto files=pickFiles(true);if(files.isEmpty())return;auto file=files.first();auto previous=table->item(row,0)->text();auto code=table->item(row,1)->text().trimmed().toUpper();
        int duplicate=rowFor(file);if(duplicate==row)return;if(duplicate>=0){QMessageBox::warning(&d,"Substituir áudio","Esse áudio já está vinculado nesta lista. Use Desvincular no antigo.");return;}
        auto rule=draftRules.value(canonical(previous));draftRules.remove(canonical(previous));
        add(file,code,rule,row);table->setCurrentCell(row,0);
      });
      button(buttons,"Desvincular",[&]{
        int row=table->currentRow();if(row<0){QMessageBox::information(&d,"Desvincular","Selecione o áudio a desvincular.");return;}
        draftRules.remove(canonical(table->item(row,0)->text()));table->removeRow(row);
      });
      button(buttons,"Regras do áudio",[&]{editAudioRule(table->currentRow());});
''' + s[b:]
    a=s.index('       QJsonArray links;QSet<QString> usedFiles;')
    b=s.index('       QJsonObject a{{"id"',a)
    s=s[:a]+r'''       QJsonArray links;QSet<QString> usedFiles;std::vector<midia20::Link> pending,foreign;QString error;int invalidRow=-1;
       for(int i=0;i<advertisers.size();++i)if(i!=index){auto a=advertisers.at(i).toObject();for(auto x:a.value("links").toArray()){auto v=x.toObject();foreign.push_back({u(canonical(v.value("file").toString())),u(v.value("code").toString().trimmed().toUpper()),u(a.value("name").toString())});}}
       for(int row=0;row<table->rowCount();++row){
         auto file=table->item(row,0)->text();auto code=table->item(row,1)->text().trimmed().toUpper();
         midia20::Link proposed{u(canonical(file)),u(code),u(title)};auto result=midia20::validate(proposed,pending,foreign,commands);
         using Error=midia20::Error;
         switch(result.error){
          case Error::none:break;
          case Error::invalidCode:error="Informe um código válido (letras sem acentos, números, _, - ou +).";break;
          case Error::reserved:error="O código "+code+" está reservado a um comando da Automação.";break;
          case Error::duplicateFile:error="Este arquivo já aparece na lista deste anunciante.";break;
          case Error::foreignFile:error="Este arquivo já está vinculado a "+q(result.company)+". Desvincule-o daquele cadastro primeiro.";break;
          case Error::foreignCode:error="O código "+code+" pertence a "+q(result.company)+". Use um código deste anunciante.";break;
         }
         if(!error.isEmpty()){invalidRow=row;error=file+"\n\n"+error;break;}
         usedFiles.insert(canonical(file));pending.push_back(proposed);links.append(QJsonObject{{"file",file},{"code",code}});
       }
       if(invalidRow>=0){tabs->setCurrentWidget(media);table->setCurrentCell(invalidRow,1);QMessageBox::warning(&d,"Verifique o vínculo",error);continue;}
       QSet<QString> nextCodes;for(auto x:links)nextCodes.insert(x.toObject().value("code").toString());
       QStringList emptied;for(auto c:oldCodes())if(!nextCodes.contains(c)){bool wasLinked=false;for(auto x:old.value("links").toArray())if(x.toObject().value("code").toString().trimmed().toUpper()==c)wasLinked=true;if(wasLinked)emptied<<c;}
       if(!emptied.isEmpty()&&QMessageBox::question(&d,"Código sem áudio","Os códigos "+emptied.join(", ")+" ficarão sem nenhum áudio vinculado neste cadastro. As inserções por código permanecem no mapa, mas podem ficar sem áudio. Salvar assim?")!=QMessageBox::Yes){tabs->setCurrentWidget(media);continue;}
       QSet<QString> removedNames;for(auto x:old.value("links").toArray()){auto file=x.toObject().value("file").toString();if(!usedFiles.contains(canonical(file)))removedNames.insert(("["+QFileInfo(file).completeBaseName()+"]").toCaseFolded());}
       int exactReferences=0;for(auto& block:blocks)for(auto& token:maker::gradeTokens(block.codes))if(removedNames.contains(q(token).toCaseFolded()))++exactReferences;
       if(exactReferences>0&&QMessageBox::question(&d,"Áudios programados pelo nome",QString("%1 inserção(ões) da base apontam diretamente para um áudio removido. Elas não acompanham a alteração por código. Revise essas inserções antes de publicar. Salvar o cadastro mesmo assim?").arg(exactReferences))!=QMessageBox::Yes){tabs->setCurrentWidget(media);continue;}

''' + s[b:]
    a=s.index('       for(auto x:old.value("links").toArray()){auto l=x.toObject();auto file=l.value("file").toString();if(!usedFiles.contains(file))')
    b=s.index('      }return false;',a)
    s=s[:a]+r'''       // Preserve the last code even if the operator saves after removing all
       // links; it is offered again on the next edit. Do not change master hours.
       QJsonArray remembered;for(auto c:oldCodes())if(!nextCodes.contains(c))remembered.append(c);for(auto c:nextCodes)remembered.append(c);a["lastCodes20"]=remembered;
       auto previousRules=rules;auto previousRegistered=registered;
       for(auto x:old.value("links").toArray()){auto l=x.toObject();auto file=l.value("file").toString();if(!usedFiles.contains(canonical(file))){bool otherOwner=std::any_of(foreign.begin(),foreign.end(),[&](const auto& link){return link.file==u(canonical(file));});if(!otherOwner){rules[key(file)]=midia20::unlink(rules.value(key(file),mapa::Rule{}));registered.remove(regKey(file));}}}
       for(auto x:links){
         auto l=x.toObject();auto file=l.value("file").toString();auto code=l.value("code").toString();
         registered[regKey(file)]=code;rules[key(file)]=draftRules.value(canonical(file));
       }
       // Save rules before committing the advertiser/code registry; a write
       // failure must not leave the in-memory draft partially applied.
       autoPublish->setChecked(false);autoDates.clear();
       if(!saveRules()){rules=previousRules;registered=previousRegistered;tabs->setCurrentWidget(media);continue;}
       if(index<0)advertisers.append(a);else advertisers.replace(index,a);
       auto ss=segments();if(!ss.contains(seg,Qt::CaseInsensitive)){ss<<seg;settings.setValue("segmentos",ss);}
       saveCodes();saveAdvertisers();autoVersions.clear();refreshLibrary();render();state->setText("Vínculos salvos • programação por código preservada");return true;
''' + s[b:]
    return s
edit("src/midia2_ui.inc",editor)
edit("CMakeLists.txt",lambda s:s.replace("VERSION 1.0.19","VERSION 1.0.20")+'\nadd_executable(midia20_test tests/midia20_test.cpp src/automacao/legacy_txt_plan.cpp)\ntarget_include_directories(midia20_test PRIVATE src)\nadd_test(NAME midia_advertiser_links COMMAND midia20_test)\n')
edit("LEIA_PRIMEIRO.txt",lambda s:s.replace("CATARINA MÍDIA 1.0.19 - HOMOLOGAÇÃO","CATARINA MÍDIA 1.0.20 - HOMOLOGAÇÃO")+'\n1.0.20: em Anunciantes > Editar > Áudios vinculados, acrescente áudios ao código selecionado ou use Substituir áudio. O código e os horários permanecem; o áudio retirado sai do rodízio sem apagar o arquivo. Vínculo novo reativa o áudio; a coluna Ativo permite pausar e reativar sem desvincular. Regras do áudio: vigência por data, dias da semana, faixa de horário e exclusividade. A substituição herda as regras do áudio escolhido. Mensagens distinguem conflito real de código/arquivo. Após salvar, publique novamente as datas desejadas. Referências explícitas pelo nome do arquivo, se existirem, são independentes e não são alteradas.\n')
