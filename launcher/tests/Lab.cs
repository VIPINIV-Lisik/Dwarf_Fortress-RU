using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Diagnostics;
using System.IO.Compression;
using System.Threading;

namespace FortressRu {
    // This separate binary is never packed into the launcher. Its write operations are
    // limited to test fixtures below test-output in this working tree.
    internal static class Lab {
        static void Assert(bool ok,string message) {
            if(!ok) throw new Exception(message);
        }
        static void Reject(Action run,string label) {
            bool refused=false;
            try {run();} catch(Exception e) { Console.WriteLine("Expected "+label+": "+e.Message.Split('\n')[0]); refused=true; }
            Assert(refused,"Expected rejection: "+label);
        }
        static string At(string root,string file) {return Path.Combine(root,file);}
        static void Fixture(string root,string game, bool existing,Package pkg) {
            Assert(!Directory.Exists(root),"Expected new fixture "+root);
            Directory.CreateDirectory(root);
            Action<string> copy=name=>{
                var dst=At(root,name);
                Directory.CreateDirectory(Path.GetDirectoryName(dst));
                File.Copy(At(game,name),dst);
            };
            copy(Package.Game);
            foreach(var e in pkg.Entries.Values)
                if(e.Kind=="patch") copy(e.Path);
            if(existing) {
                foreach(string k in new[]{"dfhooks.dll","dfhooks_dfint.dll"}) {
                    if(File.Exists(At(game,k))) copy(k); else File.WriteAllText(At(root,k),"legacy");
                }
                File.WriteAllText(At(root,"dfhooks_dfint.ini"),"original test adapter");
            }
            foreach(string k in new[]{"save/region777/world.sav","prefs/init.txt","mods/test/keep.txt",
                                      "dfint-data/keep.ini","data/installed_mods/test/info.txt","user-settings.txt"}) {
                Directory.CreateDirectory(Path.GetDirectoryName(At(root,k)));
                File.WriteAllText(At(root,k),"Fixture only, do not overwrite. "+k);
            }
            string apps=Path.GetDirectoryName(Path.GetDirectoryName(root));
            File.WriteAllText(Steam.Acf(root),"\"AppState\"\n{\n\"appid\" \"975370\"\n\"installdir\" \"Dwarf Fortress\"\n\"buildid\" \"27449225\"\n}\n");
            var paths=Snapshot(root);
            File.WriteAllLines(At(apps,"baseline.txt"),paths);
            File.WriteAllLines(At(apps,"dirs.txt"),Directory.GetDirectories(root,"*",SearchOption.AllDirectories).OrderBy(n=>n));
        }
        static string[] Snapshot(string root) {
            return Directory.GetFiles(root,"*",SearchOption.AllDirectories)
                .Select(p=>p.Substring(root.Length+1)+"\t"+Check.FileSum(p)).OrderBy(v=>v).ToArray();
        }
        static void Baseline(string root) {
            var initial=File.ReadAllLines(At(Path.GetDirectoryName(Steam.Acf(root)),"baseline.txt"));
            var now=Snapshot(root);
            Assert(initial.SequenceEqual(now),"Different payload: "+string.Join(", ",now.Except(initial).Concat(initial.Except(now)).Take(5)));
            var dirfile=At(Path.GetDirectoryName(Steam.Acf(root)),"dirs.txt");
            if(File.Exists(dirfile)) {
                var folders=Directory.GetDirectories(root,"*",SearchOption.AllDirectories).OrderBy(n=>n);
                var expected=File.ReadAllLines(dirfile);
                Assert(expected.SequenceEqual(folders),"Directory delta: "+string.Join(" ",folders.Except(expected).Take(4)));
            }
            Console.WriteLine("Byte equality after removal: "+initial.Length+" original files");
        }
        static void Installed(string root,Installer engine, Package pkg) {
            var r=engine.Inspect();
            Assert(r.Mode==Mode.Installed && r.Changed==0 && !r.Dfint, "Install not complete "+r.Mode);
            Assert(!Directory.Exists(At(root,"Game")) && !File.Exists(At(root,"prefs/portable.txt")), "Separate game or portable flag");
            Assert(!Directory.GetFiles(root,Package.Game,SearchOption.AllDirectories).Skip(1).Any(), "Executable duplicated");
            Assert(Check.FileSum(At(root,Package.Game))==Package.ExeSum,"Game hash changed");
            foreach(string k in new[]{"save/region777/world.sav","prefs/init.txt","mods/test/keep.txt","dfint-data/keep.ini"})
                Assert(File.ReadAllText(At(root,k)).EndsWith(k),"User data changed "+k);
            foreach(var e in pkg.Entries.Values)
                Assert(Check.FileSum(At(root,e.Path))==e.Target,"Bad overlay file "+e.Path);
            Assert(!Directory.GetFiles(At(root,Files.Storage),"*.exe",SearchOption.AllDirectories).Any(),"Game backup");
            Console.WriteLine("Installed, "+pkg.FileCount+" payload entries verified");
        }
        static void UiTest(string root,Package pack,Installer engine) {
            System.Threading.SynchronizationContext.SetSynchronizationContext(
                new System.Windows.Threading.DispatcherSynchronizationContext(System.Windows.Threading.Dispatcher.CurrentDispatcher));
            using(var src=Check.Resource("icon")) {
                var image=System.Windows.Media.Imaging.BitmapFrame.Create(src,
                    System.Windows.Media.Imaging.BitmapCreateOptions.None,System.Windows.Media.Imaging.BitmapCacheOption.OnLoad);
                Assert(image.PixelHeight>0,"Icon failed to load");
            }
            var view=new View(pack,null);
            // Catch a silent Windows fallback if the font resource or its URI changes.
            var sample=new System.Windows.Controls.TextBlock {
                FontFamily=((System.Windows.Controls.TextBlock)view.Root.FindName("Location")).FontFamily,
                FontSize=24,Text="Ёёоп «DF-RU»"
            };
            sample.Measure(new System.Windows.Size(double.PositiveInfinity,double.PositiveInfinity));
            Assert(Math.Abs(sample.DesiredSize.Width-16*sample.Text.Length)<1,"Expected 8x12 tiles at double size");
            Func<string,System.Windows.Controls.Button> button=k=>(System.Windows.Controls.Button)view.Root.FindName(k);
            Func<string,string> label=k=>((System.Windows.Controls.TextBlock)view.Root.FindName(k)).Text;
            Func<bool> modal=()=>((System.Windows.Controls.Grid)view.Root.FindName("Shade")).Visibility==System.Windows.Visibility.Visible;
            Action<string> click=k=>{
                Assert(button(k).IsEnabled,"Disabled control "+k);
                button(k).RaiseEvent(new System.Windows.RoutedEventArgs(System.Windows.Controls.Button.ClickEvent));
            };
            Func<bool> working=()=>((System.Windows.Controls.StackPanel)view.Root.FindName("Working")).Visibility==System.Windows.Visibility.Visible;
            Action wait=()=>{
                var stop=Stopwatch.StartNew();
                while(working() && stop.Elapsed.TotalSeconds<90) {
                    var frame=new System.Windows.Threading.DispatcherFrame();
                    System.Windows.Threading.Dispatcher.CurrentDispatcher.BeginInvoke(System.Windows.Threading.DispatcherPriority.Background,
                         new Action(()=>frame.Continue=false));
                    System.Windows.Threading.Dispatcher.PushFrame(frame);
                    Thread.Sleep(10);
                }
                Assert(!working(),"UI operation hung");
                Console.WriteLine(label("StateTitle")+(modal()?" / "+label("DialogTitle")+": "+label("DialogText").Split('\n')[0]:""));
            };
            view.Scan(root,false);wait();
            Assert(!modal() && label("PrimaryText")=="Установить перевод","UI scan");
            click("Help");Assert(modal() && label("DialogTitle").Contains("переводе"),"About screen");click("Confirm");
            click("Primary");
            Assert(modal() && label("DialogText").Contains("DFINT") && !button("Remove").IsEnabled,"Confirm legacy installation");
            click("Cancel");Baseline(root);
            click("Primary");click("Confirm");wait();
            Assert(!modal() && label("PrimaryText")=="Играть через Steam","UI install");
            Installed(root,engine,pack);
            click("Verify");wait();Assert(label("StateTitle")=="Проверка пройдена","UI verify");
            click("Remove");Assert(modal() && button("Confirm").Style==view.Root.FindResource("Danger"),"Removal warning");
            click("Cancel");Installed(root,engine,pack);
            click("Help");Assert(button("Confirm").Style==view.Root.FindResource("Accept"),"Removal style leaked into Help");click("Confirm");
            Console.WriteLine("Confirming uninstall");
            click("Remove");click("Confirm");wait();Assert(modal() && label("DialogTitle")=="Готово","Uninstall status");
            click("Confirm");
            Baseline(root);
        }
        static void UpdateTest(string root,Package pack,Installer engine) {
            var bytes=new MemoryStream();
            const string key="df-ru/phrases.txt", added="df-ru/new-file.txt", removed="df-ru/short_ui.txt";
            // Simulate a later package that edits a dictionary, adds one file and retires another.
            var changed=Check.Utf8("Тест изменённого словаря");
            using(var old=new ZipArchive(Check.Resource("package"),ZipArchiveMode.Read,false))
            using(var z=new ZipArchive(bytes,ZipArchiveMode.Create,true)) {
                foreach(var e in old.Entries) {
                    if(e.FullName=="files/"+removed) continue;
                    using(var s=e.Open())
                    using(var output=z.CreateEntry(e.FullName,CompressionLevel.Fastest).Open()) {
                        if(e.FullName=="manifest.tsv") {
                            string manifest="";
                            foreach(string line in Check.Lines(Check.Read(s))) {
                                if(line.EndsWith("\t"+removed) || line.EndsWith("\t"+key)) continue;
                                manifest+=line+"\n";
                            }
                            foreach(string k in new[]{key,added})
                                manifest+="put\t-\t"+Check.Sum(changed)+"\t"+changed.Length+"\t"+k+"\n";
                            var m=Check.Utf8(manifest);
                            output.Write(m,0,m.Length);
                        } else if(e.FullName=="files/"+key) output.Write(changed,0,changed.Length);
                        else s.CopyTo(output);
                    }
                }
                using(var output=z.CreateEntry("files/"+added).Open()) output.Write(changed,0,changed.Length);
            }
            bytes.Position=0;
            using(var replacement=new Package(bytes)) {
                engine.Execute(engine.Inspect(),false);
                var other=new Installer(replacement,root,null);
                var ready=other.Inspect();
                Assert(ready.Mode==Mode.Update,"Package revision not detected");
                other.Execute(ready,false);
                var check=other.Inspect();
                Assert(check.Mode==Mode.Installed && File.Exists(At(root,added)) &&
                       !File.Exists(At(root,removed)) && Check.FileSum(At(root,key))==Check.Sum(changed),"Update incomplete");
                other.Execute(check,true);
                Baseline(root);
            }
        }
        static void Tests(string op,string root,string game,Package pack) {
            if(op.StartsWith("prepare")) {
                Fixture(root,game,op!="prepare-clean",pack);
                var apps=Path.GetDirectoryName(Steam.Acf(root));
                string lib=Path.GetDirectoryName(apps);
                Assert(Steam.FromLibrary(lib)==root && Steam.Matches(root),"Steam manifest path");
                var vdf=At(apps,"libraryfolders.vdf");
                File.WriteAllText(vdf,"\"libraryfolders\"\n{\n\"0\" {\n\"path\" \""+lib.Replace("\\","\\\\")+"\"\n}\n}");
                Assert(Steam.Libraries(lib).Last()==lib,"Steam VDF libraries");
                Console.WriteLine("Steam fixture created");return;
            }
            Installer engine=new Installer(pack,root,null);
            Report r=engine.Inspect();
            Console.WriteLine("Begin "+op+" "+r.Mode+", DFINT="+r.Dfint);
            if(op=="upgrade") {
                // This operation takes a previous language package in argument
                // three. The fixture has already been prepared from the game.
                Assert(r.Mode==Mode.Clean,r.Reason);
                using(var old=new Package(File.OpenRead(game))) {
                    Assert(old.Id!=pack.Id,"Expected a different previous package");
                    var previous=new Installer(old,root,null);
                    previous.Execute(previous.Inspect(),false);
                    Installed(root,previous,old);
                    var ready=engine.Inspect();
                    Assert(ready.Mode==Mode.Update,"Installed release not detected");
                    engine.Execute(ready,false);
                    Installed(root,engine,pack);
                    engine.Execute(engine.Inspect(),true);
                    Baseline(root);
                    Console.WriteLine("Upgrade and rollback verified: "+old.Id+" -> "+pack.Id);
                }
            }
            else if(op=="ui") UiTest(root,pack,engine);
            else if(op=="update") UpdateTest(root,pack,engine);
            else if(op=="install") {
                Assert(r.Mode==Mode.Clean,r.Reason);
                engine.Execute(r,false); Installed(root,engine,pack);
            } else if(op=="uninstall") {
                Assert(r.Managed,"Not managed");
                engine.Execute(r,true);Baseline(root);
            } else if(op=="remove-smoke") {
                Assert(r.Managed,"Not managed");
                Console.WriteLine("After game: "+r.Mode+" changed "+r.Changed);
                engine.Execute(r,true);
            } else if(op=="crash" || op=="crash-delete") {
                engine.AfterWrite=n=>{if(n==56) Environment.Exit(82);};
                engine.Execute(r,op=="crash-delete");
                throw new Exception("Test did not simulate interruption.");
            } else if(op=="recover") {
                Assert(r.Mode==Mode.Interrupted,"No pending journal");
                engine.Execute(r,false);
                if(engine.Inspect().Mode==Mode.Clean) Baseline(root); else Installed(root,engine,pack);
            } else if(op=="resilience") {
                Assert(r.Mode==Mode.Clean,r.Reason);
                engine.AfterWrite=n=>{if(n==219) throw new IOException("injected-stop");};
                Reject(()=>engine.Execute(r,false),"injected failure");
                engine.AfterWrite=null;
                Baseline(root);
                var file=At(root,"data/init/globals.lua");
                var data=File.ReadAllBytes(file);
                File.WriteAllText(file,"edited");
                var modified=engine.Inspect();
                Assert(modified.Mode==Mode.Conflict && modified.Reason.Contains("globals.lua") &&
                    modified.Advice.Contains("целостность"),"External mod check");
                Reject(()=>engine.Execute(r,false),"base file mismatch");
                File.WriteAllBytes(file,data);
                File.WriteAllText(At(root,"dfhooks_other.dll"),"test");
                var hook=engine.Inspect();
                Assert(hook.Mode==Mode.Conflict && hook.Reason.Contains("dfhooks_other.dll") &&
                    hook.Advice.Contains("менеджере модов"),"Unexpected hook");
                File.Delete(At(root,"dfhooks_other.dll"));
                File.WriteAllText(At(root,"dfhooks_dfhack.ini"),"test");
                var duplicate=engine.Inspect();
                Assert(duplicate.Mode==Mode.Conflict && duplicate.Reason.Contains("dfhooks_dfhack.ini") &&
                    duplicate.Advice.Contains("DFHack"),"Existing DFHack");
                File.Delete(At(root,"dfhooks_dfhack.ini"));
                var acf=Steam.Acf(root);var original=File.ReadAllBytes(acf);
                File.WriteAllText(acf,File.ReadAllText(acf).Replace("27449225","99999999"));
                var future=engine.Inspect();
                Assert(future.Mode==Mode.Unsupported && future.Reason.Contains(Package.Version) &&
                    future.Reason.Contains(Package.Build),"Future Steam build");
                Reject(()=>engine.Execute(r,false),"new Steam build");
                File.WriteAllBytes(acf,original);
                var exe=At(root,Package.Game);
                using(var s=new FileStream(exe,FileMode.Append)) s.WriteByte(42);
                Assert(engine.Inspect().Mode==Mode.Unsupported,"Modified executable");
                using(var s=new FileStream(exe,FileMode.Open)) s.SetLength(s.Length-1);
                var fs=new Files(root);
                Reject(()=>fs.Resolve("../save/region1"),"path escape");
                Reject(()=>fs.Resolve("data/..\\save"),"backslash escape");
                Assert(!Package.Allowed("prefs/init.txt") && !Package.Allowed("../save/test") && !Package.Allowed(Package.Game),"Manifest allow-list");
                Baseline(root);
            } else if(op=="repair") {
                Installed(root,engine,pack);
                File.Delete(At(root,"df-ru/phrases.txt"));
                File.Copy(At(game,"data/credits.txt"),At(root,"data/credits.txt"),true);
                var bad=engine.Inspect();
                Assert(bad.Mode==Mode.Repair && bad.Changed==2,"Repair classification failed");
                engine.Execute(bad,false);
                Installed(root,engine,pack);
                string state=At(root,Files.State);
                var b=File.ReadAllBytes(state);
                File.WriteAllText(state,"bad");
                Reject(()=>engine.Inspect(),"corrupt state");
                File.WriteAllBytes(state,b);
                var previous=Ledger.Read(b);
                previous.Key=new string('a',64);
                File.WriteAllBytes(state,previous.Serialize());
                var update=engine.Inspect();
                Assert(update.Mode==Mode.Update,"Not marked as update");
                engine.Execute(update,false);
                Installed(root,engine,pack);
            } else if(op=="external") {
                string name=At(root,"data/credits.txt");
                File.WriteAllText(name,"A new file from Steam");
                engine.Execute(r,true);
                Assert(File.ReadAllText(name)=="A new file from Steam","External edit clobbered");
                Console.WriteLine("External update left intact");
            } else throw new Exception("Unknown test command.");
        }
        [STAThread] public static int Main(string[] args) {
            Console.OutputEncoding=Encoding.UTF8;
            try {
                if(args.Length==3 && args[0]=="preview") {
                    string dir=Path.GetFullPath(At(AppDomain.CurrentDomain.BaseDirectory,"../test-output"));
                    Directory.CreateDirectory(dir);
                    using(var pack=new Package()) {
                        var v=new View(pack,null);
                        string path=@"C:\Program Files (x86)\Steam\steamapps\common\Dwarf Fortress";
                        var r=new Report(Mode.Clean,path,""){Compatible=true,Dfint=true};
                        v.Render(At(dir,"main.png"),r,"");
                        v.Render(At(dir,"confirm.png"),r,"confirm");
                        v.Render(At(dir,"progress.png"),r,"progress");
                        v.Render(At(dir,"about.png"),r,"about");
                        r.Dfint=false;
                        v.Render(At(dir,"clean.png"),r,"");
                        r.Mode=Mode.Installed;r.Token=new string('a',64);
                        v.Render(At(dir,"installed.png"),r,"");
                        v.Render(At(dir,"remove.png"),r,"remove");
                        r.Mode=Mode.Update;
                        v.Render(At(dir,"update.png"),r,"");
                        r.Mode=Mode.Repair;
                        v.Render(At(dir,"repair.png"),r,"");
                        r.Mode=Mode.Interrupted;
                        r.Reason="Нужно завершить восстановление файлов. Игра должна быть закрыта.";
                        v.Render(At(dir,"interrupted.png"),r,"");
                        v.Render(At(dir,"missing.png"),new Report(Mode.Missing,null,""),"");
                        var other=@"D:\Игры\Моя библиотека Steam\Стратегии\Дополнительная библиотека\steamapps\common\Dwarf Fortress";
                        v.Render(At(dir,"unsupported.png"),new Report(Mode.Unsupported,other,
                            "Выберите Dwarf Fortress "+Package.Version+" для Windows x64.\nНужна сборка Steam "+Package.Build+"."),"");
                        r.Mode=Mode.Conflict;r.Compatible=false;
                        r.Reason="Файл игры отличается от оригинала.\ndata/vanilla/vanilla_procedural/scripts/generators/interactions/disturbance.lua";
                        v.Render(At(dir,"conflict.png"),r,"");
                        r.Reason="Не удалось проверить файлы.\n\n"+string.Join("\n",Enumerable.Range(1,24).Select(n=>"Файл "+n+" — проверка не завершена."));
                        v.Render(At(dir,"details.png"),r,"confirm");
                    }
                    Console.WriteLine("Rendered WPF states"); return 0;
                }
                string fixtures=Path.GetFullPath(At(AppDomain.CurrentDomain.BaseDirectory,"../test-output"));
                Assert(args.Length==3 && System.Text.RegularExpressions.Regex.IsMatch(args[1],@"^[A-Za-z0-9_-]+$"),"Arguments");
                string root=Path.Combine(fixtures,args[1],"steamapps","common","Dwarf Fortress");
                for(string p=root;p!=null;p=Path.GetDirectoryName(p))
                    if(Directory.Exists(p)) Assert((File.GetAttributes(p)&FileAttributes.ReparsePoint)==0,"Refuse redirected fixture path");
                using(var pack=new Package()) Tests(args[0],root,Path.GetFullPath(args[2]),pack);
                Console.WriteLine("PASS "+args[0]); return 0;
            } catch(Exception e) {Console.WriteLine(e);return 1;}
        }
    }
}
