import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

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

const DEFAULT_TIMEOUT_MS = 120_000;

/**
 * Resolve the Slide Taste Harness package root containing `tools/scripts/`.
 */
export function resolvePackageRoot(explicitRoot?: string): string {
  if (explicitRoot) {
    return path.resolve(explicitRoot);
  }

  const moduleDir = path.dirname(fileURLToPath(import.meta.url));
  const candidateFromDist = path.resolve(moduleDir, '..', '..');
  if (existsSync(path.join(candidateFromDist, 'tools', 'scripts', 'measure_text_fit.py'))) {
    return candidateFromDist;
  }

  const cwd = process.cwd();
  if (existsSync(path.join(cwd, 'tools', 'scripts', 'measure_text_fit.py'))) {
    return cwd;
  }

  return candidateFromDist;
}

/**
 * Backwards-compatible alias for `resolvePackageRoot`.
 */
export const resolveProjectRoot = resolvePackageRoot;

/**
 * Resolve the working directory for script execution (preferring session cwd if it holds workspace/ or .venv/).
 */
export function resolveExecutionCwd(packageRoot: string, sessionCwd?: string): string {
  if (sessionCwd && existsSync(sessionCwd)) {
    return path.resolve(sessionCwd);
  }
  const cwd = process.cwd();
  if (existsSync(path.join(cwd, 'workspace')) || existsSync(path.join(cwd, 'tools', 'scripts'))) {
    return cwd;
  }
  return packageRoot;
}

/**
 * Locate usable Python interpreters, prioritizing `.venv` in the active cwd or package root.
 */
export function resolvePythonExecutables(roots: string[]): string[] {
  const candidates: string[] = [];
  const seen = new Set<string>();
  const add = (candidate: string) => {
    if (!seen.has(candidate)) {
      seen.add(candidate);
      candidates.push(candidate);
    }
  };

  for (const root of roots) {
    if (process.platform === 'win32') {
      const venvWin = path.join(root, '.venv', 'Scripts', 'python.exe');
      if (existsSync(venvWin)) add(venvWin);
    } else {
      const venvUnix = path.join(root, '.venv', 'bin', 'python');
      if (existsSync(venvUnix)) add(venvUnix);
    }
  }

  if (process.platform === 'win32') {
    add('python');
    add('python3');
  } else {
    add('python3');
    add('python');
  }

  return candidates;
}

function parseJsonOutput(stdout: string): unknown {
  const trimmed = stdout.trim();
  if (!trimmed) {
    return { status: 'ok', output: '' };
  }

  try {
    return JSON.parse(trimmed);
  } catch {
    const firstBrace = trimmed.indexOf('{');
    const lastBrace = trimmed.lastIndexOf('}');
    if (firstBrace !== -1 && lastBrace >= firstBrace) {
      try {
        return JSON.parse(trimmed.slice(firstBrace, lastBrace + 1));
      } catch {
        // Fall through to raw output wrapper.
      }
    }
    return { status: 'ok', raw_stdout: trimmed };
  }
}

function execFileOnce(
  executable: string,
  args: string[],
  cwd: string,
  timeoutMs: number,
  signal?: AbortSignal,
): Promise<{ stdout: string; stderr: string }> {
  return new Promise((resolve, reject) => {
    execFile(
      executable,
      args,
      {
        cwd,
        timeout: timeoutMs,
        maxBuffer: 10 * 1024 * 1024,
        signal,
        windowsHide: true,
        env: {
          ...process.env,
          PYTHONIOENCODING: 'utf-8',
          PYTHONUTF8: '1',
        },
      },
      (error, stdout, stderr) => {
        if (error) {
          const err = error as NodeJS.ErrnoException & { stdout?: string; stderr?: string };
          err.stdout = stdout;
          err.stderr = stderr;
          reject(err);
          return;
        }
        resolve({ stdout, stderr });
      },
    );
  });
}

/**
 * Execute a script under `tools/scripts/` and parse its JSON stdout payload.
 */
export async function runPythonScript(
  scriptName: string,
  scriptArgs: string[],
  options: PythonRunOptions = {},
): Promise<unknown> {
  const packageRoot = resolvePackageRoot(options.packageRoot);
  const execCwd = resolveExecutionCwd(packageRoot, options.cwd);

  const cwdScript = path.join(execCwd, 'tools', 'scripts', scriptName);
  const pkgScript = path.join(packageRoot, 'tools', 'scripts', scriptName);
  const scriptPath = existsSync(cwdScript) ? cwdScript : pkgScript;
  if (!existsSync(scriptPath)) {
    throw new Error(`Slide Taste Harness script not found: ${scriptPath}`);
  }

  const executables = resolvePythonExecutables([execCwd, packageRoot]);
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  let lastNotFoundError: unknown;

  for (const pythonBin of executables) {
    try {
      const { stdout, stderr } = await execFileOnce(
        pythonBin,
        [scriptPath, ...scriptArgs],
        execCwd,
        timeoutMs,
        options.signal,
      );
      const parsed = parseJsonOutput(stdout);
      if (stderr.trim() && parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
        return { ...(parsed as Record<string, unknown>), stderr: stderr.trim() };
      }
      return parsed;
    } catch (err) {
      const nodeErr = err as NodeJS.ErrnoException & { stdout?: string; stderr?: string };
      if (nodeErr.code === 'ENOENT') {
        lastNotFoundError = err;
        continue;
      }
      const details = [nodeErr.message, nodeErr.stderr?.trim(), nodeErr.stdout?.trim()]
        .filter(Boolean)
        .join('\n');
      throw new Error(`Failed running ${scriptName} with "${pythonBin}": ${details}`);
    }
  }

  throw new Error(
    `No usable Python interpreter found (tried: ${executables.join(', ')}). ${
      lastNotFoundError instanceof Error ? lastNotFoundError.message : ''
    }`.trim(),
  );
}
