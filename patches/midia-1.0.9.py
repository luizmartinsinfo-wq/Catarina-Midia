from pathlib import Path
import sys
root=Path(sys.argv[1])
def rep(s,a,b):
 if a not in s:raise RuntimeError('missing '+a[:160])
 return s.replace(a,b,1)
p=root/'src/main.cpp';s=p.read_text(encoding='utf-8')
s=rep(s,'#include <QElapsedTimer>','#include <QElapsedTimer>\n#include <QPainter>\n#include <QPixmap>\n#include <QProgressDialog>')
s=rep(s,'    void drainAutoDate(){',r'''    static QIcon periodIcon(){
      QIcon icon;for(int size:{16,24,32,48,64,128,256}){QPixmap pix(size,size);pix.fill(Qt::transparent);QPainter p(&pix);p.setRenderHint(QPainter::Antialiasing);p.scale(size/32.0,size/32.0);
        p.setPen(Qt::NoPen);p.setBrush(QColor("#70472f"));p.drawRoundedRect(QRectF(2,3,28,27),6,6);
        QPen pen(QColor("#fff4e4"),1.8,Qt::SolidLine,Qt::RoundCap,Qt::RoundJoin);p.setPen(pen);p.setBrush(Qt::NoBrush);p.drawLine(QPointF(6,10),QPointF(26,10));p.drawLine(QPointF(10,2.5),QPointF(10,7));p.drawLine(QPointF(22,2.5),QPointF(22,7));
        p.setPen(QPen(QColor("#fff4e4"),2.5,Qt::SolidLine,Qt::RoundCap));p.drawLine(QPointF(9,17),QPointF(9,23));p.drawLine(QPointF(14,14),QPointF(14,26));p.drawLine(QPointF(19,18),QPointF(19,22));p.setPen(QPen(QColor("#efbb70"),2.5,Qt::SolidLine,Qt::RoundCap));p.drawLine(QPointF(24,15),QPointF(24,25));p.end();icon.addPixmap(pix);}
      return icon;
    }
    bool periodBusy=false;
    void generateExportPeriod(){
      if(periodBusy)return;if(!ready||!catalogReady){warn("Aguarde a indexação do acervo antes de gerar o período.");return;}
      QDialog d(this);d.setWindowTitle("Gerar / exportar MAPAS");d.setWindowIcon(periodIcon());
      auto* form=new QFormLayout(&d);
      auto* start=new QDateEdit(qMax(currentDate,QDate::currentDate()));start->setCalendarPopup(true);start->setDisplayFormat("dd/MM/yyyy");start->setMinimumDate(QDate::currentDate());
      auto* count=new QSpinBox;count->setRange(1,31);count->setValue(7);count->setSuffix(" dias");
      auto* end=new QLabel;auto updateEnd=[=]{end->setText(start->date().addDays(count->value()-1).toString("dd/MM/yyyy"));};connect(start,&QDateEdit::dateChanged,&d,[=](QDate){updateEnd();});connect(count,qOverload<int>(&QSpinBox::valueChanged),&d,[=](int){updateEnd();});updateEnd();
      auto* presets=new QHBoxLayout;for(int n:{1,7,15,30}){auto* b=new QPushButton(QString::number(n));connect(b,&QPushButton::clicked,&d,[=]{count->setValue(n);});presets->addWidget(b);}
      auto* mode=new QComboBox;mode->addItems({"Gerar rascunhos para revisão","Gerar e exportar TXT local","Gerar e publicar na Automação","Somente publicar MAPAS existentes/modelos"});
      auto* apply=new QCheckBox("Aplicar regras dos intervalos aos novos rascunhos");apply->setChecked(true);
      auto* info=new QLabel("Rascunhos diários existentes são preservados. Datas sem rascunho usam o modelo semanal correspondente. Feriados e posições fixas são respeitados. A publicação utiliza a pasta MAPAS configurada. O Auto MAPA será desligado durante esta operação.");info->setWordWrap(true);
      connect(mode,qOverload<int>(&QComboBox::currentIndexChanged),&d,[=](int i){apply->setEnabled(i!=3);});
      form->addRow("Início",start);form->addRow("Quantidade",count);form->addRow("Atalhos",presets);form->addRow("Último dia",end);form->addRow("Operação",mode);form->addRow(apply);form->addRow(info);
      auto* buttons=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);buttons->button(QDialogButtonBox::Ok)->setText("Executar");form->addRow(buttons);connect(buttons,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(buttons,&QDialogButtonBox::rejected,&d,&QDialog::reject);
      if(d.exec()!=QDialog::Accepted)return;
      auto first=start->date();int days=count->value(),operation=mode->currentIndex();bool local=operation==1,publish=operation!=0,generate=operation!=3;
      QString dir=local?QDir(workspace).filePath("exportados"):destination;
      if(publish&&(dir.isEmpty()||(local?!QDir().mkpath(dir):!QDir(dir).exists()))){warn("Destino de exportação indisponível.");return;}
      if(publish&&QMessageBox::question(this,"Confirmar exportação",QString("Exportar %1 dias (%2 a %3) para:\n%4\n\nOs TXT diários correspondentes poderão ser substituídos. Continuar?").arg(days).arg(first.toString("dd/MM/yyyy"),first.addDays(days-1).toString("dd/MM/yyyy"),dir))!=QMessageBox::Yes)return;
      settings.sync();if(settings.status()!=QSettings::NoError||!QFileInfo(workspace).isWritable()){warn("Base compartilhada indisponível.");return;}
      autoPublish->setChecked(false);autoDates.clear();if(!saveDraft())return;
      periodBusy=true;QElapsedTimer elapsed;elapsed.start();QProgressDialog progress("Preparando MAPAS...","Cancelar",0,days*2,this);progress.setWindowTitle("Gerar / exportar MAPAS");progress.setWindowModality(Qt::WindowModal);progress.setMinimumDuration(0);progress.setAutoClose(false);progress.setAutoReset(false);
      std::map<QDate,RuleGeneration> staged;QList<QDate> available;QStringList issues;int preserved=0,generated=0,exported=0;bool cancelled=false;
      try{
        for(int i=0;i<days;++i){progress.setValue(i);if(progress.wasCanceled()){cancelled=true;break;}auto day=first.addDays(i);progress.setLabelText("Validando "+day.toString("dd/MM/yyyy"));
          bool daily=QFileInfo::exists(draft(day));bool holiday=settings.value("feriados/"+iso(day)).toString()=="vazio";
          if(!daily&&!QFileInfo::exists(modelPath(day))&&!holiday){issues<<day.toString("dd/MM/yyyy")+" • sem modelo ou rascunho";continue;}
          auto input=readSavedDay(day);if(input.empty()&&!holiday){issues<<day.toString("dd/MM/yyyy")+" • MAPA vazio ou não legível";continue;}
          if(daily){++preserved;available<<day;continue;}
          if(generate){RuleGeneration result;result.blocks=input;
            if(!holiday&&!input.empty()&&apply->isChecked()&&!loadIntervalRules().isEmpty())result=calculateRules(day,input);
            if(!result.issues.isEmpty()){for(auto issue:result.issues)issues<<day.toString("dd/MM/yyyy")+" • "+issue;continue;}
            staged.emplace(day,std::move(result));
          }
          available<<day;
        }
        if(!cancelled&&issues.isEmpty()){
          int done=0;
          for(auto day:available){progress.setValue(days+done++);if(progress.wasCanceled()){cancelled=true;break;}
            if(day<QDate::currentDate()){issues<<day.toString("dd/MM/yyyy")+" • data passou durante operação";break;}
            progress.setLabelText((publish?"Exportando ":"Gerando ")+day.toString("dd/MM/yyyy"));
            auto it=staged.find(day);if(it!=staged.end()){
              if(!saveGenerated(day,it->second,"PERÍODO • "+day.toString("dd/MM/yyyy"))){issues<<day.toString("dd/MM/yyyy")+" • falha ao gravar rascunho";break;}
              ++generated;if(day==currentDate){blocks=it->second.blocks;sourceFile="PERÍODO • "+day.toString("dd/MM/yyyy");dirty=false;}
            }
            if(publish){try{auto status=publishDay(day,dir,catalog(),local);++exported;perfLog("PERIODO "+iso(day)+" | "+status);}catch(const std::exception& e){issues<<day.toString("dd/MM/yyyy")+" • "+QString::fromUtf8(e.what());break;}}
          }
        }
      }catch(const std::exception& e){issues<<QString::fromUtf8(e.what());}
      progress.close();periodBusy=false;refreshPermanentView();render();
      auto summary=QString("%1 novos rascunhos • %2 existentes preservados • %3 TXT exportados • %4 s").arg(generated).arg(preserved).arg(exported).arg(elapsed.elapsed()/1000.0,0,'f',2);
      state->setText(summary);perfLog("PERIODO "+summary);
      if(cancelled||!issues.isEmpty())warn(summary+"\n"+(cancelled?QString("Operação cancelada. As datas já gravadas foram mantidas.\n"):QString())+issues.mid(0,25).join('\n'));
      else QMessageBox::information(this,"MAPAS por período",summary);
    }
    void drainAutoDate(){''')
