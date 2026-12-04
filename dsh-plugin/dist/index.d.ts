import type { Context } from '@deepseek-ai/cordis';
export declare const name = "slide-taste-harness";
export declare const inject: readonly ["tools", "systemPrompt"];
/**
 * Register the Slide Taste Harness system instructions and 7 Python-backed tools onto DeepSeek Harness.
 */
export declare function apply(ctx: Context): void;
