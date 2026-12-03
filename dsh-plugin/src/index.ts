import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import type { Context } from '@deepseek-ai/cordis';
import '@deepseek-ai/dsh-system-prompt';
import { defineTool } from '@deepseek-ai/dsh-tools';
import type { JsonValue } from '@deepseek-ai/dsh-util-values';
import { resolveProjectRoot, runPythonScript } from './pythonRunner.js';

export const name = 'slide-taste-harness';
export const inject = ['tools', 'systemPrompt'] as const;

function readIfExists(filePath: string): string | undefined {
  if (!existsSync(filePath)) return undefined;
  return readFileSync(filePath, 'utf-8').trim();
}

function loadHarnessInstructions(projectRoot: string): string {
  const sections: string[] = [];

  const systemPrompt = readIfExists(path.join(projectRoot, 'SYSTEM_PROMPT.md'));
  if (systemPrompt) {
    sections.push(`<!-- SYSTEM_PROMPT.md -->\n${systemPrompt}`);
  }

  const rulesDir = path.join(projectRoot, '.agent', 'rules');
  if (existsSync(rulesDir)) {
    const ruleFiles = readdirSync(rulesDir)
      .filter((entry) => entry.endsWith('.md'))
      .sort();
    for (const file of ruleFiles) {
      const content = readIfExists(path.join(rulesDir, file));
      if (content) {
        sections.push(`<!-- .agent/rules/${file} -->\n${content}`);
      }
    }
  }

  const skillsDir = path.join(projectRoot, '.agent', 'skills');
  if (existsSync(skillsDir)) {
    const skillDirs = readdirSync(skillsDir, { withFileTypes: true })
      .filter((entry) => entry.isDirectory())
      .map((entry) => entry.name)
      .sort();
    for (const dir of skillDirs) {
      const skillFile = path.join(skillsDir, dir, 'SKILL.md');
      const content = readIfExists(skillFile);
      if (content) {
        sections.push(`<!-- .agent/skills/${dir}/SKILL.md -->\n${content}`);
      }
    }
  }

  return sections.join('\n\n---\n\n');
}

function renderJsonResult(_args: unknown, value: JsonValue) {
  return [{ type: 'text' as const, text: JSON.stringify(value, null, 2) }];
}

/**
 * Register the Slide Taste Harness system instructions and 6 Python-backed tools onto DeepSeek Harness.
 */