# The modal progress dialog pumps events: avoid timer mutations or automatic exports during a batch.
s=rep(s,'if(!autoPublish->isChecked()||!ready||!catalogReady||autoDates.isEmpty())','if(periodBusy||!autoPublish->isChecked()||!ready||!catalogReady||autoDates.isEmpty())')
s=rep(s,'QElapsedTimer total;total.start();settings.sync();','if(periodBusy)return;QElapsedTimer total;total.start();settings.sync();')
s=rep(s,'connect(timer,&QTimer::timeout,this,[this]{if(autoPublish->isChecked())','connect(timer,&QTimer::timeout,this,[this]{if(periodBusy)return;if(autoPublish->isChecked())')
s=rep(s,'menuAction(mapaMenu,"Publicar data agora",[this]{publishMap(true);});','menuAction(mapaMenu,"Publicar data agora",[this]{publishMap(true);});auto* periodAction=mapaMenu->addAction(periodIcon(),"Gerar / exportar período...");connect(periodAction,&QAction::triggered,this,[this]{generateExportPeriod();});')
s=rep(s,'button(top,"Publicar agora",[this]{publishMap(true);});','button(top,"Publicar agora",[this]{publishMap(true);});auto* periodButton=new QToolButton;periodButton->setIcon(periodIcon());periodButton->setIconSize(QSize(22,22));periodButton->setToolTip("Gerar / exportar MAPAS por período");periodButton->setAccessibleName("Gerar / exportar MAPAS por período");top->addWidget(periodButton);connect(periodButton,&QToolButton::clicked,this,[this]{generateExportPeriod();});setWindowIcon(periodIcon());')
s=s.replace('Catarina Mídia — 1.0.8 | homologação','Catarina Mídia — 1.0.9 | homologação').replace('CATARINA MÍDIA  1.0.8','CATARINA MÍDIA  1.0.9')
p.write_text(s,encoding='utf-8')
p=root/'CMakeLists.txt';s=p.read_text(encoding='utf-8').replace('VERSION 1.0.8','VERSION 1.0.9');p.write_text(s,encoding='utf-8')
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('CATARINA MÍDIA 1.0.8 - HOMOLOGAÇÃO','CATARINA MÍDIA 1.0.9 - HOMOLOGAÇÃO')
s+='\n1.0.9: botão compacto de calendário e barras de áudio ao lado de Publicar agora; menu MAPA > Gerar / exportar período. Escolha início e quantidade de 1 a 31 dias, com atalhos 1/7/15/30. Gere rascunhos, exporte localmente ou publique na pasta MAPAS. Rascunhos existentes são preservados; modelos semanais servem para datas novas; regras opcionais nas novas datas, FIXOS permanentes na publicação. Confirmação antes de substituir TXT; passado preservado na publicação de rede. Datas sem modelo ou rascunho são sinalizadas antes da gravação. Se ocorrer erro durante gravação, a operação interrompe e informa quantas datas foram gravadas. Auto MAPA fica desligado para revisão. Ícone da janela e do novo comando com calendário e barras de áudio. Homologue em notebook antes de usar no ar.\n'
p.write_text(s,encoding='utf-8')
