export function withinLimit(value: bigint): boolean {
  if (value <= 7n) return true;
  return false;
}
