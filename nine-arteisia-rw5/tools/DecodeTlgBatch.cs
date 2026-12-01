using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using GameRes;
using GameRes.Formats.KiriKiri;

class DecodeTlgBatch
{
    static readonly string GarbroDir = @"C:\Users\HP\.gemini\antigravity\brain\eca58b9f-8dda-42c0-bcc2-2f19ba29546b\scratch\garbro";

    static void Main(string[] args)
    {
        if (args.Length < 1)
        {
            Console.Error.WriteLine("Usage: DecodeTlgBatch.exe <plan.tsv>");
            Environment.Exit(1);
        }

        AppDomain.CurrentDomain.AssemblyResolve += (sender, e) =>
        {
            string shortName = new AssemblyName(e.Name).Name;
            if (shortName.EndsWith(".resources", StringComparison.OrdinalIgnoreCase)) return null;
            string cand = Path.Combine(GarbroDir, shortName + ".dll");
            return File.Exists(cand) ? Assembly.LoadFrom(cand) : null;
        };

        Run(args[0]);
    }

    static void Run(string tsvPath)
    {
        var lines = File.ReadAllLines(tsvPath);
        var items = new List<string[]>(lines.Length);
        foreach (var line in lines)
        {
            if (string.IsNullOrWhiteSpace(line)) continue;
            var parts = line.Split('\t');
            if (parts.Length >= 3) items.Add(parts);
        }

        int done = 0;
        int failed = 0;
        var errors = new List<string>();
        var tlgLocal = new ThreadLocal<TlgFormat>(() => new TlgFormat());
        var pngLocal = new ThreadLocal<PngFormat>(() => new PngFormat());

        Parallel.ForEach(items, new ParallelOptions { MaxDegreeOfParallelism = 8 }, item =>
        {
            string mode = item[0];
            string src = item[1];
            string dst = item[2];
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(dst));
                if (mode == "COPY")
                {
                    File.Copy(src, dst, true);
                }
                else
                {
                    var tlg = tlgLocal.Value;
                    var png = pngLocal.Value;
                    using (var input = BinaryStream.FromFile(src))
                    {
                        var meta = tlg.ReadMetaData(input);
                        if (meta == null) throw new Exception("ReadMetaData returned null: " + src);
                        input.Position = 0;
                        var img = tlg.Read(input, meta);
                        using (var outFs = File.Create(dst))
                        {
                            png.Write(outFs, img);
                        }
                    }
                }
                int c = Interlocked.Increment(ref done);
                if (c % 200 == 0) Console.WriteLine("Decoded " + c + "/" + items.Count);
            }
            catch (Exception ex)
            {
                Interlocked.Increment(ref failed);
                lock (errors) { errors.Add(src + " => " + ex.GetType().Name + ": " + ex.Message); }
            }
        });

        Console.WriteLine(string.Format("TOTAL={0} DONE={1} FAILED={2}", items.Count, done, failed));
        foreach (var err in errors) Console.Error.WriteLine(err);
        if (failed > 0) Environment.Exit(2);
    }
}
