export interface PythonRunOptions {
    /** Bundled package root containing `SYSTEM_PROMPT.md`, `.agent/`, and `tools/scripts/`. */
    packageRoot?: string;
    /** Session working directory where `workspace/` files and user `.venv/` may live. */
    cwd?: string;
    /** Optional cancellation signal forwarded from the tool execution context. */
    signal?: AbortSignal;
    /** Execution timeout in milliseconds (default: 120000). */
    timeoutMs?: number;
}
/**
 * Resolve the Slide Taste Harness package root containing `tools/scripts/`.
 */
export declare function resolvePackageRoot(explicitRoot?: string): string;
/**
 * Backwards-compatible alias for `resolvePackageRoot`.
 */
export declare const resolveProjectRoot: typeof resolvePackageRoot;
/**
 * Resolve the working directory for script execution (preferring session cwd if it holds workspace/ or .venv/).
 */
export declare function resolveExecutionCwd(packageRoot: string, sessionCwd?: string): string;
/**
 * Locate usable Python interpreters, prioritizing `.venv` in the active cwd or package root.
 */
export declare function resolvePythonExecutables(roots: string[]): string[];
/**
 * Execute a script under `tools/scripts/` and parse its JSON stdout payload.
 */
export declare function runPythonScript(scriptName: string, scriptArgs: string[], options?: PythonRunOptions): Promise<unknown>;
