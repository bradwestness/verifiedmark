/**
 * @param {number} status
 * @returns {boolean}
 */
export function shouldRetry(status) {
  if (status >= 500) return true;
  return false;
}
