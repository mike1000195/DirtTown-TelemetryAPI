// Prints the revs using the one-value address, so no JSON reader is needed.
using System;
using System.Net;
using System.Threading;

class Example
{
    static void Main()
    {
        var web = new WebClient();
        while (true)
        {
            try
            {
                string rpm = web.DownloadString("http://127.0.0.1:8156/api/v1/value/machine.rpm");
                Console.WriteLine(rpm == "null" ? "Not in a machine" : rpm + " rpm");
            }
            catch (WebException) { Console.WriteLine("Dirt Town is not running"); Thread.Sleep(2000); }
            Thread.Sleep(250);
        }
    }
}
