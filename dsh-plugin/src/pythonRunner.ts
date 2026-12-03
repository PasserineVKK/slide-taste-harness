import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export interface PythonRunOptions {
  /** Repository root containing `tools/scripts/` and optional `.venv/`. */
  projectRoot?: string;
  /** Optional cancellation signal forwarded from the tool execution context. */
  signal?: AbortSignal;
  /** Execution timeout in milliseconds (default: 120000). */
  timeoutMs?: number;
}

const DEFAULT_TIMEOUT_MS = 120_000;

/**
 * Resolve the Slide Taste Harness repository root from `cwd` or relative to the compiled plugin.
 */
export function resolveProjectRoot(explicitRoot?: string): string {
  if (explicitRoot) {
    return path.resolve(explicitRoot);
  }

  const cwd = process.cwd();
  if (existsSync(path.join(cwd, 'tools', 'scripts', 'measure_text_fit.py'))) {
    return cwd;
  }

  const moduleDir = path.dirname(fileURLToPath(import.meta.url));
  const candidateFromDist = path.resolve(moduleDir, '..', '..');
  if (existsSync(path.join(candidateFromDist, 'tools', 'scripts', 'measure_text_fit.py'))) {
    return candidateFromDist;
  }

  return cwd;
}

/**
 * Locate the preferred Python interpreter, prioritizing the repo `.venv`.
 */
export function resolvePythonExecutables(projectRoot: string): string[] {
  const candidates: string[] = [];

  if (process.platform === 'win32') {
    const venvWin = path.join(projectRoot, '.venv', 'Scripts', 'python.exe');
    if (existsSync(venvWin)) {
      candidates.push(venvWin);
    }
    candidates.push('python', 'python3');
  } else {
    const venvUnix = path.join(projectRoot, '.venv', 'bin', 'python');
    if (existsSync(venvUnix)) {
      candidates.push(venvUnix);
    }
    candidates.push('python3', 'python');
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
    // Fallback: locate the last JSON object or array in stdout if warnings preceded it.
    const lastBrace = trimmed.lastIndexOf('{');
    const firstBrace = trimmed.indexOf('{');
    if (firstBrace !== -1 && lastBrace >= firstBrace) {
      try {
        return JSON.parse(trimmed.slice(firstBrace));
      } catch {
        // Ignore and return raw stdout below.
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
  const projectRoot = resolveProjectRoot(options.projectRoot);
  const scriptPath = path.join(projectRoot, 'tools', 'scripts', scriptName);
  if (!existsSync(scriptPath)) {
    throw new Error(`Slide Taste Harness script not found: ${scriptPath}`);
  }

  const executables = resolvePythonExecutables(projectRoot);
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  let lastNotFoundError: unknown;

  for (const pythonBin of executables) {
    try {
      const { stdout, stderr } = await execFileOnce(
        pythonBin,
        [scriptPath, ...scriptArgs],
        projectRoot,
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
