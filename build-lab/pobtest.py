"""Run Path of Building (PoE2) without its window, to test a build change before paying for it.

    python pobtest.py                  # the planned respec, before and after
    from pobtest import run; run('sh("now")')

Set POB_DIR if Path of Building is not in Downloads. The needed files are copied once to the temp folder, so the real
installation, its settings and its saved builds are never touched. Needs 64-bit Windows Python.
"""
import ctypes, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "duelist-lv94.xml")
COPY = os.path.join(tempfile.gettempdir(), "poe2-pob-copy")
PARTS = ("Assets", "Classes", "Data", "Modules", "TreeData", "lua", "GameVersions.lua", "Launch.lua", "manifest.xml")

LIB = r'''
local f=assert(io.open(BUILD_FILE,"rb")) local xml=f:read("*a") f:close() loadBuildFromXML(xml,"r")
S=build.spec
function calc() build.buildFlag=true runCallback("OnFrame") runCallback("OnFrame") return build.calcsTab.mainOutput end
function put(slot,raw)
  local it=new("Item"):Item(raw) assert(it.base,"unknown item: "..raw:sub(1,60))
  it:NormaliseQuality() it:BuildModList() build.itemsTab:AddItem(it,true) build.itemsTab.slots[slot]:SetSelItemId(it.id)
end
-- base is Ruby (red), Emerald (green) or Sapphire (blue)
function jewel(base,mods) return "Rarity: RARE\nTest Jewel\n"..base.."\nItem Level: 80\nLevelReq: 0\nImplicits: 0\n"..table.concat(mods,"\n") end
-- weapon set: 0 = normal point, 1-3 = that weapon set only. Jewel sockets need a path of normal points.
function add(id,set) S.allocMode=set or 0 S:AllocNode(S.nodes[id]) S.allocMode=0 S:BuildAllDependsAndPaths() assert(S.nodes[id].alloc,"not added: "..id) end
function remove(ids) for _,id in ipairs(ids) do if S.nodes[id].alloc then S:DeallocNode(S.nodes[id]) S:BuildAllDependsAndPaths() end end end
function points() local c={[0]=0,0,0,0} for _,n in pairs(S.allocNodes) do if not n.ascendancyName and n.type~="ClassStart" and n.isFreeAllocate==nil then local m=n.allocMode or 0 c[m]=c[m]+1 end end return c[0].."/"..c[1].."/"..c[2].."/"..c[3] end
function sh(name) local o=calc() print(string.format("%-26s points %s | DPS %d | EHP %d | armour %d | life %d | mana %d | MF %d | speed %.2f | Str %d/%d Dex %d/%d Int %d/%d | res %d %d %d %d",name,points(),o.TotalDPS,o.TotalEHP,o.Armour,o.Life,o.Mana,math.floor((o.EffectiveLootRarityMod-1)*100+0.5),o.MovementSpeedMod,o.Str,o.ReqStr,o.Dex,o.ReqDex,o.Int,o.ReqInt,o.FireResist,o.ColdResist,o.LightningResist,o.ChaosResist)) end
'''

# Jewel names are the user's own items; the third one was sold for 4 divine and stands for the next one to make.
DEMO = r'''
put("Jewel 11753",jewel("Ruby",{"Gain 1 Rage on Melee Hit","18% increased Armour","10% increased Global Physical Damage"}))
put("Jewel 2491",jewel("Emerald",{"16% increased Damage with Hits against Rare and Unique Enemies","12% increased Attack Damage","3% increased Attack Speed"}))
sh("two jewels, old tree")
remove({16981,52028,22200,47490, 57039,9762,52442,47796, 31373,50561,12418,3988})
add(10998) add(61396) add(2843)
sh("respec, no third jewel")
add(36044)
put("Jewel 36044",jewel("Emerald",{"17% increased Damage with Hits against Rare and Unique Enemies","11% increased Attack Damage","4% increased Attack Speed"}))
sh("respec, third jewel")
'''


def prepare():
    if os.path.exists(os.path.join(COPY, "ready")):
        return
    src = os.environ.get("POB_DIR") or os.path.join(os.path.expanduser("~"), "Downloads", "PathOfBuildingCommunity-PoE2-Portable")
    if not os.path.exists(os.path.join(src, "Launch.lua")):
        sys.exit("Path of Building (PoE2) not found in %s - set POB_DIR to its folder" % src)
    os.makedirs(COPY, exist_ok=True)
    for name in list(PARTS) + [n for n in os.listdir(src) if n.lower().endswith(".dll")]:
        a, b = os.path.join(src, name), os.path.join(COPY, name)
        if os.path.isdir(a):
            shutil.copytree(a, b, dirs_exist_ok=True)
        elif os.path.exists(a):
            shutil.copy2(a, b)
    open(os.path.join(COPY, "ready"), "w").close()


def child(script):
    os.chdir(COPY)
    os.add_dll_directory(COPY)
    lua = ctypes.CDLL(os.path.join(COPY, "lua51.dll"))
    P, I, C = ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p
    for name, res, args in (("luaL_newstate", P, []), ("luaL_openlibs", None, [P]), ("luaL_loadfile", I, [P, C]),
                            ("lua_pcall", I, [P, I, I, I]), ("lua_tolstring", C, [P, I, P])):
        f = getattr(lua, name)
        f.restype, f.argtypes = res, args
    state = lua.luaL_newstate()
    lua.luaL_openlibs(state)
    for path in (os.path.join(HERE, "headless.lua"), script):
        if lua.luaL_loadfile(state, os.fsencode(path)) or lua.lua_pcall(state, 0, 0, 0):
            print("LUA ERROR", (lua.lua_tolstring(state, -1, None) or b"").decode("utf8", "replace"))
            sys.stdout.flush()
            os._exit(1)


def run(body, build=BUILD, timeout=110):
    """Run Lua code on a build and return what it printed."""
    prepare()
    fd, path = tempfile.mkstemp(suffix=".lua")
    with os.fdopen(fd, "w", encoding="utf8") as f:
        f.write("BUILD_FILE=[[%s]]\n" % build + LIB + body)
    try:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    finally:
        os.unlink(path)
    return r.stdout.decode("utf8", "replace")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        child(sys.argv[2])
    else:
        sys.stdout.reconfigure(encoding="utf8")
        print(run(DEMO))
