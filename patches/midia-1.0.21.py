from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]);patch_dir=Path(__file__).resolve().parent
def rep(s,a,b):
    if a not in s:raise RuntimeError("missing "+a[:160])
    return s.replace(a,b,1)
def edit(p,fn):
    f=root/p;f.write_text(fn(f.read_text(encoding="utf-8")),encoding="utf-8")
for file,out in [("midia21_quick.hpp","src"),("midia21_test.cpp","tests")]:
    shutil.copyfile(patch_dir/file,root/out/file)
edit("src/main.cpp",lambda s:rep(s,'#include "midia20_links.hpp"','#include "midia20_links.hpp"\n#include "midia21_quick.hpp"').replace("1.0.20","1.0.21"))
def ui(s):
    s=rep(s,"bool editAdvertiser(int index){","bool editAdvertiser(int index,bool audioFirst=false,bool* publishRequested=nullptr){")
    s=rep(s,'d.setWindowTitle("Cadastro de anunciante");','d.setWindowTitle(audioFirst?"Áudios — "+old.value("name").toString():QString("Cadastro de anunciante"));')
    s=rep(s,'button(buttons,"Vincular do acervo"','button(buttons,"Incluir áudio"')
    anchor='        auto* box=new QDialogButtonBox(QDialogButtonBox::Ok|QDialogButtonBox::Cancel);l->addWidget(box);'
    s=rep(s,anchor,r'''        // Refresh the picker from the background catalog so recently copied
        // network files appear without closing the advertiser editor.
        auto* scanRow=new QHBoxLayout;l->addLayout(scanRow);auto* scanLabel=new QLabel;scanRow->addWidget(scanLabel,1);
        auto* update=button(scanRow,"Atualizar acervo",[&]{scan();});
        quint64 pickerVersion=catalogVersion;
        auto* watch=new QTimer(&pick);watch->setInterval(300);
        auto refreshPicker=[&]{
          scanLabel->setText(scanWorker?"Atualizando acervo...":catalogReady?QString("%1 áudios no acervo").arg(cachedFiles.size()):QString("Acervo indisponível"));
          update->setEnabled(!scanWorker);
          if(pickerVersion==catalogVersion)return;pickerVersion=catalogVersion;
          QStringList selected;for(auto* item:list->selectedItems())selected<<item->text();
          list->clear();list->addItems(cachedFiles);for(int i=0;i<list->count();++i){auto* item=list->item(i);item->setHidden(searchRank(normalized(item->text()),filter->text())<0);if(selected.contains(item->text())&&!item->isHidden())item->setSelected(true);}
        };
        connect(watch,&QTimer::timeout,&pick,refreshPicker);watch->start();if(!scanWorker)scan();refreshPicker();filter->setFocus();
''' + anchor)
    old='      auto* ok=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);layout->addWidget(ok);connect(ok,&QDialogButtonBox::accepted,&d,&QDialog::accept);connect(ok,&QDialogButtonBox::rejected,&d,&QDialog::reject);'
    s=rep(s,old,r'''      bool updateAfterSave=false;
      auto* ok=new QDialogButtonBox(QDialogButtonBox::Save|QDialogButtonBox::Cancel);layout->addWidget(ok);
      connect(ok,&QDialogButtonBox::accepted,&d,[&]{updateAfterSave=false;d.accept();});connect(ok,&QDialogButtonBox::rejected,&d,&QDialog::reject);
      if(audioFirst){
        tabs->setCurrentWidget(media);
        ok->button(QDialogButtonBox::Save)->setText("Salvar cadastro");ok->button(QDialogButtonBox::Save)->setAutoDefault(false);
        auto* publish=ok->addButton("Salvar e atualizar MAPAs",QDialogButtonBox::ActionRole);publish->setDefault(true);
        publish->setToolTip("Salvar e republicar os MAPAs diários já existentes de hoje em diante.");
        connect(publish,&QPushButton::clicked,&d,[&]{updateAfterSave=true;d.accept();});
      }''')
    s=rep(s,'a["lastCodes20"]=remembered;',r'''a["lastCodes20"]=remembered;
       // Keep former exact-file identities for a quick suspension if maps
       // were published before a link was replaced or removed.
       QJsonArray former;QSet<QString> seenFormer;
       auto rememberFormer=[&](QJsonValue x){auto link=x.toObject();auto file=link.value("file").toString();if(file.isEmpty())return;auto identity=canonical(file);if(!usedFiles.contains(identity)&&!seenFormer.contains(identity)){seenFormer.insert(identity);former.append(link);}};
       for(auto x:old.value("formerLinks21").toArray())rememberFormer(x);
       for(auto x:old.value("links").toArray())rememberFormer(x);
       a["formerLinks21"]=former;''')
    s=rep(s,'state->setText("Vínculos salvos • programação por código preservada");return true;','state->setText("Vínculos salvos • programação por código preservada");if(publishRequested)*publishRequested=updateAfterSave;return true;')
    a=s.index("    void advertiserCenter(){");b=s.index("    QString modelPath(",a)
    s=s[:a]+(patch_dir/"midia21_ui.inc").read_text(encoding="utf-8")+"\n"+s[b:]
    return s
