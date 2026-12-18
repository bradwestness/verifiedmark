using Floorplan;

public enum SignalColor
{
    Green,
    Yellow,
    Red,
}

[FloorplanSpec("Signal.cs.v.md")]
public static class Signal
{
    public static bool Ready() => true;

    private static bool CanAdvance(SignalColor from, SignalColor to) => (from, to) switch
    {
        (SignalColor.Green, SignalColor.Yellow) => true,
        (SignalColor.Yellow, SignalColor.Red) => true,
        (SignalColor.Red, SignalColor.Green) => true,
        _ => false,
    };
}
