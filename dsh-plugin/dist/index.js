import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { resolvePackageRoot, runPythonScript } from './pythonRunner.js';
export const name = 'slide-taste-harness';
export const inject = ['tools', 'systemPrompt'];
function readIfExists(filePath) {
    if (!existsSync(filePath))
        return undefined;
    return readFileSync(filePath, 'utf-8').trim();
}
function loadHarnessInstructions(packageRoot) {
    const sections = [];
    const systemPrompt = readIfExists(path.join(packageRoot, 'SYSTEM_PROMPT.md'));
    if (systemPrompt) {
        sections.push(`<!-- SYSTEM_PROMPT.md -->\n${systemPrompt}`);
    }
    const rulesDir = path.join(packageRoot, '.agent', 'rules');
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
    const skillsDir = path.join(packageRoot, '.agent', 'skills');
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
function renderJsonResult(_args, value) {
    return [{ type: 'text', text: JSON.stringify(value, null, 2) }];
}
function resolveSessionCwd(ctx, exec) {
    try {
        const getter = ctx.get;
        const wd = typeof getter === 'function'
            ? getter.call(ctx, 'workingDirectory')
            : undefined;
        if (wd && typeof wd.get === 'function' && exec.agent) {
            return wd.get(exec.agent.session);
        }
    }
    catch {
        // Ignore when session workingDirectory is unavailable.
    }
    return undefined;
}
function makeTool(spec) {
    return {
        ...spec,
        output: {
            schema: { type: 'object', additionalProperties: true },
            render: renderJsonResult,
        },
        execute: spec.execute,
    };
}
/**
 * Register the Slide Taste Harness system instructions and 7 Python-backed tools onto DeepSeek Harness.
 */
export function apply(ctx) {
    const packageRoot = resolvePackageRoot();
    const instructions = loadHarnessInstructions(packageRoot);
    if (instructions) {
        const order = typeof ctx.systemPrompt?.getSectionOrder === 'function'
            ? ctx.systemPrompt.getSectionOrder('DEPLOYMENT_PERSONA_SUFFIX')
            : 10200;
        ctx.systemPrompt.section({
            name: 'slide-taste-harness:pipeline',
            order,
            text: instructions,
            interpolate: false,
        });
    }
    const runWithSession = (script, cliArgs, exec) => runPythonScript(script, cliArgs, {
        packageRoot,
        cwd: resolveSessionCwd(ctx, exec),
        signal: exec.signal,
    });
    ctx.tools.register(makeTool({
        name: 'extract_color_dna',
        description: 'Extract quantitative Color DNA (HEX palette, coverage %, and semantic color roles: background, surface, text_primary, text_muted, accent) from a reference slide image using K-Means clustering.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['image'],
            properties: {
                image: {
                    type: 'string',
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
        },
        timeoutMs: 120_000,
        isConcurrencySafe: (args) => typeof args === 'object' && args !== null && args.out === undefined,
        async execute(args, exec) {
            const cliArgs = ['--image', String(args.image)];
            if (args.clusters !== undefined) {
                cliArgs.push('--clusters', String(args.clusters));
            }
            if (args.out) {
                cliArgs.push('--out', String(args.out));
            }
            return runWithSession('extract_color_dna.py', cliArgs, exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'measure_text_fit',
        description: 'Measure whether text fits cleanly inside a normalized 16:9 slide bounding box (1280x720 ref) to prevent overflow or awkward wrapping before composing a slide.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['text', 'font_size', 'box_width_pct', 'box_height_pct'],
            properties: {
                text: {
                    type: 'string',
                    description: 'Text content to measure.',
                },
                font_size: {
                    type: 'number',
                    description: 'Font size in points (pt).',
                },
                box_width_pct: {
                    type: 'number',
                    description: 'Target bounding box width as percentage of slide width (0-100).',
                },
                box_height_pct: {
                    type: 'number',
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
        },
        timeoutMs: 60_000,
        isConcurrencySafe: () => true,
        async execute(args, exec) {
            const cliArgs = [
                '--text',
                String(args.text),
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
                cliArgs.push('--font-path', String(args.font_path));
            }
            return runWithSession('measure_text_fit.py', cliArgs, exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'render_styled_chart',
        description: 'Render a taste-aligned 300 DPI transparent PNG chart (bar, horizontal_bar, line, stacked_bar, donut) using palette and typography from style_dna.json.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['style_dna', 'spec', 'out'],
            properties: {
                style_dna: {
                    type: 'string',
                    description: 'Path to style_dna.json.',
                },
                spec: {
                    type: 'string',
                    description: 'Path to chart spec JSON file.',
                },
                out: {
                    type: 'string',
                    description: 'Output PNG path (e.g., workspace/output/chart_1.png).',
                },
            },
        },
        timeoutMs: 120_000,
        async execute(args, exec) {
            return runWithSession('render_styled_chart.py', ['--style-dna', String(args.style_dna), '--spec', String(args.spec), '--out', String(args.out)], exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'style_image_asset',
        description: 'Crop an image with smart focal bias, apply rounded corners, and apply color/scrim treatment (natural, desaturated, monochrome, dark_scrim, brand_tint) matching style_dna.json.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['image', 'style_dna', 'out'],
            properties: {
                image: {
                    type: 'string',
                    description: 'Path to source image.',
                },
                style_dna: {
                    type: 'string',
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
                    description: 'Output PNG path (e.g., workspace/output/photo_styled.png).',
                },
            },
        },
        timeoutMs: 120_000,
        async execute(args, exec) {
            const cliArgs = ['--image', String(args.image), '--style-dna', String(args.style_dna), '--out', String(args.out)];
            if (args.width !== undefined) {
                cliArgs.push('--width', String(args.width));
            }
            if (args.height !== undefined) {
                cliArgs.push('--height', String(args.height));
            }
            return runWithSession('style_image_asset.py', cliArgs, exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'build_styled_pptx',
        description: 'Build a precision 16:9 PowerPoint (.pptx) deck from slide_composition.json and style_dna.json for Mode A (PPTX -> Canva MCP).',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['style_dna', 'composition', 'out'],
            properties: {
                style_dna: {
                    type: 'string',
                    description: 'Path to style_dna.json.',
                },
                composition: {
                    type: 'string',
                    description: 'Path to slide_composition.json.',
                },
                out: {
                    type: 'string',
                    description: 'Output PPTX path (e.g., workspace/output/generated_deck.pptx).',
                },
            },
        },
        timeoutMs: 120_000,
        async execute(args, exec) {
            return runWithSession('build_styled_pptx.py', ['--style-dna', String(args.style_dna), '--composition', String(args.composition), '--out', String(args.out)], exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'deck_cohesion_metrics',
        description: 'Compute quantitative Deck Cohesion metrics (whitespace ratio, accent color coverage %, and safe margin compliance) on a rendered preview PNG.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['preview', 'style_dna'],
            properties: {
                preview: {
                    type: 'string',
                    description: 'Path to rendered slide preview PNG (e.g., workspace/output/preview_v1.png).',
                },
                style_dna: {
                    type: 'string',
                    description: 'Path to style_dna.json.',
                },
                out: {
                    type: 'string',
                    description: 'Optional JSON output file path (e.g., workspace/output/cohesion_metrics.json).',
                },
            },
        },
        timeoutMs: 120_000,
        isConcurrencySafe: (args) => typeof args === 'object' && args !== null && args.out === undefined,
        async execute(args, exec) {
            const cliArgs = ['--preview', String(args.preview), '--style-dna', String(args.style_dna)];
            if (args.out) {
                cliArgs.push('--out', String(args.out));
            }
            return runWithSession('deck_cohesion_metrics.py', cliArgs, exec);
        },
    }));
    ctx.tools.register(makeTool({
        name: 'audit_conference_composition',
        description: 'Check conference slides for readable type, 36-word limit, contrast, and safe margins before rendering.',
        parameters: {
            type: 'object',
            additionalProperties: false,
            required: ['style_dna', 'composition'],
            properties: {
                style_dna: {
                    type: 'string',
                    description: 'Path to style_dna.json.',
                },
                composition: {
                    type: 'string',
                    description: 'Path to slide_composition.json.',
                },
                out: {
                    type: 'string',
                    description: 'Optional audit JSON output path.',
                },
            },
        },
        timeoutMs: 120_000,
        isConcurrencySafe: (args) => typeof args === 'object' && args !== null && args.out === undefined,
        async execute(args, exec) {
            const cliArgs = ['--style-dna', String(args.style_dna), '--composition', String(args.composition)];
            if (args.out) {
                cliArgs.push('--out', String(args.out));
            }
            return runWithSession('audit_conference_composition.py', cliArgs, exec);
        },
    }));
}
//# sourceMappingURL=index.js.map