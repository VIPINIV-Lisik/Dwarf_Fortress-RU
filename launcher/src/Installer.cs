using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;

namespace FortressRu {
    internal enum Mode { Missing, Unsupported, Clean, Installed, Repair, Update, Interrupted, Conflict }
    internal sealed class Report {
        internal Mode Mode;
        internal string Path, Reason, Token;
        internal string Advice="Проверьте выбранную папку игры и доступ к ней.";
        internal bool Dfint, Compatible;
        internal int Changed;
        internal bool Managed { get {return !String.IsNullOrEmpty(Token) && Token!="-";} }
        internal Report(Mode mode,string path,string reason) { Mode=mode; Path=path; Reason=reason; Token="-"; }
    }
    internal class Installer {
        private readonly Package pack;
        private readonly Files fs;
        private readonly Action<int,string> progress;
        private int last=-1;
        private const string MutexName=@"Local\DFRU_Install_975370";
        internal const string Relaunch="Закройте Dwarf Fortress и повторите попытку.";
#if TESTING
        internal Action<int> AfterWrite;
#endif
        internal Installer(Package package, string root, Action<int,string> update) {
            pack=package; fs=new Files(root); progress=update;
        }
        private void ReportToUi(int pct,string message) {
            if(pct!=last && progress!=null) progress(pct,message);
            last=pct;
        }
        private string CheckHooks(bool installed, out string advice) {
            advice="Отключите прежнюю установку через тот же лаунчер или менеджер модов. Сохраните настройки DFHack.";
            foreach(var path in Directory.EnumerateFiles(fs.Root,"dfhooks_*",SearchOption.TopDirectoryOnly)) {
                string name=Path.GetFileName(path).ToLowerInvariant();
                if(!name.EndsWith(".ini") && !name.EndsWith(".dll")) continue;
                if(name=="dfhooks_dfint.dll" || name=="dfhooks_dfint.ini") continue;
                if(name=="dfhooks_dfhack.ini" || name=="dfhooks_dfru.dll") {
                    if(installed) continue;
                    return "Найдена другая установка DFHack или DF-RU.\n"+name;
                }
                advice="Отключите модуль в менеджере модов или по инструкции его автора.";
                return "Обнаружен сторонний модуль "+name+".";
            }
            if(!installed && File.Exists(fs.Resolve("hack/dfhack.dll")))
                return "В папке игры уже есть DFHack.\nhack/dfhack.dll";
            return "";
        }
        internal Report Inspect() {
            ReportToUi(1,"Проверяю папку игры");
            var r=new Report(Mode.Clean,fs.Root,"");
            r.Token=fs.Hash(Files.State);
            r.Dfint=File.Exists(fs.Resolve("dfhooks_dfint.dll")) || File.Exists(fs.Resolve("dfhooks_dfint.ini"));
            r.Compatible=Steam.Matches(fs.Root) && fs.Hash(Package.Game)==Package.ExeSum;
            if(fs.Hash(Files.Journal)!="-") {
                r.Mode=Mode.Interrupted;
                r.Reason="Нужно завершить восстановление файлов. Игра должна быть закрыта.";
                return r;
            }
            if(!r.Compatible) {
                r.Mode=Mode.Unsupported;
                r.Reason="Выберите Dwarf Fortress "+Package.Version+" для Windows x64.\nНужна сборка Steam "+Package.Build+".";
                return r;
            }
            string advice;
            string conflict=CheckHooks(r.Managed,out advice);
            if(conflict!="") {r.Mode=Mode.Conflict; r.Reason=conflict; r.Advice=advice; return r;}
            if(!r.Managed) {
                foreach(var e in pack.Entries.Values.Where(e=>e.Kind=="patch")) {
                    if(fs.Hash(e.Path)!=e.Source) {
                        r.Mode=Mode.Conflict;
                        r.Reason="Файл игры отличается от оригинала.\n"+e.Path;
                        r.Advice="Сохраните копии своих изменений. В Steam откройте свойства игры, выберите «Установленные файлы» и проверьте целостность файлов. Сверьте версию игры после проверки.";
                        break;
                    }
                }
            } else {
                Ledger state=Ledger.Read(fs.Read(Files.State));
                r.Mode=state.Key==pack.Id ? Mode.Installed : Mode.Update;
                int i=0;
                foreach(var row in state.Rows.Values) {
                    ReportToUi(10+85*(i++)/state.Rows.Count,"Проверяю перевод");
                    if(row.Before!="-" && row.Before!=row.After) {
                        Check.Require(fs.Hash(Files.Object(row.Before))==row.Before,
                            "Отсутствует резервная копия файла "+row.Name+". Проверьте папку "+Files.Storage+".");
                    }
                    var cur=fs.Hash(row.Name);
                    if(cur!=row.After && !(row.Name=="dfhack-config/overlay.json" && cur!="-")) r.Changed++;
                }
                if(r.Mode==Mode.Installed && state.Rows.Count!=pack.Entries.Count) r.Changed++;
                if(r.Changed>0 && r.Mode!=Mode.Update) r.Mode=Mode.Repair;
            }
            ReportToUi(100,"Проверка завершена");
            return r;
        }

