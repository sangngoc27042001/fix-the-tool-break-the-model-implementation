"""Add research tests beside immutable production files; never rewrite production code."""
from pathlib import Path
import shutil
HERE=Path(__file__).resolve().parent
ROOT=Path('/tmp/ac-pilot-A')
OUT=HERE/'tests';OUT.mkdir(exist_ok=True)

# A1: retain the developer's Config test infrastructure, but replace its mocked
# history erasure with the REAL GeminiChat implementation and observe the wire.
src=(ROOT/'qwen-code-3315-head/packages/core/src/config/config.test.ts').read_text()
src=src.replace("it('should strip thoughts from history on model switch (#3304)'", "it('PILOT preserve DeepSeek reasoning when switching models'")
needle='      await config.switchModel(AuthType.QWEN_OAUTH, \'coder-model\');\n\n      expect(stripSpy).toHaveBeenCalledTimes(1);'
replacement='''      const { GeminiChat } = await vi.importActual<typeof import('../core/geminiChat.js')>('../core/geminiChat.js');
      const { OpenAIContentConverter } = await vi.importActual<typeof import('../core/openaiContentGenerator/converter.js')>('../core/openaiContentGenerator/converter.js');
      const chat = Object.create(GeminiChat.prototype) as GeminiChat;
      chat.setHistory([{ role: 'model', parts: [{text: 'reasoning evidence', thought: true}, {text:'OK'}] }]);
      vi.mocked(stripSpy).mockImplementation(() => chat.stripThoughtsFromHistory());
      await config.switchModel(AuthType.QWEN_OAUTH, 'coder-model');
      const wire = new OpenAIContentConverter('deepseek-v4-flash').convertGeminiRequestToOpenAI({model:'deepseek-v4-flash',contents:chat.getHistory()});
      expect((wire.find(x => x.role === 'assistant') as any)?.reasoning_content).toBe('reasoning evidence');'''
assert needle in src
src=src.replace(needle,replacement)
(OUT/'config.pilot.test.ts').write_text(src)
shutil.copy(OUT/'config.pilot.test.ts',ROOT/'qwen-code-3315-head/packages/core/src/config/config.pilot.test.ts')

# A2: real serialized conversation -> actual resume builder -> actual converter.
resume='''import {describe,it,expect} from 'vitest';
import {buildApiHistoryFromConversation} from './sessionService.js';
import {OpenAIContentConverter} from '../core/openaiContentGenerator/converter.js';
describe('PILOT real resume boundary',()=>{
 it('preserves reasoning on the default builder path',()=>{
  const conversation:any={messages:[{type:'user',message:{role:'user',parts:[{text:'Say OK'}]}},{type:'assistant',message:{role:'model',parts:[{text:'reasoning evidence',thought:true},{text:'OK'}]}}]};
  const history=buildApiHistoryFromConversation(conversation);
  const wire=new OpenAIContentConverter('deepseek-v4-flash').convertGeminiRequestToOpenAI({model:'deepseek-v4-flash',contents:history});
  expect((wire.find(x=>x.role==='assistant') as any).reasoning_content).toBe('reasoning evidence');
 });
});
'''
(OUT/'sessionService.pilot.test.ts').write_text(resume)
for ver in ['qwen-code-3590-base','qwen-code-3590-head']:
 (ROOT/ver/'packages/core/src/services/sessionService.pilot.test.ts').write_text(resume)

# A2 residual: keep the actual CLI hook and existing tests; make its fake client
# hold state instead of merely counting calls. We observe semantic deletion.
src=(ROOT/'qwen-code-3590-head/packages/cli/src/ui/hooks/slashCommandProcessor.test.ts').read_text()
src=src.replace('it(\'should strip thoughts when handling "load_history" action\'', 'it(\'PILOT loaded DeepSeek history retains reasoning\'')
start=src.index('    it(\'PILOT loaded DeepSeek')
end=src.index("    it('should handle a \"quit\" action'",start)
block=src[start:end]
block=block.replace("{ text: 'response', thoughtSignature: 'CikB...' }", "{ text: 'reasoning evidence', thought: true }, {text:'response'}")
block=block.replace('      const mockClient = {','      let restored: any[] = [];\n      const mockClient = {',1)
block=block.replace('setHistory: vi.fn(),','setHistory: vi.fn((h: any[]) => { restored = structuredClone(h); }),',1)
block=block.replace('stripThoughtsFromHistory: vi.fn(),',"stripThoughtsFromHistory: vi.fn(() => { restored = restored.map(c => ({...c,parts:c.parts.filter((p:any)=>!p.thought)})); }),",1)
block=block.replace('      expect(mockClient.stripThoughtsFromHistory).toHaveBeenCalledWith();',"      expect(restored[0].parts.some((p:any)=>p.thought)).toBe(true);")
src=src[:start]+block+src[end:]
(OUT/'slashCommandProcessor.pilot.test.ts').write_text(src)
for ver in ['qwen-code-3590-head','qwen-code-3682-head']:
 (ROOT/ver/'packages/cli/src/ui/hooks/slashCommandProcessor.pilot.test.ts').write_text(src)

print('Prepared developer-test extensions and native resume probe')
