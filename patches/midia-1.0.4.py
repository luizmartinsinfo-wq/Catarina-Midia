from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'src/main.cpp';s=p.read_text(encoding='utf-8')
old=''' QLockFile lock(QDir(base).filePath("edicao.lock"));lock.setStaleLockTime(0);
 if(!lock.tryLock(0)){QMessageBox::warning(nullptr,"Catarina Mídia","A base já está em uso em outro computador ou não permite gravação. Feche a outra sessão antes de editar. Não exclua o bloqueio com uma sessão ativa.");return 2;}'''
new=r''' // Confirm actual write access; QFileInfo::isWritable alone is not sufficient for SMB/ACL.
 QTemporaryFile writeTest(QDir(base).filePath(".teste-gravacao-XXXXXX"));
 if(!writeTest.open()||writeTest.write("MIDIA",5)!=5||!writeTest.flush()){
   QMessageBox::critical(nullptr,"Catarina Mídia — permissão de gravação",
     QString("Não foi possível gravar na base central:\n%1\n\nDetalhe: %2\n\nNo PC do ar, conceda Modificar na pasta DADOS aos operadores autorizados. Para acesso remoto, confira também as permissões do compartilhamento.").arg(QDir::toNativeSeparators(base),writeTest.errorString()));
   return 1;
 }
 writeTest.close();writeTest.remove();
 const auto lockPath=QDir(base).filePath("edicao.lock");
 QLockFile lock(lockPath);lock.setStaleLockTime(0);
 while(!lock.tryLock(0)){
   qint64 pid=0;QString host,application;
   const bool owner=lock.getLockInfo(&pid,&host,&application);
   QString detail;
   if(lock.error()==QLockFile::PermissionError)
      detail="O Windows recusou a criação do bloqueio. Verifique as permissões NTFS e de compartilhamento.";
   else if(owner)
      detail=QString("Existe um bloqueio de edição.\nComputador: %1\nProcesso: %2 (PID %3)\n\nFeche o Mídia nesse computador. Se o processo não existir mais, verifique todas as sessões antes de renomear edicao.lock.").arg(host,application).arg(pid);
   else if(QFileInfo::exists(lockPath))
      detail="Existe um arquivo de bloqueio sem identificação legível. Verifique se o Mídia está fechado em todos os computadores antes de renomear esse arquivo.";
   else
      detail="Não foi possível criar o bloqueio exclusivo. Verifique a conexão, as permissões da pasta e se outro programa está bloqueando o arquivo.";
   QMessageBox box(QMessageBox::Warning,"Catarina Mídia — acesso à base",
     detail+"\n\nBase: "+QDir::toNativeSeparators(base)+"\nBloqueio: "+QDir::toNativeSeparators(lockPath),
     QMessageBox::Retry|QMessageBox::Cancel);
   box.setDefaultButton(QMessageBox::Cancel);
   if(box.exec()!=QMessageBox::Retry)return 2;
 }'''
if old not in s:raise RuntimeError('startup lock anchor missing')
s=s.replace(old,new,1).replace('#include <QLockFile>','#include <QLockFile>\n#include <QTemporaryFile>',1).replace('Catarina Mídia — 1.0.3 | homologação','Catarina Mídia — 1.0.4 | homologação').replace('CATARINA MÍDIA  1.0.3','CATARINA MÍDIA  1.0.4')
p.write_text(s,encoding='utf-8')
p=root/'CMakeLists.txt';p.write_text(p.read_text(encoding='utf-8').replace('VERSION 1.0.3','VERSION 1.0.4'),encoding='utf-8')
p=root/'LEIA_PRIMEIRO.txt';s=p.read_text(encoding='utf-8').replace('1.0.3 - HOMOLOGAÇÃO','1.0.4 - HOMOLOGAÇÃO')
s+='\nCORREÇÃO 1.0.4: o instalador concede Modificar na pasta DADOS ao grupo local Usuários; restrinja o compartilhamento aos operadores autorizados. O programa verifica gravação real e mostra o caminho, computador e PID do bloqueio, quando disponíveis. Não remova o bloqueio com uma sessão ativa. A instalação preserva DADOS. Se o bloqueio residual impedir a instalação, feche o Mídia em todos os PCs, confirme no Gerenciador de Tarefas e renomeie somente DADOS/edicao.lock. Não interrompa a Automação.\n'
p.write_text(s,encoding='utf-8')
