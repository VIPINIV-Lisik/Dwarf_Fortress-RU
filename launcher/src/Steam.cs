using System;
using System.IO;
using Microsoft.Win32;
using System.Linq;
using System.Collections.Generic;
using System.Text;
using System.Text.RegularExpressions;
using System.Diagnostics;

namespace FortressRu {
    internal static class Steam {
        internal static string Manifest(string path, string key) {
            if(!File.Exists(path)) return "";
            var m=Regex.Match(File.ReadAllText(path,Encoding.UTF8),"\""+Regex.Escape(key)+"\"\\s*\"([^\"\\r\\n]+)\"",RegexOptions.IgnoreCase);
            return m.Success ? m.Groups[1].Value : "";
        }
        internal static string Acf(string root) {
            return Path.GetFullPath(Path.Combine(root,"..","..","appmanifest_"+Package.AppId+".acf"));
        }
        internal static IEnumerable<string> Libraries(string location) {
            if(string.IsNullOrWhiteSpace(location) || !Directory.Exists(location)) yield break;
            yield return location;
            string file=Path.Combine(location,"steamapps","libraryfolders.vdf");
            if(!File.Exists(file)) yield break;
            var text=File.ReadAllText(file,Encoding.UTF8);
            foreach(Match m in Regex.Matches(text,"\"(?:path|[0-9]+)\"\\s*\"([a-zA-Z]:[\\\\/][^\"\\r\\n]+)\"",RegexOptions.IgnoreCase))
                yield return m.Groups[1].Value.Replace(@"\\",@"\");
        }
        internal static string FromLibrary(string lib) {
            string apps=Path.Combine(lib,"steamapps");
            string manifest=Path.Combine(apps,"appmanifest_"+Package.AppId+".acf");
            string folder=Manifest(manifest,"installdir");
            if(folder.Length==0) folder="Dwarf Fortress";
            if(folder!=Path.GetFileName(folder) || folder==".." || folder==".") return null;
            string path=Path.GetFullPath(Path.Combine(apps,"common",folder));
            return File.Exists(Path.Combine(path,Package.Game)) ? path : null;
        }
        internal static string Find() {
            var roots=new List<string>();
            foreach(string k in new[]{@"HKEY_CURRENT_USER\Software\Valve\Steam",
                        @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam",
                        @"HKEY_LOCAL_MACHINE\SOFTWARE\Valve\Steam"}) {
                try { roots.Add(Registry.GetValue(k,k.Contains("CURRENT_USER")?"SteamPath":"InstallPath",null) as string); }
                catch(System.Security.SecurityException) {}
            }
            roots.Add(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86),"Steam"));
            var seen=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            string fallback=null;
            foreach(string loc in roots) {
                try {
                    foreach(string library in Libraries(loc)) {
                        if(!seen.Add(Path.GetFullPath(library))) continue;
                        string path=FromLibrary(library);
                        if(path==null) continue;
                        if(Manifest(Acf(path),"appid")==Package.AppId) return path;
                        if(fallback==null) fallback=path;
                    }
                } catch(IOException) {} catch(UnauthorizedAccessException) {} catch(ArgumentException) {}
            }
            return fallback;
        }
        internal static bool Matches(string root) {
            string manifest=Acf(root);
            if(!File.Exists(manifest)) return true;
            return Manifest(manifest,"appid")==Package.AppId &&
                Manifest(manifest,"installdir").Equals(Path.GetFileName(root),StringComparison.OrdinalIgnoreCase) &&
                Manifest(manifest,"buildid")==Package.Build;
        }
        internal static bool InGame() {
            var active=Process.GetProcessesByName("Dwarf Fortress");
            foreach(var p in active) p.Dispose();
            return active.Length!=0;
        }
        internal static void Launch(string root) {
            Check.Require(!InGame(),"Dwarf Fortress уже запущена.");
            Check.Require(Matches(root) && Check.FileSum(Path.Combine(root,Package.Game))==Package.ExeSum,
                "Версия игры изменилась. Проверьте установку перед запуском.");
            string manifest=Acf(root);
            if(File.Exists(manifest)) {
                Process.Start(new ProcessStartInfo("steam://rungameid/"+Package.AppId){UseShellExecute=true});
            } else {
                Process.Start(new ProcessStartInfo(Path.Combine(root,Package.Game)){WorkingDirectory=root,UseShellExecute=false});
            }
        }
    }
}
