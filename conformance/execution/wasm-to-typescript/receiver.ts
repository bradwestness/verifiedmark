import { inc } from "./native.wasm";

export function next(value: bigint): bigint {
  return inc(value);
}