        // All original bytes and the complete undo journal are durable before the first replacement.
        internal string Execute(Report seen, bool uninstall) {
            bool owner;
            using(var single=new Mutex(true,MutexName,out owner)) {
                Check.Require(owner,"Другая установка уже выполняется.");
                try {
                    Check.Require(!Steam.InGame(),Relaunch);
                    Check.Require(String.Equals(fs.Root,seen.Path,StringComparison.OrdinalIgnoreCase),
                                   "Папка игры изменилась. Повторите проверку.");
                    if(seen.Mode==Mode.Interrupted) {
                        if(fs.Hash(Files.Journal)!="-") Recover();
                        return "Восстановление завершено";
                    }
                    Check.Require(seen.Token==fs.Hash(Files.State) && fs.Hash(Files.Journal)=="-",
                        "Состояние установки изменилось. Повторите проверку.");
                    if(!uninstall) {
                        Check.Require(seen.Mode==Mode.Clean || seen.Mode==Mode.Repair || seen.Mode==Mode.Update,
                            "Сначала проверьте установку.");
                        Check.Require(Steam.Matches(fs.Root) && fs.Hash(Package.Game)==Package.ExeSum,
                            "Игра обновилась. Установка остановлена.");
                        string advice;
                        string conflict=CheckHooks(seen.Managed,out advice);
                        Check.Require(conflict=="",conflict);
                        Check.Require(seen.Dfint || (fs.Hash("dfhooks_dfint.dll")=="-" && fs.Hash("dfhooks_dfint.ini")=="-"),
                                      "Обнаружен другой русификатор. Повторите проверку.");
                    } else Check.Require(seen.Managed,"Перевод не установлен.");
                    return Commit(seen,uninstall);
                } finally { single.ReleaseMutex(); }
            }
        }

