using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Markup;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Shapes;
using Microsoft.Win32;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Threading;
using Path=System.IO.Path;

[assembly: AssemblyTitle("Dwarf Fortress · Русская локализация")]
[assembly: AssemblyDescription("Установка русской локализации в Dwarf Fortress для Steam")]
[assembly: AssemblyProduct("DF-RU для Steam")]
[assembly: AssemblyVersion("1.2.0.0")]
[assembly: AssemblyFileVersion("1.2.0.0")]

namespace FortressRu {
    internal sealed class View {
        internal readonly Grid Root;
        private readonly Window window;
        private readonly Package pack;
        private Report current;
        private bool busy;
        private Action confirm;
        private IInputElement lastFocus;
        private static readonly Visibility Visible=Visibility.Visible, Hidden=Visibility.Collapsed;
        private const string Download="M8,0 H14 V10 H20 L11,19 L2,10 H8 Z M0,17 H3 V21 H19 V17 H22 V24 H0 Z";
        private const string Play="M3,0 L22,12 L3,24 Z";
        private const string Folder="M0,4 L0,1 H7 L10,4 H20 V7 H4 L1,16 H0 Z M5,9 H23 L20,17 H2 Z";
        private const string Restore="M1,1 H5 V5 A10,10 0 1,1 0,15 H4 A6,6 0 1,0 8,8 H12 V12 H1 Z";
        private T At<T>(string name) where T:class {
            var c=Root.FindName(name) as T;
            if(c==null) throw new InvalidDataException("Нет элемента интерфейса "+name);
            return c;
        }
        private Button Btn(string name) {return At<Button>(name);}
        private TextBlock Text(string name) {return At<TextBlock>(name);}
        private static Brush Ink(string code) {return (Brush)new BrushConverter().ConvertFromString(code);}
        private static BitmapImage ImageFrom(string key) {
            using(var src=Check.Resource(key)) {
                var image=new BitmapImage();
                image.BeginInit();image.CacheOption=BitmapCacheOption.OnLoad;
                image.StreamSource=src;image.EndInit();
                image.Freeze(); return image;
            }
        }
        internal View(Package package, Window owner) {
            pack=package;window=owner;
            using(var xaml=Check.Resource("layout")) Root=(Grid)XamlReader.Load(xaml);
            At<Image>("Gate").Source=ImageFrom("art");
            At<Image>("Sigil").Source=ImageFrom("mark");
            Text("AppVersion").Text="DF-RU   "+Package.Release;
            Btn("Browse").Click+=delegate { Browse(); };
            Btn("Verify").Click+=delegate { Scan(current==null?null:current.Path,true); };
            Btn("Primary").Click+=delegate { Primary(); };
            Btn("Help").Click+=delegate { About(); };
            Btn("Remove").Click+=delegate { Remove(); };
            Btn("Confirm").Click+=delegate { Dismiss(true); };
            Btn("Cancel").Click+=delegate { Dismiss(false); };
            Btn("Min").Click+=delegate { if(window!=null) window.WindowState=WindowState.Minimized; };
            Btn("Close").Click+=delegate { if(window!=null) window.Close(); };
            At<Grid>("Header").MouseLeftButtonDown+=(sender,e)=>{
                if(window!=null && e.ButtonState==MouseButtonState.Pressed && !e.Handled) window.DragMove();
            };
            if(owner!=null) {
                owner.Closing+=(sender,e)=>{if(busy) e.Cancel=true;};
                owner.PreviewKeyDown+=(sender,e)=>{
                    if(e.Key==Key.Escape && At<Grid>("Shade").Visibility==Visible) {Dismiss(false); e.Handled=true;}
                    if(e.Key==Key.F5 && !busy && At<Grid>("Shade").Visibility!=Visible) {Scan(current==null?null:current.Path,true); e.Handled=true;}
                };
            }
        }
        private void ActionButton(string caption,string icon,bool enabled) {
            Btn("Primary").IsEnabled=enabled;
            Text("PrimaryText").Text=caption;
            At<System.Windows.Shapes.Path>("PrimaryIcon").Data=Geometry.Parse(icon);
            System.Windows.Automation.AutomationProperties.SetName(Btn("Primary"),caption);
        }
        private void Busy(bool on) {
            busy=on;
            Btn("Primary").Visibility=on?Hidden:Visible;
            At<StackPanel>("Working").Visibility=on?Visible:Hidden;
            foreach(string k in new[]{"Verify","Browse","Help","Remove","Close"}) Btn(k).IsEnabled=!on;
        }
        private void Progress(int pct,string text) {
            if(!Root.Dispatcher.CheckAccess()) {
                Root.Dispatcher.BeginInvoke(DispatcherPriority.Normal,new Action(()=>Progress(pct,text)));
                return;
            }
            if(!busy) return;
            At<Rectangle>("Bar").Width=292.0*pct/100;
            Text("Percentage").Text=pct+" %";
            Text("StateTitle").Text=text;
        }
        private void SetStatus(string title,string hint) {
            Text("StateTitle").Text=title;
            Text("Hint").Text=hint;
            Text("Hint").ToolTip=hint;
        }
        internal void ShowState(Report r) {
            current=r; Busy(false);
            string location=r.Path??"Найдите Dwarf Fortress.exe в библиотеке Steam";
            Text("Location").Text=location;
            Text("Location").ToolTip=location;
            At<StackPanel>("RemoveArea").Visibility=(r.Managed && r.Mode!=Mode.Interrupted)?Visible:Hidden;
            Text("Version").Text=r.Compatible ? "Steam   ·   "+Package.Version+"   ·   x64" :
                r.Mode==Mode.Missing?"Игра не найдена":r.Mode==Mode.Interrupted?"Установка прервана":"Требуется проверка";
            Text("Version").Foreground=Ink(r.Compatible?"#93DABC":"#EBB277");
            At<System.Windows.Shapes.Path>("Health").Visibility=r.Compatible?Visible:Hidden;
            switch(r.Mode) {
                case Mode.Missing:
                    SetStatus("Укажите папку игры","Выберите Dwarf Fortress.exe из установленной Steam-версии 53.18 для Windows x64.");
                    ActionButton("Найти игру",Folder,true);
                    break;
                case Mode.Unsupported:
                    SetStatus("Версия не поддерживается",r.Reason);
                    ActionButton("Выбрать игру",Folder,true);
                    break;
                case Mode.Conflict:
                    SetStatus("Установка приостановлена",r.Reason);
                    ActionButton("Как исправить",Restore,true);
                    break;
                case Mode.Clean:
                    SetStatus("Готово к установке",r.Dfint?
                        "В папке игры уже есть DFINT. Лаунчер отключит его\nи восстановит после удаления DF-RU.":
                        "Перевод установится прямо в папку игры.\nСохранения и настройки останутся на месте.");
                    ActionButton("Установить перевод",Download,true);
                    break;
                case Mode.Interrupted:
                    SetStatus("Установка прервана",r.Reason);
                    ActionButton("Восстановить",Restore,true);
                    break;
                case Mode.Repair:
                    SetStatus("Файлы изменились","Найдены отличия в файлах перевода. Можно восстановить их из комплекта лаунчера.");
                    ActionButton("Восстановить",Restore,true);
                    break;
                case Mode.Update:
                    SetStatus("Доступна другая сборка","Вы можете заменить установленный перевод комплектом из этого лаунчера.");
                    ActionButton("Обновить перевод",Download,true);
                    break;
                default:
                    SetStatus("Русский перевод установлен","Теперь игру можно запускать из библиотеки Steam.\nДля русских названий с самого начала создайте новый мир.");
                    ActionButton(File.Exists(Steam.Acf(r.Path))?"Играть через Steam":"Запустить игру",Play,true);
                    break;
            }
        }
        private void Modal(string title,string content,string label,Action action) {
            confirm=action;
            lastFocus=Keyboard.FocusedElement;
            Text("DialogTitle").Text=title;Text("DialogText").Text=content;
            Btn("Confirm").Content=label;
            Btn("Cancel").Visibility=action==null?Hidden:Visible;
            At<Grid>("Controls").IsEnabled=false;
            At<Grid>("Header").IsEnabled=false;
            At<Grid>("Shade").Visibility=Visible;
            At<ScrollViewer>("DialogScroll").ScrollToHome();
            Btn(action==null?"Confirm":"Cancel").Focus();
        }
        private void Dismiss(bool ok) {
            if(At<Grid>("Shade").Visibility!=Visible) return;
            var action=confirm;confirm=null;
            At<Grid>("Shade").Visibility=Hidden;
            At<Grid>("Controls").IsEnabled=true;
            At<Grid>("Header").IsEnabled=true;
            if(lastFocus!=null) Keyboard.Focus(lastFocus);
            if(ok && action!=null) action();
        }
        private void About() {
            Modal("О русском переводе",
                "Dwarf Fortress 53.18  ·  Steam 27449225  ·  Windows x64\n\n"+
                "Неофициальная локализация интерфейса, описаний, диалогов и «Легенд». Часть текста может остаться на английском.\n\n"+
                "Оригиналы заменяемых файлов хранятся в "+Files.Storage+". Не удаляйте эту папку вручную.\n\n"+
                "Для обновления откройте новую версию лаунчера. Старые названия, уже записанные в мир, могут сохраниться.\n\n"+
                "В основе перевода DF-RU 1.3.0 от FOXed (CC BY-NC-SA 4.0). В комплект входят DFHack 53.18-r1 и DFHooks. Подробности в df-ru/AUTHORS.txt.\n\n"+
                "Dwarf Fortress разработана Bay 12 Games.",
                "Закрыть",null);
        }
        private void Browse() {
            if(busy) return;
            var dlg=new OpenFileDialog{Title="Выберите Dwarf Fortress.exe в библиотеке Steam",
                Filter="Dwarf Fortress|Dwarf Fortress.exe",FileName=Package.Game,CheckFileExists=true,Multiselect=false};
            if(current!=null && Directory.Exists(current.Path)) dlg.InitialDirectory=current.Path;
            if(dlg.ShowDialog(window)==true) {
                if(!String.Equals(Path.GetFileName(dlg.FileName),Package.Game,StringComparison.OrdinalIgnoreCase)) {
                    Modal("Проверьте выбранный файл","Выберите файл Dwarf Fortress.exe из папки игры.","Понятно",null);
                    return;
                }
                Scan(Path.GetDirectoryName(dlg.FileName),false);
            }
        }
        private string Reason(Exception e) {
            if(e is UnauthorizedAccessException) return "Не удаётся записать или прочитать файл. Закройте игру и проверьте права доступа к папке.\n\n"+e.Message;
            return e.Message;
        }
        internal async void Scan(string path,bool feedback) {
            if(busy) return;
            Busy(true);
            SetStatus("Ищу Dwarf Fortress","Проверяю версию игры и установленный перевод.");
            Progress(0,"Проверяю файлы");
            try {
                var report=await Task.Run(()=>{
                    if(string.IsNullOrEmpty(path)) path=Steam.Find();
                    if(string.IsNullOrEmpty(path) || !Directory.Exists(path)) return new Report(Mode.Missing,null,"");
                    return new Installer(pack,path,Progress).Inspect();
                });
                ShowState(report);
                if(feedback && report.Mode==Mode.Installed) SetStatus("Проверка пройдена","Файлы перевода на месте. Можно запускать игру.");
                else if(feedback && report.Mode==Mode.Clean && !report.Dfint) SetStatus("Проверка пройдена","Сборка Steam совместима с переводом. Сохранения останутся на месте.");
            } catch(Exception e) {
                ShowState(new Report(Mode.Conflict,path,Reason(e)));
                if(feedback) Modal("Не удалось проверить файлы",Reason(e),"Закрыть",null);
            }
        }
        private async void Change(bool remove) {
            if(busy) return;
            Report old=current;
            Busy(true);
            Text("Hint").Text="Дождитесь окончания операции. Не запускайте игру.";
            Progress(0,"Проверяю установку");
            try {
                string result=await Task.Run(()=>new Installer(pack,old.Path,Progress).Execute(old,remove));
                var report=await Task.Run(()=>new Installer(pack,old.Path,null).Inspect());
                ShowState(report);
                if(remove || result.StartsWith("Предыдущие") || old.Mode==Mode.Interrupted)
                    Modal("Готово",result+".","Закрыть",null);
                else if(report.Mode!=Mode.Installed)
                    Modal("Нужна проверка","Файлы записаны, но при проверке обнаружены расхождения. "+report.Reason,"Закрыть",null);
            } catch(Exception e) { Recheck(old,e); }
        }
        private async void Recheck(Report old,Exception error) {
            try { ShowState(await Task.Run(()=>new Installer(pack,old.Path,null).Inspect())); }
            catch(Exception recheck) { ShowState(new Report(Mode.Conflict,old.Path,Reason(recheck))); }
            Modal("Операция остановлена",Reason(error),"Закрыть",null);
        }
        private void Primary() {
            if(busy || current==null) return;
            var r=current;
            if(r.Mode==Mode.Missing || r.Mode==Mode.Unsupported) { Browse();return; }
            if(r.Mode==Mode.Conflict) {
                Modal("Проверка установки",r.Reason+"\n\nПосле устранения причины нажмите «Проверить файлы». Если недавно обновилась игра, сверьте поддерживаемую версию.","Понятно",null);return;
            }
            if(Steam.InGame()) {Modal("Игра запущена",Installer.Relaunch,"Закрыть",null);return;}
            if(r.Mode==Mode.Installed) {
                try { Steam.Launch(r.Path); }
                catch(Exception e) { Modal("Не удалось запустить игру",Reason(e),"Закрыть",null); }
                return;
            }
            if(r.Mode==Mode.Interrupted) { Change(false);return; }
            string desc=r.Mode==Mode.Clean?"Установить русский перевод в эту папку?":
                r.Mode==Mode.Repair?"Восстановить изменённые файлы перевода из комплекта лаунчера?":"Заменить текущий перевод версией из этого лаунчера?";
            if(r.Dfint) desc+="\n\nПрежний русификатор DFINT будет отключён. При удалении перевода лаунчер вернёт его файлы.";
            desc+="\n\n"+r.Path+"\n\nЛаунчер добавит файлы перевода и DFHack, а оригиналы заменяемых файлов сохранит для отката. Сохранения и настройки игры не изменятся.";
            Modal(Text("PrimaryText").Text,desc,r.Mode==Mode.Clean?"Установить":r.Mode==Mode.Repair?"Восстановить":"Обновить",()=>Change(false));
        }
        private void Remove() {
            if(busy || current==null || !current.Managed) return;
            Modal("Удалить перевод?","Лаунчер уберёт файлы русификатора и вернёт сохранённые оригиналы. Файлы, которые изменили Steam или другие моды, останутся на месте.\n\n"+
                current.Path+"\n\nСохранения и настройки игры не затрагиваются.","Удалить перевод",()=>Change(true));
        }
#if TESTING
        internal void Render(string path,Report report,string dialog) {
            ShowState(report);
            if(dialog=="confirm") Primary();
            if(dialog=="about") About();
            if(dialog=="remove") Remove();
            if(dialog=="progress") {
                Busy(true); Text("Hint").Text="Дождитесь окончания операции. Не запускайте игру.";
                Progress(62,"Устанавливаю перевод");
            }
            Root.Measure(new Size(960,662));
            Root.Arrange(new Rect(0,0,960,662));
            Root.UpdateLayout();
            var target=new RenderTargetBitmap(960,662,96,96,PixelFormats.Pbgra32);
            target.Render(Root);
            var enc=new PngBitmapEncoder();
            enc.Frames.Add(BitmapFrame.Create(target));
            using(var output=File.Create(path)) enc.Save(output);
            Dismiss(false);
        }
#endif
    }

