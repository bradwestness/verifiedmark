/** @typedef {{ readonly count: bigint }} Counter */

/**
 * @param {bigint} count
 * @returns {Counter | null}
 */
export function tryCounter(count) {
  if (count < 1n || count > 100n) return null;
  return { count };
}