        private string Commit(Report seen,bool uninstall) {
            var old=seen.Managed ? Ledger.Read(fs.Read(Files.State)) : new Ledger("-","-");
            string id=Guid.NewGuid().ToString("N");
            var next=new Ledger(pack.Id,id);
            if(!uninstall) next.Folders.UnionWith(old.Folders);
            var buffer=new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase);
            var edits=new List<Record>();
            var keep=new List<Record>();
            var keys=new SortedSet<string>(old.Rows.Keys,StringComparer.OrdinalIgnoreCase);
            if(!uninstall) keys.UnionWith(pack.Entries.Keys);
            int i=0;
            foreach(string k in keys) {
                ReportToUi(2+28*(i++)/keys.Count,uninstall?"Проверяю резервные копии":"Проверяю файлы перевода");
                Record was;
                old.Rows.TryGetValue(k,out was);
                var actual=fs.Hash(k);
                string original=was==null ? actual : was.Before;
                Entry entry;
                pack.Entries.TryGetValue(k,out entry);
                byte[] bytes=null;
                string dest;
                if(uninstall || entry==null) {
                    if(was==null || original==actual || was.Before==was.After) continue;
                    if(actual!="-" && actual!=was.After) {
                        // Never overwrite a mod, Steam refresh or a user edit during removal.
                        keep.Add(new Record(k,original,actual));
                        continue;
                    }
                    dest=original;
                    bytes=fs.Backup(dest);
                } else {
                    if(entry.Kind=="off" && actual!="-" && was!=null && actual!=was.Before)
                        original=actual;
                    dest=entry.Target;
                    byte[] baseBytes=null;
                    if(entry.Kind=="patch") {
                        Check.Require(original==entry.Source,"Изменён исходный файл "+k+". Проверьте версию игры.");
                        baseBytes=original==actual ? fs.Read(k) : fs.Backup(original);
                    }
                    if(entry.Config && was!=null && actual!="-") {
                        next.Add(k,original,was.After); continue;
                    }
                    next.Add(k,original,dest);
                    if(actual==dest) continue;
                    bytes=pack.Expand(entry,baseBytes);
                    if(was!=null && actual!="-" && actual!=was.After && actual!=original) {
                        keep.Add(new Record(k,actual,dest));
                    }
                }
                if(actual==dest) continue;
                if(!uninstall && bytes!=null) fs.TrackFolders(next,k);
                buffer.Add(k,bytes);
                edits.Add(new Record(k,actual,dest));
            }
            byte[] state=uninstall ? null : next.Serialize();
            var journal=new Ledger(seen.Token,uninstall?"-":Check.Sum(state));
            journal.Folders.UnionWith(old.Folders);
            journal.Folders.UnionWith(next.Folders);
            foreach(var edit in edits) journal.Add(edit.Name,edit.Before,edit.After);
            var required=next.Rows.Values.Where(x=>x.Before!=x.After).Select(x=>x.Before).Concat(keep.Select(x=>x.Before)).ToList();
            var disposable=old.Rows.Values.Concat(edits).Select(x=>x.Before).ToList();
            i=0;
            foreach(var edit in edits) {
                ReportToUi(30+15*(i++)/edits.Count,"Сохраняю заменяемые файлы");
                fs.Keep(edit.Name,edit.Before);
            }
            if(keep.Count>0) {
                var log=new Ledger(pack.Id,id);
                foreach(var rec in keep) log.Add(rec.Name,rec.Before,rec.After);
                fs.Write(Files.Storage+"/kept-"+id+".tsv",log.Serialize(),"-");
            }
            Check.Require(!Steam.InGame(),Relaunch);
            Check.Require(fs.Hash(Files.State)==seen.Token,"Файлы установки изменились. Повторите проверку.");
            fs.Write(Files.Journal,journal.Serialize(),"-");
            try {
                i=0;
                foreach(var edit in edits) {
                    ReportToUi(45+50*i/edits.Count,uninstall?"Возвращаю исходные файлы":"Устанавливаю перевод");
                    if(i%100==0) Check.Require(!Steam.InGame(),Relaunch);
                    fs.Write(edit.Name,buffer[edit.Name],edit.Before);
                    Check.Require(fs.Hash(edit.Name)==edit.After,"Не удалось проверить "+edit.Name);
                    i++;
#if TESTING
                    if(AfterWrite!=null) AfterWrite(i);
#endif
                }
                ReportToUi(96,"Завершаю проверку");
                Check.Require(uninstall || fs.Hash(Package.Game)==Package.ExeSum,"Во время установки изменилась версия игры.");
                fs.Write(Files.State,state,seen.Token);
            } catch(Exception error) {
                try { Recover(); }
                catch(Exception recovery) {
                    throw new IOException("Операция прервана. Нажмите «Восстановить» после устранения ошибки.\n"+recovery.Message,error);
                }
                throw;
            }
            fs.Write(Files.Journal,null,Check.Sum(journal.Serialize()));
            fs.Prune(disposable,required);
            if(uninstall) fs.EmptyCreated(old.Folders,pack);
            ReportToUi(100,"Готово");
            if(keep.Count>0) return uninstall ? "Изменённые сторонние файлы оставлены на месте" :
                "Предыдущие изменения сохранены в "+Files.Storage;
            return uninstall?"Перевод удалён. Исходные файлы восстановлены":"Русский перевод установлен";
        }

        private void Recover() {
            byte[] data=fs.Read(Files.Journal);
            var pending=Ledger.Read(data);
            string state=fs.Hash(Files.State);
            Check.Require(state==pending.Key || state==pending.Tag,
                "Состояние файлов изменилось. Сохраните папку "+Files.Storage+" и проверьте установку.");
            if(state!=pending.Tag) {
                var undo=new List<Record>();
                foreach(Record edit in pending.Rows.Values.Reverse()) {
                    string actual=fs.Hash(edit.Name);
                    if(actual==edit.Before) continue;
                    Check.Require(actual==edit.After,"Не буду стирать стороннее изменение в "+edit.Name);
                    if(edit.Before!="-") fs.Backup(edit.Before);
                    undo.Add(edit);
                }
                int i=0;
                foreach(var edit in undo) {
                    ReportToUi(5+90*(i++)/undo.Count,"Отменяю прерванную операцию");
                    fs.Write(edit.Name,fs.Backup(edit.Before),edit.After);
                    Check.Require(fs.Hash(edit.Name)==edit.Before,"Ошибка при восстановлении "+edit.Name);
                }
            }
            fs.Write(Files.Journal,null,Check.Sum(data));
            var preserve=new List<string>();
            if(state!="-") {
                var installed=Ledger.Read(fs.Read(Files.State));
                preserve.AddRange(installed.Rows.Values.Select(r=>r.Before));
                pending.Folders.ExceptWith(installed.Folders);
            }
            fs.Prune(pending.Rows.Values.Select(r=>r.Before),preserve);
            fs.EmptyCreated(pending.Folders,pack);
        }
    }
}