    internal static class Program {
        [STAThread] public static int Main(string[] args) {
            try {
                using(var pkg=new Package()) {
                    if(args.Length>0) {
                        if(args.Length>2 || args[0]!="--check") return 2;
                        string path=args.Length==2?args[1]:Steam.Find();
                        if(path==null) return 3;
                        var r=new Installer(pkg,path,null).Inspect();
                        return r.Mode==Mode.Installed?0:r.Mode==Mode.Clean?10:r.Mode==Mode.Interrupted?11:12;
                    }
                    var app=new Application();
                    Rect work=SystemParameters.WorkArea;
                    double factor=Math.Min(1,Math.Min((work.Width-24)/960,(work.Height-24)/662));
                    var owner=new Window{Title="Dwarf Fortress · Русская локализация",
                        Width=960*factor,Height=662*factor,WindowStyle=WindowStyle.None,
                        WindowStartupLocation=WindowStartupLocation.CenterScreen,ResizeMode=ResizeMode.CanMinimize,
                        Background=new SolidColorBrush(Color.FromRgb(11,19,25)),UseLayoutRounding=true};
                    using(var s=Check.Resource("icon")) owner.Icon=BitmapFrame.Create(s,BitmapCreateOptions.None,BitmapCacheOption.OnLoad);
                    var view=new View(pkg,owner);
                    owner.Content=new Viewbox {Child=view.Root,Stretch=Stretch.Uniform};
                    owner.Loaded+=delegate {view.Scan(null,false);};
                    return app.Run(owner);
                }
            } catch(Exception e) {
                if(args.Length==0) MessageBox.Show(e.Message,"DF-RU · Не удалось открыть лаунчер",MessageBoxButton.OK,MessageBoxImage.Warning);
                return 1;
            }
        }
    }
}
