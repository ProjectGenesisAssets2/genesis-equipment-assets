using System;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;
using PublicLab;

var options = new JsonSerializerOptions { IncludeFields=true, UnmappedMemberHandling=JsonUnmappedMemberHandling.Disallow };
int count = 0;
foreach (int p in new[] {1,3,5})
foreach (int n in new[] {100,500,1000,3000,5000,10000})
{
    string raw = File.ReadAllText(Path.Combine(args[0], $"{p}-{n}.json"));
    var f = JsonSerializer.Deserialize<LabFrame>(raw,options);
    f.Validate();
    if (f.playersPerTeam != p || f.units.Length != n) throw new Exception("Wrong frame");
    count++;
    f.units[1].id = f.units[0].id;
    try { f.Validate(); throw new Exception("Accepted duplicate"); }
    catch (FormatException) { count++; }
    try { JsonSerializer.Deserialize<LabFrame>("{\"hidden\":0,"+raw.Substring(1),options); throw new Exception("Accepted extra key"); }
    catch (JsonException) { count++; }
}
Console.WriteLine($"{count} synthetic checks passed (offline .NET only)");
