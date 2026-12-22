// Windows, from source: a worker thread does not inherit the tsx loader, and `--import tsx` in its
// execArgv registers it too late for the worker's own .ts entry. This plain-JS entry registers tsx
// first, then loads the real worker (`workerData` is the thread's, shared).
import { register } from "tsx/esm/api";
register();
await import("./render-worker.ts");
