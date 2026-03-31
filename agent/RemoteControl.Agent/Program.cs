using System.Net.WebSockets;
using System.Text;
using System.Text.Json;

var agentId = Environment.MachineName;
var uri = new Uri($"ws://localhost:8000/ws/agent/{agentId}");

using var ws = new ClientWebSocket();

Console.WriteLine("Agent is starting...");

try
{
    await ws.ConnectAsync(uri, CancellationToken.None);
    Console.WriteLine("Connected to Python backend.");
}
catch (Exception ex)
{
    Console.WriteLine($"Connect failed: {ex.Message}");
    return;
}

var machineInfo = new
{
    type = "register",
    machineName = Environment.MachineName,
    userName = Environment.UserName,
    os = Environment.OSVersion.ToString()
};

var json = JsonSerializer.Serialize(machineInfo);
var bytes = Encoding.UTF8.GetBytes(json);

await ws.SendAsync(
    new ArraySegment<byte>(bytes),
    WebSocketMessageType.Text,
    true,
    CancellationToken.None
);

Console.WriteLine("Machine info sent.");
Console.WriteLine("Press Enter to exit...");
Console.ReadLine();