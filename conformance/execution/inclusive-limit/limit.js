/**
 * @param {bigint} value
 * @returns {boolean}
 */
export function withinLimit(value) {
  if (value <= 7n) return true;
  return false;
}