edit("src/midia2_ui.inc",ui)
def publish(s):
    s=rep(s,'      std::map<std::string,int> expected;',r'''      // A disabled/scheduled-out audio is an intentional omission, not
      // a missing contracted insertion. Keep declarations for missing files
      // so an enabled file that disappeared is not mistaken for a pause.
      auto declared=audio;
      for(auto v:advertisers)for(auto x:v.toObject().value("links").toArray()){
        auto link=x.toObject();auto file=link.value("file").toString(),code=link.value("code").toString();
        auto filename=u(QFileInfo(file).fileName());auto assignedCode=u(code);
        if(std::none_of(declared.begin(),declared.end(),[&](const mapa::Audio& a){return mapa::upper(a.filename)==mapa::upper(filename)&&mapa::resolve(a.filename,a.assigned).code==mapa::upper(assignedCode);}))
          declared.push_back({filename,rules.value(key(file),mapa::Rule{!resolved(file).inactive}),assignedCode});
      }
      std::map<std::string,int> expected;''')
    s=rep(s,'if(c.enabled&&(c.start.empty()||d>=c.start)&&(c.end.empty()||d<=c.end)&&(c.days&(1u<<(day.dayOfWeek()-1))))++expected[code];',
          'if(c.enabled&&(c.start.empty()||d>=c.start)&&(c.end.empty()||d<=c.end)&&(c.days&(1u<<(day.dayOfWeek()-1)))&&b.minuteOfDay>=c.from&&b.minuteOfDay<c.to&&!midia21::intentionalOmission(declared,t,code,{d,day.dayOfWeek()-1,b.minuteOfDay}))++expected[code];')
    return s
edit("src/midia5_ui.inc",publish)
edit("CMakeLists.txt",lambda s:s.replace("VERSION 1.0.20","VERSION 1.0.21")+'\nadd_executable(midia21_test tests/midia21_test.cpp src/automacao/legacy_txt_plan.cpp)\ntarget_include_directories(midia21_test PRIVATE src)\nadd_test(NAME midia_quick_advertiser COMMAND midia21_test)\n')
edit("LEIA_PRIMEIRO.txt",lambda s:s.replace("CATARINA MÍDIA 1.0.20 - HOMOLOGAÇÃO","CATARINA MÍDIA 1.0.21 - HOMOLOGAÇÃO")+'\n1.0.21: Central de anunciantes com botão Áudios/Editar e Ativar/Desativar. Desativar salva a situação e retira apenas as ocorrências identificadas dos MAPAs diários publicados de hoje (próximos horários) e datas futuras, com backup. Ativar republica os MAPAs existentes respeitando regras e vigências; falhas são informadas. Áudios: inclusão, substituição, regras e Salvar e atualizar MAPAs. O HORARIOS.txt e os vínculos são preservados. Não interrompe áudio em curso nem força recarga da Automação; confira a leitura dos MAPAs no ar.\n')
