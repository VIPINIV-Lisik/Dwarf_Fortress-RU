using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace FortressRu {
    // All paths here are relative to the selected game. No wildcard deletes or recursive moves.
    internal sealed class Files {
        internal readonly string Root;
        internal const string Storage=".df-ru-restore";
        internal const string State=Storage+"/state.tsv";
        internal const string Journal=Storage+"/pending.tsv";
        internal Files(string root) {
            Check.Require(!string.IsNullOrWhiteSpace(root) && Directory.Exists(root),"Укажите папку установленной игры.");
            Root=Path.GetFullPath(root).TrimEnd('\\','/');
            Check.Require(Root.Length>=3 && !Root.StartsWith(@"\\") && Root.IndexOf(':',2)<0,"Укажите локальную папку игры.");
            Check.Require(Root.Length<=155,"Укажите более короткий путь к игре, до 155 символов.");
            Safe(Root);
            Check.Require(File.Exists(Resolve(Package.Game)), "Здесь нет файла Dwarf Fortress.exe.");
        }
        private static void Safe(string path) {
            try {
                var a=File.GetAttributes(path);
                Check.Require((a&FileAttributes.ReparsePoint)==0, "В папке обнаружена файловая ссылка. Операция отменена.\n"+path);
            } catch(FileNotFoundException) {} catch(DirectoryNotFoundException) {}
        }
        internal string Resolve(string key) {
            Check.Require(!string.IsNullOrEmpty(key) && key.IndexOfAny(new[]{'\\',':','*','?','\0'})<0, "Неверный путь в списке файлов.");
            string current=Root;
            foreach(string part in key.Split('/')) {
                Check.Require(part.Length>0 && part!="." && part!=".." && !part.EndsWith(".") && !part.EndsWith(" "), "Неверное имя файла.");
                current=Path.Combine(current,part);
                Safe(current);
            }
            return current;
        }
        internal string Hash(string key) { return Check.FileSum(Resolve(key)); }
        internal byte[] Read(string key) { return File.ReadAllBytes(Resolve(key)); }
        internal static string Object(string id) {
            Check.Require(id!="-" && Check.Digest(id),"Повреждён индекс резервной копии.");
            return Storage+"/objects/"+id;
        }
        internal void Write(string key,byte[] content,string expected) {
            string file=Resolve(key);
            string parent=Path.GetDirectoryName(file);
            if(content==null) {
                Check.Require(Hash(key)==expected,"Файл изменился во время операции. "+key);
                if(expected!="-") File.Delete(file);
                return;
            }
            Directory.CreateDirectory(parent);
            string tmp=Path.Combine(parent,".ru-"+Guid.NewGuid().ToString("N").Substring(0,14));
            bool created=false;
            try {
                using(var stream=new FileStream(tmp,FileMode.CreateNew,FileAccess.Write,FileShare.None)) {
                    created=true;
                    stream.Write(content,0,content.Length);
                    stream.Flush(true);
                }
                Check.Require(Hash(key)==expected,"Файл изменился во время операции. "+key);
                if(expected=="-") File.Move(tmp,file);
                else File.Replace(tmp,file,null);
            } finally { if(created && File.Exists(tmp)) File.Delete(tmp); }
        }
        internal void Keep(string key,string hash) {
            if(hash=="-") return;
            string target=Object(hash);
            string present=Hash(target);
            if(present==hash) return;
            Check.Require(present=="-","Повреждена резервная копия. Установка остановлена.");
            byte[] data=Read(key);
            Check.Require(Check.Sum(data)==hash,"Файл изменился во время проверки. "+key);
            Write(target,data,"-");
            Check.Require(Hash(target)==hash,"Не удалось проверить сохранённую копию. "+key);
        }
        internal byte[] Backup(string hash) {
            if(hash=="-") return null;
            string key=Object(hash);
            Check.Require(File.Exists(Resolve(key)), "Не найден оригинал файла в резервной копии. Операция отменена.");
            byte[] b=Read(key);
            Check.Require(Check.Sum(b)==hash,"Не совпала контрольная сумма резервной копии.");
            return b;
        }
        internal void TrackFolders(Ledger next,string name) {
            for(int slash=name.LastIndexOf('/'); slash>0; slash=name.LastIndexOf('/')) {
                name=name.Substring(0,slash);
                if(!Directory.Exists(Resolve(name))) next.Folders.Add(name);
            }
        }
        internal void EmptyCreated(IEnumerable<string> names,Package pack) {
            foreach(var k in names.OrderByDescending(x=>x.Length)) {
                if(!pack.Entries.Keys.Any(n=>n.StartsWith(k+"/",StringComparison.Ordinal))) continue;
                try {
                    string path=Resolve(k);
                    if(Directory.Exists(path) && !Directory.EnumerateFileSystemEntries(path).Any()) Directory.Delete(path,false);
                } catch(IOException) {} catch(UnauthorizedAccessException) {}
            }
        }
        internal void Prune(IEnumerable<string> candidates,IEnumerable<string> retained) {
            var keep=new HashSet<string>(retained);
            // Retain original objects explicitly set aside for a third-party edit.
            foreach(var file in Directory.EnumerateFiles(Resolve(Storage),"kept-*.tsv",SearchOption.TopDirectoryOnly)) {
                try {
                    var extra=Ledger.Read(Read(Storage+"/"+Path.GetFileName(file)));
                    keep.UnionWith(extra.Rows.Values.Select(r=>r.Before));
                } catch(Exception) { return; }
            }
            foreach(string h in candidates.Distinct()) {
                if(h=="-" || keep.Contains(h)) continue;
                try {
                    string key=Object(h);
                    if(Hash(key)==h) File.Delete(Resolve(key));
                } catch(IOException) {} catch(UnauthorizedAccessException) {}
            }
            foreach(string k in new[]{Storage+"/objects",Storage}) {
                try {
                    var path=Resolve(k);
                    if(Directory.Exists(path) && !Directory.EnumerateFileSystemEntries(path).Any()) Directory.Delete(path,false);
                } catch(IOException) {} catch(UnauthorizedAccessException) {}
            }
        }
    }

    internal sealed class Record {
        internal string Name, Before, After;
        internal Record(string name, string before, string after) { Name=name; Before=before; After=after; }
    }

    internal sealed class Ledger {
        internal string Key, Tag;
        internal readonly SortedSet<string> Folders=new SortedSet<string>(StringComparer.Ordinal);
        internal readonly SortedDictionary<string,Record> Rows=new SortedDictionary<string,Record>(StringComparer.OrdinalIgnoreCase);
        internal Ledger(string key,string tag) { Key=key; Tag=tag; }
        internal void Add(string name,string before,string after) {
            Check.Require(Package.Allowed(name) && Check.Digest(before) && Check.Digest(after) && !Rows.ContainsKey(name),
                "Повреждён список заменённых файлов. Изменения остановлены.");
            Rows.Add(name,new Record(name,before,after));
        }
        internal byte[] Serialize() {
            var content=new StringBuilder("DFRU1\t"+Key+"\t"+Tag+"\n");
            foreach(string k in Folders) content.Append("+\t"+k+"\n");
            foreach(Record row in Rows.Values) content.Append(row.Before+"\t"+row.After+"\t"+row.Name+"\n");
            byte[] data=Check.Utf8(content.ToString());
            return Check.Utf8(Check.Sum(data)+"\n"+content);
        }
        internal static Ledger Read(byte[] data) {
            string[] lines=Check.Lines(data);
            Check.Require(lines.Length>=2 && lines.Length<20000,"Повреждён журнал установки.");
            var header=lines[1].Split('\t');
            Check.Require(header.Length==3 && header[0]=="DFRU1" && Check.Digest(header[1]) &&
                   (Check.Digest(header[2]) || Regex.IsMatch(header[2],@"^[a-f0-9]{32}$")),"Неизвестная версия журнала.");
            var result=new Ledger(header[1],header[2]);
            foreach(string line in lines.Skip(2)) {
                string[] r=line.Split('\t');
                if(r.Length==2 && r[0]=="+") {
                    Check.Require(Package.Allowed(r[1]+"/file") || r[1]=="data" || r[1]=="data/init" || r[1]=="data/art" || r[1]=="dfhack-config",
                                  "Неверная запись каталога.");
                    result.Folders.Add(r[1]); continue;
                }
                Check.Require(r.Length==3,"Повреждён журнал установки.");
                result.Add(r[2],r[0],r[1]);
            }
            Check.Require(data.SequenceEqual(result.Serialize()),"Контрольная сумма журнала не совпала. Изменения остановлены.");
            return result;
        }
    }
}
