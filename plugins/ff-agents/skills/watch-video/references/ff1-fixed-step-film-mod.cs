using System; using FFCore.Modding; using FFCore.Version; using Unity.Entities;
public class FixedStepFilm : IUserMod, IUserModLoader {
  public string ID => "FixedStepFilm"; public string FullName => "Fixed step film"; public string Description => "test recorder";
  public string Author => "test"; public string EmailContact => ""; public string Website => ""; public string[] Dependencies => new string[0];
  public FFVersion ModVersion => FFVersion.FinalFactoryVersion;
  public System.Collections.Generic.List<FFCore.Config.EntityConfig> DefineEntityConfigs() => new System.Collections.Generic.List<FFCore.Config.EntityConfig>();
  public System.Collections.Generic.List<FFCore.Config.Technologies.TechnologyConfig> AddTechnologies() => new System.Collections.Generic.List<FFCore.Config.Technologies.TechnologyConfig>();
  public void PostInitializationHook() => Arm();
  public void OnGameStart(UnityEngine.Canvas c) => Arm();
  static bool armed, busy;
  static void Arm() { if (armed) return; armed = true; UnityEngine.Application.onBeforeRender += Poll; UnityEngine.Debug.Log("FixedStepFilm armed"); }
  static int c;
  static void Poll() {
    if (busy || ++c % 5 != 0) return; var a = Environment.GetCommandLineArgs(); var i = Array.IndexOf(a, "-ffModsPath"); var go = i < 0 ? null : System.IO.Path.Combine(a[i + 1], "..", "GO.txt");
    if (string.IsNullOrEmpty(go) || !System.IO.File.Exists(go)) return;
    var p = System.IO.File.ReadAllText(go).Trim().Split('|'); System.IO.File.Delete(go); busy = true;
    try { Film(p[0], float.Parse(p[1]), int.Parse(p[2])); } catch (Exception e) { UnityEngine.Debug.LogException(e); }
  }
  static void Film(string dir, float trig, int max) {
 System.IO.Directory.CreateDirectory(dir);
float trigger = trig; int maxFrames = max; int tail = 330;
var world = Unity.Entities.World.DefaultGameObjectInjectionWorld; var em = world.EntityManager;
Heartbeats.HeartbeatSystem.TurnOffAutomaticHeartbeats();
UnityEngine.Time.captureFramerate = 60;
var q = em.CreateEntityQuery(typeof(FFComponents.Core.Placeable), typeof(Unity.Transforms.LocalTransform));
var tq = em.CreateEntityQuery(typeof(FFCore.Time.FFTimeData));
int n = 0, hb = 0, saved = 0, lastFlying = -1, goneAt = -1; bool on = false;
var log = new System.IO.StreamWriter(dir + "/log.csv"); log.AutoFlush = true; log.WriteLine("n,saved,hb,time,sim,entity,item,w,l,x,y,z,marked");
UnityEngine.Events.UnityAction cb = null;
cb = () => {
  try {
    n++;
    if (on) { UnityEngine.ScreenCapture.CaptureScreenshot(dir + "/f" + saved.ToString("D5") + ".png"); saved++; }
    var es = q.ToEntityArray(Unity.Collections.Allocator.Temp); int flying = 0; float near = 1e9f;
    double sim = (double)(float)tq.GetSingleton<FFCore.Time.FFTimeData>().simulationElapsedTime;
    foreach (var e in es) {
      var p = em.GetComponentData<FFComponents.Core.Placeable>(e); if (!p.IsFlying) continue;
      var pos = em.GetComponentData<Unity.Transforms.LocalTransform>(e).Position; bool m = em.HasComponent<FFComponents.Exploration.DeathByBlackHoleMarker>(e);
      if (!m) flying++;
      near = System.Math.Min(near, Unity.Mathematics.math.distance(new Unity.Mathematics.float2(pos.x, pos.z), new Unity.Mathematics.float2(600f, 0f)));
      if (on || n % 60 == 0) log.WriteLine($"{n},{(on ? saved - 1 : -1)},{hb},{UnityEngine.Time.time:F4},{sim:F3},{e.Index}:{e.Version},{p.ItemIdentifier},{p.Width},{p.Length},{pos.x:F2},{pos.y:F2},{pos.z:F2},{(m ? 1 : 0)}");
    }
    es.Dispose();
    if (!on && near < trigger) on = true;
    if (on && flying == 0 && goneAt < 0) { goneAt = saved; log.WriteLine($"# gone {saved}"); }
    if ((goneAt >= 0 && saved > goneAt + tail) || saved >= maxFrames || !UnityEngine.Application.isPlaying) {
      UnityEngine.Application.onBeforeRender -= cb; UnityEngine.Time.captureFramerate = 0; Heartbeats.HeartbeatSystem.TurnOnAutomaticHeartbeats();
      log.WriteLine($"# done saved={saved} n={n} hb={hb}"); log.Close(); System.IO.File.WriteAllText(dir + "/DONE", "ok"); { busy = false; return; }
    }
    if (n % 3 == 0) { Heartbeats.HeartbeatSystem.DoManualHeartbeat(); hb++; }
  } catch (System.Exception ex) { UnityEngine.Application.onBeforeRender -= cb; UnityEngine.Time.captureFramerate = 0; System.IO.File.WriteAllText(dir + "/DONE", ex.ToString()); }
};
UnityEngine.Application.onBeforeRender += cb;


  }
}
