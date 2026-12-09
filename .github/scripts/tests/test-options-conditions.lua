-- Run from the repository root with Lua5.1. Optional baseline files: arg[1], arg[2].
local function read(path)
   local file = assert(io.open(path, "rb")); local value = file:read("*a"); file:close(); return value
end
local action = read(arg and arg[1] or "ElvUI_OptionsUI/ActionBars.lua")
local chat = read(arg and arg[2] or "ElvUI_OptionsUI/Chat.lua")
local function condition(source, pattern)
   local expression = assert(source:match(pattern), "Actual option callback was not found")
   return function(engine)
      local chunk = assert(loadstring("return function() return " .. expression .. " end"))
      setfenv(chunk, {E = engine}); return chunk()()
   end
end
local totem = condition(action, "group%.barTotem = {.-disabled = function%(%) return (.-) end")
local toggle = condition(chat, "timestampGroup = {.-useCustomTimeColor = {.-disabled = function%(%) return (.-) end")
local picker = condition(chat, "timestampGroup = {.-customTimeColor = {.-disabled = function%(%) return (.-) end")
local failed, passed = 0, 0
local function test(name, callback)
   local ok, why = pcall(callback)
   if ok then passed = passed + 1; print("PASS " .. name)
   else failed = failed + 1; print("FAIL " .. name .. ": " .. tostring(why)) end
end
test("initialized_shaman_keeps_totem_controls_enabled", function()
   assert(totem({ActionBars = {Initialized = true}, myclass = "SHAMAN"}) == false)
end)
test("uninitialized_action_bars_disable_totem_controls", function()
   for _, class in ipairs({"SHAMAN", "MAGE"}) do
      assert(totem({ActionBars = {Initialized = false}, myclass = class}) == true)
   end
end)
test("initialized_other_class_and_unknown_class_disable_totem_controls", function()
   for _, class in ipairs({"MAGE", "WARRIOR", false}) do
      assert(totem({ActionBars = {Initialized = true}, myclass = class}) == true)
   end
end)
test("no_timestamp_disables_both_color_controls", function()
   for _, custom in ipairs({false, true}) do
      local engine = {db = {chat = {timeStampFormat = "NONE", useCustomTimeColor = custom}}}
      assert(toggle(engine) == true and picker(engine) == true)
   end
end)
test("timestamp_without_custom_color_enables_toggle_but_disables_picker", function()
   local engine = {db = {chat = {timeStampFormat = "%H:%M", useCustomTimeColor = false}}}
   assert(toggle(engine) == false and picker(engine) == true)
end)
test("timestamp_with_custom_color_enables_both_controls", function()
   local engine = {db = {chat = {timeStampFormat = "%H:%M:%S", useCustomTimeColor = true}}}
   assert(toggle(engine) == false and picker(engine) == false)
   engine.db.chat.timeStampFormat = "NONE"
   assert(toggle(engine) == true and picker(engine) == true)
end)
print("ElvUI option condition tests: " .. passed .. " passed, " .. failed .. " failed")
assert(failed == 0, "ElvUI option condition regression failure")
