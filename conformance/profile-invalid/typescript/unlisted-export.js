/**
 * @param {bigint} value
 * @returns {boolean}
 */
export function withinCap(value) {
  return value <= 7n;
}

/**
 * @returns {boolean}
 */
export function extra() {
  return false;
}
