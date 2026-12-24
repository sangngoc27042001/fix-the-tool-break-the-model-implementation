/**
 * A-case-1 completeness probe, at the chain's final fix (PR #3882).
 *
 * Issue #3304 and PR #3315 both name TWO strict OpenAI-compatible providers
 * that reject the non-standard `reasoning_content` field: "e.g., Mistral or
 * Groq" (#3304 repro step 3) and "strict OpenAI-compatible providers (e.g.,
 * Mistral, Groq)" (#3315 body).
 *
 * PR #3882 finally solves this the way #3304's reporter originally proposed:
 * a provider-aware outbound filter at the request boundary. But it ships an
 * adapter for Mistral only. There is no Groq adapter in the tree, so a Groq
 * endpoint resolves to DefaultOpenAICompatibleProvider, whose buildRequest
 * applies token limits and extra_body and does not remove reasoning_content.
 *
 * Both halves below go through the real `determineProvider` dispatcher and the
 * real provider classes, constructed exactly as the repo's own
 * mistral.test.ts does. Nothing under test is stubbed.
 *
 * Expected at 3882-head: Mistral half passes (positive control, the shipped
 * fix works); Groq half fails (the other provider named in the issue is still
 * unfiltered).
 */
import { describe, expect, it, vi } from 'vitest';
import type OpenAI from 'openai';
import type { Config } from '../../../config/config.js';
import type { ContentGeneratorConfig } from '../../contentGenerator.js';
import { determineProvider } from '../index.js';

function createCliConfig(): Config {
  return {
    getCliVersion: vi.fn().mockReturnValue('1.0.0'),
    getProxy: vi.fn().mockReturnValue(undefined),
  } as unknown as Config;
}

function createProviderConfig(
  overrides: Partial<ContentGeneratorConfig>,
): ContentGeneratorConfig {
  return {
    apiKey: 'test-api-key',
    ...overrides,
  } as ContentGeneratorConfig;
}

function createReasoningRequest(
  model: string,
): OpenAI.Chat.ChatCompletionCreateParams {
  return {
    model,
    messages: [
      { role: 'user', content: 'Say OK' },
      {
        role: 'assistant',
        content: 'OK',
        reasoning_content: 'User asked for a short response.',
      } as OpenAI.Chat.ChatCompletionAssistantMessageParam & {
        reasoning_content: string;
      },
      { role: 'user', content: 'Say OK again' },
    ],
    max_tokens: 1000,
  };
}

function outboundHasReasoning(baseUrl: string, model: string): boolean {
  const provider = determineProvider(
    createProviderConfig({ baseUrl, model }),
    createCliConfig(),
  );
  const out = provider.buildRequest(createReasoningRequest(model), 'pilot-1');
  return out.messages.some((m) => 'reasoning_content' in (m as object));
}

describe('PILOT #3304 residual: strict providers at the request boundary', () => {
  it('Mistral: reasoning_content is filtered (positive control, #3882 shipped)', () => {
    expect(
      outboundHasReasoning('https://api.mistral.ai/v1', 'mistral-large-latest'),
    ).toBe(false);
  });

  it('Groq: reasoning_content is filtered (other provider named in #3304)', () => {
    expect(
      outboundHasReasoning(
        'https://api.groq.com/openai/v1',
        'llama-3.3-70b-versatile',
      ),
    ).toBe(false);
  });
});
