-- window-less stand-ins for the SimpleGraphic engine
local callbackTable, mainObject = {}, nil
function runCallback(name, ...) if callbackTable[name] then return callbackTable[name](...) elseif mainObject and mainObject[name] then return mainObject[name](mainObject, ...) end end
function SetCallback(n,f) callbackTable[n]=f end
function GetCallback(n) return callbackTable[n] end
function SetMainObject(o) mainObject=o end
local ih={} ih.__index=ih
function NewImageHandle() return setmetatable({},ih) end
function ih:Load() self.valid=true end
function ih:LoadArtRectangle() self.valid=true end
function ih:LoadArtArcBand() self.valid=true end
function ih:LoadArtFile() self.valid=true end
function ih:Unload() self.valid=false end
function ih:IsValid() return self.valid end
function ih:SetLoadingPriority() end
function ih:ImageSize() return 1,1 end
function RenderInit() end
function GetScreenSize() return 1920,1080 end
function GetScreenScale() return 1 end
function GetDPIScaleOverridePercent() return 1 end
function SetDPIScaleOverridePercent() end
for _,n in ipairs{"SetClearColor","SetDrawLayer","SetViewport","SetDrawColor","DrawImage","DrawImageQuad","DrawImageRotated","DrawString","SetWindowTitle","SetForeground","ShowCursor","Copy","ConClear","ConExecute","SpawnProcess","OpenURL","SetProfiling","Restart","Exit","TakeScreenshot","ConPrintTable","AbortSubScript","SetCursorPos","RemoveDir","SetWorkDir"} do _G[n]=function() end end
function GetDrawColor() return 1,1,1,1 end
function DrawStringWidth() return 1 end
function DrawStringCursorIndex() return 0 end
function StripEscapes(t) return (t:gsub("%^%d",""):gsub("%^x%x%x%x%x%x%x","")) end
function GetAsyncCount() return 0 end
function NewFileSearch() end
function GetCursorPos() return 0,0 end
function IsKeyDown() end
function Paste() end
function Deflate() return "" end
function Inflate() return "" end
local t0=os.clock()
function GetTime() return math.floor((os.clock()-t0)*1000) end
function GetScriptPath() return "." end
function GetRuntimePath() return "." end
function GetUserPath() return "./user" end
function MakeDir() return true end
function GetWorkDir() return "" end
function LaunchSubScript() end
function IsSubScriptRunning() end
function GetCloudProvider() end
function ConPrintf(f,...) end
function LoadModule(n,...) if not n:match("%.lua") then n=n..".lua" end local f,e=loadfile(n) if f then return f(...) else error("LoadModule '"..n.."': "..tostring(e)) end end
function PLoadModule(n,...) if not n:match("%.lua") then n=n..".lua" end local f,e=loadfile(n) if f then return PCall(f,...) else error("PLoadModule '"..n.."': "..tostring(e)) end end
function PCall(f,...) local r={xpcall(f,function(m) return debug.traceback(m) end,...)} if r[1] then table.remove(r,1) return nil,unpack(r) else return r[2] end end
arg={}
package.path="./lua/?.lua;./lua/?/init.lua;./?.lua;"..package.path
package.cpath="./?.dll;"..package.cpath
local rq=require
function require(n) if n=="lcurl.safe" then return end return rq(n) end
local f=assert(io.open("Launch.lua")) local src=f:read("*a") f:close()
src=src:gsub("^#[^\n]*\n","\n")
assert(loadstring(src,"@Launch.lua"))()
mainObject.continuousIntegrationMode=true
mainObject.CheckForUpdate=function() end
runCallback("OnInit") runCallback("OnFrame")
if mainObject.promptMsg then io.stderr:write("PROMPT: "..tostring(mainObject.promptMsg).."\n") end
build=mainObject.main.modes["BUILD"]
function newBuild() mainObject.main:SetMode("BUILD",false,"x") runCallback("OnFrame") end
function loadBuildFromXML(x,n) mainObject.main:SetMode("BUILD",false,n or "",x) runCallback("OnFrame") if mainObject.promptMsg then io.stderr:write("PROMPT: "..tostring(mainObject.promptMsg).."\n") end end
