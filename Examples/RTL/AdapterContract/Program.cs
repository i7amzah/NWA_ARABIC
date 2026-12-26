using NWA.Arabic.Rtl;

static void Check(bool condition, string message)
{
    if (!condition)
        throw new InvalidOperationException(message);
}

var source = "مرحبا NWA 123";
var processor = new RecordingProcessor();

var english = LocalizedTextPipeline.Prepare(source, "en", processor);
Check(english == source, "Non-Arabic text must remain unchanged.");
Check(processor.Calls == 0, "The RTL processor must not run for English.");

var arabicWithoutProcessor = LocalizedTextPipeline.Prepare(source, "ar", null!);
Check(arabicWithoutProcessor == source, "Arabic must safely fall back when no processor exists.");

processor.Result = "[display]";
var arabic = LocalizedTextPipeline.Prepare(source, "AR", processor);
Check(arabic == "[display]", "Arabic language matching must be case-insensitive.");
Check(processor.Calls == 1, "The RTL processor must run exactly once.");
Check(processor.LastInput == source, "The processor must receive the original logical-order string.");

processor.Result = null;
var nullResult = LocalizedTextPipeline.Prepare(source, "ar", processor);
Check(nullResult == source, "A null processor result must fall back to the source string.");

var throwingProcessor = new ThrowingProcessor();
var exceptionFallback = LocalizedTextPipeline.Prepare(source, "ar", throwingProcessor);
Check(exceptionFallback == source, "An adapter exception must fall back to the source string.");

var nullInputRejected = false;
try
{
    LocalizedTextPipeline.Prepare(null!, "ar", processor);
}
catch (ArgumentNullException)
{
    nullInputRejected = true;
}
Check(nullInputRejected, "A null source string must be rejected explicitly.");

Console.WriteLine("RTL adapter contract checks passed.");

sealed class RecordingProcessor : ITextDisplayProcessor
{
    public int Calls { get; private set; }
    public string? LastInput { get; private set; }
    public string? Result { get; set; }

    public string PrepareForDisplay(string logicalText)
    {
        Calls++;
        LastInput = logicalText;
        return Result!;
    }
}

sealed class ThrowingProcessor : ITextDisplayProcessor
{
    public string PrepareForDisplay(string logicalText)
    {
        throw new InvalidOperationException("Synthetic adapter failure.");
    }
}
