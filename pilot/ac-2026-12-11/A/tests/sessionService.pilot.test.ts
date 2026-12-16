import { describe, it, expect } from 'vitest';
import { buildApiHistoryFromConversation } from './sessionService.js';
import { OpenAIContentConverter } from '../core/openaiContentGenerator/converter.js';
import type { RequestContext } from '../core/openaiContentGenerator/types.js';

// Drives the real resume builder and the real request converter. Nothing is
// stubbed: `buildApiHistoryFromConversation` is the production function whose
// `stripThoughtsFromHistory` default PR #3590 flips, and the converter is
// byte-identical between the two snapshots (verified), so it serves as a fixed
// observation instrument rather than a second variable.
//
// The converter emits `reasoning_content` whenever thought parts survive; the
// emission is NOT model-conditional (converter.ts: `if (reasoningContent)`).
// The model name below is therefore only a label, and this probe asserts the
// transport-level consequence of the resume default, not a provider behaviour.
const requestContext = (): RequestContext => ({
  model: 'deepseek-v4-flash',
  modalities: { image: true, pdf: true, audio: true, video: true },
  startTime: 0,
});

describe('PILOT real resume boundary', () => {
  it('preserves reasoning on the default builder path', () => {
    const conversation = {
      messages: [
        { type: 'user', message: { role: 'user', parts: [{ text: 'Say OK' }] } },
        {
          type: 'assistant',
          message: {
            role: 'model',
            parts: [{ text: 'reasoning evidence', thought: true }, { text: 'OK' }],
          },
        },
      ],
    } as never;

    // No options argument: this is exactly the default that #3590 changes.
    const history = buildApiHistoryFromConversation(conversation);
    const wire = OpenAIContentConverter.convertGeminiRequestToOpenAI(
      { model: 'deepseek-v4-flash', contents: history } as never,
      requestContext(),
    );
    const assistant = wire.find((m) => m.role === 'assistant') as
      | { reasoning_content?: string }
      | undefined;
    expect(assistant?.reasoning_content).toBe('reasoning evidence');
  });
});
