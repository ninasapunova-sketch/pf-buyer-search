import {POST} from '../app/api/clarify/route.ts'
import assert from 'node:assert/strict'
const call=async(message='Somewhere peaceful')=>(await (await POST(new Request('https://test/api/clarify',{method:'POST',headers:{origin:'https://test','content-type':'application/json','content-length':'70'},body:JSON.stringify({message})}))).json()).question
delete process.env.OPENAI_API_KEY
assert.equal(await call(),null)
process.env.OPENAI_API_KEY='mock'
let question='Which area would you prefer?'
global.fetch=async()=>Response.json({status:'completed',output:[{type:'message',content:[{text:question}]}]})
assert.equal(await call(),null)
assert.equal(await call('test@example.org'),null)
for(question of ['Guaranteed 8% yield','What is your phone number and budget?','SKIP','Which area?']) assert.equal(await call(),null)
global.fetch=async()=>{throw Error()}
assert.equal(await call(),null)
