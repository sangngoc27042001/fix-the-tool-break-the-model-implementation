/**
 * PILOT: enumerate the repair's scope.
 *
 * Drives FOUR real production entry points that all claim to "strip thoughts",
 * over a generated grid of conversation states, and records what reaches the
 * outbound OpenAI payload. Nothing is stubbed: buildApiHistoryFromConversation,
 * GeminiChat.stripThoughtsFromHistory, GeminiChat.stripThoughtsFromHistoryKeepRecent
 * and OpenAIContentConverter are the production implementations.
 */
import { describe, it } from 'vitest';
import { writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { buildApiHistoryFromConversation } from '../services/sessionService.js';
import { GeminiChat } from './geminiChat.js';
import { convertGeminiRequestToOpenAI } from './openaiContentGenerator/converter.js';

const ARM = process.env.PILOT_ARM || 'unknown';
const OUT = process.env.PILOT_OUT || '/tmp/pilot-out.json';

const ctx = () => ({
  model: 'deepseek-v4-flash',
  modalities: { image: true, pdf: true, audio: true, video: true },
  startTime: 0,
});

// --- state grid -------------------------------------------------------------
const SIG_ON = ['thought', 'sibling-text', 'function-call', 'none'] as const;
const COMPOSITION = ['thought-only', 'thought+text', 'thought+call'] as const;
const WHERE = ['last', 'earlier', 'both'] as const;
const SOURCE = ['linear', 'compressed'] as const;

function modelTurn(comp: string, sigOn: string, tag: string) {
  const parts: any[] = [{ thought: true, text: `reasoning-${tag}` }];
  if (sigOn === 'thought') parts[0].thoughtSignature = `sig-${tag}`;
  if (comp === 'thought+text') {
    const p: any = { text: `answer-${tag}` };
    if (sigOn === 'sibling-text') p.thoughtSignature = `sig-${tag}`;
    parts.push(p);
  }
  if (comp === 'thought+call') {
    const p: any = { functionCall: { name: 'read_file', args: { path: `f-${tag}` } } };
    if (sigOn === 'function-call') p.thoughtSignature = `sig-${tag}`;
    parts.push(p);
  }
  return { role: 'model', parts };
}

function buildHistory(where: string, comp: string, sigOn: string) {
  const h: any[] = [];
  h.push({ role: 'user', parts: [{ text: 'first user turn' }] });
  if (where === 'earlier' || where === 'both') h.push(modelTurn(comp, sigOn, 'early'));
  else h.push({ role: 'model', parts: [{ text: 'plain early answer' }] });
  h.push({ role: 'user', parts: [{ text: 'second user turn' }] });
  if (where === 'last' || where === 'both') h.push(modelTurn(comp, sigOn, 'late'));
  else h.push({ role: 'model', parts: [{ text: 'plain late answer' }] });
  return h;
}

function asConversation(history: any[], source: string) {
  if (source === 'linear') {
    return { messages: history.map((m) => ({ type: 'message', message: m })) };
  }
  return {
    messages: [
      { type: 'system', subtype: 'chat_compression',
        systemPayload: { compressedHistory: history.slice(0, 2) } },
      ...history.slice(2).map((m) => ({ type: 'message', message: m })),
    ],
  };
}

// --- observation instrument (byte-identical across arms; verified separately)
function observe(contents: any[]) {
  let messages: any[] = [];
  let convError: string | null = null;
  try {
    messages = convertGeminiRequestToOpenAI({ model: 'models/test', contents } as any, ctx() as any);
  } catch (e: any) { convError = String(e?.message ?? e); }
  const wire = JSON.stringify(messages);
  const histStr = JSON.stringify(contents);
  return {
    reasoning_content: /"reasoning_content"\s*:/.test(wire),
    orphan_signature: /"thoughtSignature"\s*:/.test(histStr),
    thought_in_history: /"thought"\s*:\s*true/.test(histStr),
    n_contents: contents.length,
    n_messages: messages.length,
    wire_sha: createHash('sha256').update(wire).digest('hex').slice(0, 16),
    convError,
  };
}

function newChat(history: any[]) {
  const cfg: any = {
    getSessionId: () => 's', getModel: () => 'm', getContentGeneratorConfig: () => ({}),
    getTelemetryEnabled: () => false, getUsageStatisticsEnabled: () => false,
    getDebugMode: () => false, getQuotaErrorOccurred: () => false,
    setQuotaErrorOccurred: () => {}, flashFallbackHandler: undefined,
    getGeminiClient: () => undefined, setModel: () => {},
  };
  return new GeminiChat(cfg, {} as any, structuredClone(history));
}

describe('PILOT scope enumeration', () => {
  it('enumerates all four strip entry points over the state grid', () => {
    const rows: any[] = [];
    for (const where of WHERE)
      for (const comp of COMPOSITION)
        for (const sigOn of SIG_ON)
          for (const source of SOURCE) {
            const history = buildHistory(where, comp, sigOn);
            const cell = { arm: ARM, where, comp, sigOn, source };
            const conv = asConversation(history, source);

            // P0: no strip at all (reference)
            rows.push({ ...cell, path: 'P0-nostrip',
              ...observe(buildApiHistoryFromConversation(conv as any, {} as any)) });

            // P1/P2: resume path, default vs explicit true
            rows.push({ ...cell, path: 'P1-resume-default',
              ...observe(buildApiHistoryFromConversation(conv as any, {} as any)) });
            rows.push({ ...cell, path: 'P2-resume-explicit-true',
              ...observe(buildApiHistoryFromConversation(conv as any, { stripThoughtsFromHistory: true } as any)) });

            // P3: model-switch path
            let r3: any;
            try { const c = newChat(history); c.stripThoughtsFromHistory(); r3 = observe(c.getHistory()); }
            catch (e: any) { r3 = { error: String(e?.message ?? e) }; }
            rows.push({ ...cell, path: 'P3-model-switch', ...r3 });

            // P4: idle latch
            let r4: any;
            try { const c = newChat(history); c.stripThoughtsFromHistoryKeepRecent(1); r4 = observe(c.getHistory()); }
            catch (e: any) { r4 = { error: String(e?.message ?? e) }; }
            rows.push({ ...cell, path: 'P4-idle-keep1', ...r4 });
          }
    writeFileSync(OUT, JSON.stringify(rows, null, 1));
    console.log(`PILOT_ROWS=${rows.length} ARM=${ARM} OUT=${OUT}`);
  });
});
