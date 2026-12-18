// Example YARA rules. Needs `pip install yara-python` (optional).
// Meta keys used by the app: risk (INFO|LOW|MEDIUM|HIGH), description_ru, description_en.
rule Example_Jar_Cheat_Strings
{
    meta:
        risk = "HIGH"
        description_ru = "В файле встречаются строки типичных модулей чит-клиента"
        description_en = "File contains strings typical of cheat client modules"
    strings:
        $a = "KillAura" ascii wide nocase
        $b = "TriggerBot" ascii wide nocase
        $c = "AutoCrystal" ascii wide nocase
        $d = "meteordevelopment" ascii nocase
    condition:
        2 of them
}