export function apply(ctx: Context): void {
  const projectRoot = resolveProjectRoot();
  const instructions = loadHarnessInstructions(projectRoot);
  if (instructions) {
    ctx.systemPrompt.section({
      name: 'slide-taste-harness:pipeline',
      order: ctx.systemPrompt.getSectionOrder('DEPLOYMENT_PERSONA_SUFFIX'),
      text: instructions,
      interpolate: false,
    });
  }

  ctx.tools.register(
    defineTool({
      name: 'extract_color_dna',
      description:
        'Extract quantitative Color DNA (HEX palette, coverage %, and semantic color roles: background, surface, text_primary, text_muted, accent) from a reference slide image using K-Means clustering.',
      parameters: {
        image: {
          type: 'string',
          required: true,
          description: 'Path to reference slide image (e.g., workspace/reference_slides/ref1.png).',
        },
        clusters: {
          type: 'integer',
          description: 'Number of K-Means color clusters (default: 6).',
        },
        out: {
          type: 'string',
          description: 'Optional JSON output file path (e.g., workspace/output/color_raw.json).',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      isConcurrencySafe: (args) => args.out === undefined,
      async execute(args, exec) {
        const cliArgs = ['--image', args.image];
        if (args.clusters !== undefined) {
          cliArgs.push('--clusters', String(args.clusters));
        }
        if (args.out) {
          cliArgs.push('--out', args.out);
        }
        return (await runPythonScript('extract_color_dna.py', cliArgs, {
          projectRoot,
          signal: exec.signal,
        })) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'measure_text_fit',
      description:
        'Measure whether text fits cleanly inside a normalized 16:9 slide bounding box (1280x720 ref) to prevent overflow or awkward wrapping before composing a slide.',
      parameters: {
        text: {
          type: 'string',
          required: true,
          description: 'Text content to measure.',
        },
        font_size: {
          type: 'number',
          required: true,
          description: 'Font size in points (pt).',
        },
        box_width_pct: {
          type: 'number',
          required: true,
          description: 'Target bounding box width as percentage of slide width (0-100).',
        },
        box_height_pct: {
          type: 'number',
          required: true,
          description: 'Target bounding box height as percentage of slide height (0-100).',
        },
        line_height: {
          type: 'number',
          description: 'Line height multiplier (default: 1.25).',
        },
        font_path: {
          type: 'string',
          description: 'Optional path to a TTF/TTC font file.',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 60_000,
      isConcurrencySafe: () => true,
      async execute(args, exec) {
        const cliArgs = [
          '--text',
          args.text,
          '--font-size',
          String(args.font_size),
          '--box-width-pct',
          String(args.box_width_pct),
          '--box-height-pct',
          String(args.box_height_pct),
        ];
        if (args.line_height !== undefined) {
          cliArgs.push('--line-height', String(args.line_height));
        }
        if (args.font_path) {
          cliArgs.push('--font-path', args.font_path);
        }
        return (await runPythonScript('measure_text_fit.py', cliArgs, {
          projectRoot,
          signal: exec.signal,
        })) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'render_styled_chart',
      description:
        'Render a taste-aligned 300 DPI transparent PNG chart (bar, horizontal_bar, line, stacked_bar, donut) using palette and typography from style_dna.json.',
      parameters: {
        style_dna: {
          type: 'string',
          required: true,
          description: 'Path to style_dna.json.',
        },
        spec: {
          type: 'string',
          required: true,
          description: 'Path to chart spec JSON file.',
        },
        out: {
          type: 'string',
          required: true,
          description: 'Output PNG path (e.g., workspace/output/chart_1.png).',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      async execute(args, exec) {
        return (await runPythonScript(
          'render_styled_chart.py',
          ['--style-dna', args.style_dna, '--spec', args.spec, '--out', args.out],
          { projectRoot, signal: exec.signal },
        )) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'style_image_asset',
      description:
        'Crop an image with smart focal bias, apply rounded corners, and apply color/scrim treatment (natural, desaturated, monochrome, dark_scrim, brand_tint) matching style_dna.json.',
      parameters: {
        image: {
          type: 'string',
          required: true,
          description: 'Path to source image.',
        },
        style_dna: {
          type: 'string',
          required: true,
          description: 'Path to style_dna.json.',
        },
        width: {
          type: 'integer',
          description: 'Target width in pixels (default: 960).',
        },
        height: {
          type: 'integer',
          description: 'Target height in pixels (default: 640).',
        },
        out: {
          type: 'string',
          required: true,
          description: 'Output PNG path (e.g., workspace/output/photo_styled.png).',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      async execute(args, exec) {
        const cliArgs = [
          '--image',
          args.image,
          '--style-dna',
          args.style_dna,
          '--out',
          args.out,
        ];
        if (args.width !== undefined) {
          cliArgs.push('--width', String(args.width));
        }
        if (args.height !== undefined) {
          cliArgs.push('--height', String(args.height));
        }
        return (await runPythonScript('style_image_asset.py', cliArgs, {
          projectRoot,
          signal: exec.signal,
        })) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'build_styled_pptx',
      description:
        'Build a precision 16:9 PowerPoint (.pptx) deck from slide_composition.json and style_dna.json for Mode A (PPTX -> Canva MCP).',
      parameters: {
        style_dna: {
          type: 'string',
          required: true,
          description: 'Path to style_dna.json.',
        },
        composition: {
          type: 'string',
          required: true,
          description: 'Path to slide_composition.json.',
        },
        out: {
          type: 'string',
          required: true,
          description: 'Output PPTX path (e.g., workspace/output/generated_deck.pptx).',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      async execute(args, exec) {
        return (await runPythonScript(
          'build_styled_pptx.py',
          ['--style-dna', args.style_dna, '--composition', args.composition, '--out', args.out],
          { projectRoot, signal: exec.signal },
        )) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'deck_cohesion_metrics',
      description:
        'Compute quantitative Deck Cohesion metrics (whitespace ratio, accent color coverage %, and safe margin compliance) on a rendered preview PNG.',
      parameters: {
        preview: {
          type: 'string',
          required: true,
          description: 'Path to rendered slide preview PNG (e.g., workspace/output/preview_v1.png).',
        },
        style_dna: {
          type: 'string',
          required: true,
          description: 'Path to style_dna.json.',
        },
        out: {
          type: 'string',
          description: 'Optional JSON output file path (e.g., workspace/output/cohesion_metrics.json).',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      isConcurrencySafe: (args) => args.out === undefined,
      async execute(args, exec) {
        const cliArgs = ['--preview', args.preview, '--style-dna', args.style_dna];
        if (args.out) {
          cliArgs.push('--out', args.out);
        }
        return (await runPythonScript('deck_cohesion_metrics.py', cliArgs, {
          projectRoot,
          signal: exec.signal,
        })) as JsonValue;
      },
    }),
  );

  ctx.tools.register(
    defineTool({
      name: 'audit_conference_composition',
      description:
        'Check conference slides for readable type, 36-word limit, contrast, and safe margins before rendering.',
      parameters: {
        style_dna: {
          type: 'string',
          required: true,
          description: 'Path to style_dna.json.',
        },
        composition: {
          type: 'string',
          required: true,
          description: 'Path to slide_composition.json.',
        },
        out: {
          type: 'string',
          description: 'Optional audit JSON output path.',
        },
      },
      output: {
        schema: { type: 'json' },
        render: renderJsonResult,
      },
      timeoutMs: 120_000,
      isConcurrencySafe: (args) => args.out === undefined,
      async execute(args, exec) {
        const cliArgs = ['--style-dna', args.style_dna, '--composition', args.composition];
        if (args.out) {
          cliArgs.push('--out', args.out);
        }
        return (await runPythonScript('audit_conference_composition.py', cliArgs, {
          projectRoot,
          signal: exec.signal,
        })) as JsonValue;
      },
    }),
  );
}
