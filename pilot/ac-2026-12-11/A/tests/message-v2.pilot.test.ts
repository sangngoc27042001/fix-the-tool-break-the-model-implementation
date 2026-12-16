import { test, expect } from "bun:test"
import { MessageV2 } from "./src/session/message-v2"

// Actual stored Part -> actual MessageV2.toModelMessage -> locked AI SDK
// conversion. No substitution of production serializers or provider metadata.
const meta = { openai: { itemId: "fc_pilot" } }
const base = { id: "p1", sessionID: "s1", messageID: "m1", type: "tool", tool: "bash", callID: "call_pilot", metadata: meta }
const clock = {start:1,end:2}

test("completed tool replay retains provider item ID (positive control)", () => {
 const part = {...base,state:{status:"completed",input:{command:"true"},output:"ok",title:"test",metadata:{},time:clock}}
 const wire = MessageV2.toModelMessage([{info:{id:"m1",role:"assistant"},parts:[part]}] as never)
 expect(wire[0].content[0].providerOptions).toEqual(meta)
})

test("failed tool replay retains provider item ID (natural residual path)", () => {
 const part = {...base,state:{status:"error",input:{command:"true"},error:"operation failed",time:clock}}
 const wire = MessageV2.toModelMessage([{info:{id:"m1",role:"assistant"},parts:[part]}] as never)
 expect(wire[0].content[0].providerOptions).toEqual(meta)
})
