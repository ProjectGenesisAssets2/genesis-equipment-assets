using System;
using System.IO;
using G5.Logic;
namespace G5.Acpc {
    // Read one ACPC state at a time. Reset all opponent statistics at a block boundary.
    class Program {
        public static void Main(string[] args) {
            var reply = Console.Out;
            Console.SetOut(TextWriter.Null);
            using var game = new AcpcGame(TableType.HeadsUp);
            for (string line; (line = Console.ReadLine()) != null;) {
                if (line=="END") {
                    game.finishHand();
                    reply.WriteLine("TOTAL "+game.TotalSaldo);
                    return;
                }
                var move = game.acceptMessageFromServer(line);
                if (!String.IsNullOrEmpty(move) && !move.StartsWith(line+":"))
                    throw new Exception("Mismatched ACPC response");
                reply.WriteLine("ACK " + (String.IsNullOrEmpty(move) ? "-" : move.Substring(line.Length+1)));
                reply.Flush();
            }
        }
    }
}
