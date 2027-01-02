using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Collections.Generic;
using System.Linq;

namespace FortressRu {
    internal static class Check {
        internal static void Require(bool good, string why) {
            if (!good) throw new InvalidDataException(why);
        }
        internal static string Hash(Stream stream) {
            using (var h=SHA256.Create())
                return BitConverter.ToString(h.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
        }
        internal static string Sum(byte[] bytes) {
            using(var stream=new MemoryStream(bytes,false)) return Hash(stream);
        }
        internal static string FileSum(string path) {
            try { using (var s=File.OpenRead(path)) return Hash(s); }
            catch(FileNotFoundException) { return "-"; }
            catch(DirectoryNotFoundException) { return "-"; }
        }
        internal static bool Digest(string hash) {
            return hash!=null && (hash=="-" || Regex.IsMatch(hash,@"\A[a-f0-9]{64}\z"));
        }
        internal static byte[] Read(Stream stream) {
            using(var buf=new MemoryStream()) { stream.CopyTo(buf); return buf.ToArray(); }
        }
        internal static byte[] Utf8(string s) { return new UTF8Encoding(false,true).GetBytes(s); }
        internal static string[] Lines(byte[] b) {
            return new UTF8Encoding(false,true).GetString(b).Split(new[]{'\n'},StringSplitOptions.RemoveEmptyEntries);
        }
        internal static Stream Resource(string name) {
            var stream=Assembly.GetExecutingAssembly().GetManifestResourceStream(name);
            if(stream==null) throw new InvalidDataException("Состав программы неполный. Загрузите лаунчер заново.");
            return stream;
        }
    }

    internal sealed class Entry {
        internal string Path, Kind, Source, Target;
        internal int Size;
        internal bool Config { get { return Path=="dfhack-config/overlay.json"; } }
    }

    internal sealed class Package : IDisposable {
        internal const string Game="Dwarf Fortress.exe";
        internal const string Version="53.18";
        internal const string Build="27449225";
        internal const string AppId="975370";
        internal const string Release="1.2.3";
        internal const string ExeSum="c96dc70f29d7dbeca8956694c94a59cb82606cb651b33ed235b6145fe4141deb";
        internal readonly SortedDictionary<string,Entry> Entries = new SortedDictionary<string,Entry>(StringComparer.OrdinalIgnoreCase);
        internal readonly string Id;
        internal readonly int FileCount;
        internal readonly long Size;
        private readonly ZipArchive archive;
        internal Package() : this(Check.Resource("package")) {}
        internal Package(Stream stream) {
            archive=new ZipArchive(stream,ZipArchiveMode.Read,false);
            var manifest=Data("manifest.tsv");
            Id=Check.Sum(manifest);
            foreach(string line in Check.Lines(manifest)) {
                string[] r=line.Split('\t');
                Check.Require(r.Length==5 && Check.Digest(r[1]) && Check.Digest(r[2]) && Allowed(r[4]),"Повреждён список файлов перевода.");
                var e=new Entry{Kind=r[0], Source=r[1],Target=r[2], Size=int.Parse(r[3]), Path=r[4]};
                Check.Require(e.Size>=0 && e.Size<=64000000 && (
                    (e.Kind=="off" && e.Target=="-" && e.Source=="-" && e.Path.StartsWith("dfhooks_dfint.")) ||
                    (e.Kind=="patch" && e.Source!="-" && e.Target!="-" && e.Path.StartsWith("data/")) ||
                    (e.Kind=="put" && e.Source=="-" && e.Target!="-")),"Неверная запись в пакете перевода.");
                Entries.Add(e.Path,e);
                if(e.Kind!="off") { FileCount++; Size+=e.Size; }
            }
            Check.Require(FileCount>0 && archive.Entries.Count==FileCount+1,"Неполный комплект перевода.");
        }
        internal static bool Allowed(string key) {
            if(string.IsNullOrEmpty(key) || key.Length>160 || !Regex.IsMatch(key,@"\A[a-zA-Z0-9_./+ ()-]+\z") ||
               key.Split('/').Any(s=>s.Length==0 || s=="." || s==".." || s.EndsWith(".") || s.EndsWith(" "))) return false;
            if(key.EndsWith(".exe",StringComparison.OrdinalIgnoreCase)) return false;
            return key.StartsWith("df-ru/") || key.StartsWith("hack/") ||
                   key.StartsWith("dfhack-config/init/") || key=="dfhack-config/overlay.json" ||
                   key.StartsWith("data/vanilla/") || key=="data/init/globals.lua" ||
                   key=="data/art/curses_640x300.png" || key=="data/credits.txt" ||
                   key=="dfhooks.dll" || key=="dfhooks_dfhack.ini" || key=="dfhooks_dfru.dll" ||
                   key=="dfhooks_dfint.dll" || key=="dfhooks_dfint.ini";
        }
        private byte[] Data(string name) {
            var f=archive.GetEntry(name);
            Check.Require(f!=null && f.Length<=64000000, "В пакете не найден файл "+name);
            using(var stream=f.Open()) return Check.Read(stream);
        }
        internal byte[] Expand(Entry item, byte[] original) {
            if(item.Kind=="off") return null;
            byte[] data=Data("files/"+item.Path);
            if(item.Kind=="patch") {
                Check.Require(original!=null && Check.Sum(original)==item.Source,
                    "Отличается исходный файл "+item.Path+". Проверьте целостность игры в Steam.");
                using(var input=new BinaryReader(new MemoryStream(data,false)))
                using(var result=new MemoryStream(item.Size)) {
                    while(input.BaseStream.Position<data.Length) {
                        int offset=input.ReadInt32(), len=input.ReadInt32();
                        Check.Require(len>0 && offset>=-1 && len<=item.Size-result.Length,"Повреждён патч "+item.Path);
                        if(offset==-1) {
                            Check.Require(data.Length-input.BaseStream.Position>=len,"Неполный патч.");
                            result.Write(input.ReadBytes(len),0,len);
                        } else {
                            Check.Require(offset<=original.Length-len,"Неправильная версия патча.");
                            result.Write(original,offset,len);
                        }
                    }
                    data=result.ToArray();
                }
            }
            Check.Require(data.Length==item.Size && Check.Sum(data)==item.Target,"Проверка пакета не пройдена. Файл "+item.Path);
            return data;
        }
        public void Dispose() { archive.Dispose(); }
    }
}
