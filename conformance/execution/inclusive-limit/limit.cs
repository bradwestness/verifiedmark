using Floorplan;

[FloorplanSpec("limit.cs.v.md")]
public static class Limit
{
    public static bool WithinLimit(long value) => value <= 7;
}
