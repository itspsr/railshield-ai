import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {webcrypto} from 'node:crypto';
const fixture=JSON.parse(readFileSync(new URL('../docs/assets/sample.json',import.meta.url),'utf8'));
const nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{value:'',textContent:'',dataset:{},hidden:true,replaceChildren(){},addEventListener(){}});return nodes.get(id)}
const sandbox={document:{getElementById:node,querySelector:node},window:{addEventListener(){}},navigator:{},fetch:async p=>({ok:true,json:async()=>p.endsWith('sample.json')?fixture:{}}),crypto:webcrypto,atob,TextDecoder,Uint8Array,Set,Date,JSON,Number,Error,URL,setTimeout,console};
vm.createContext(sandbox);
vm.runInContext(readFileSync(new URL('../docs/app.js',import.meta.url),'utf8'),sandbox);
const verify=token=>vm.runInContext('localVerify('+JSON.stringify(token)+')',sandbox);
assert.equal((await verify(fixture.token)).status,'valid');
assert.equal((await verify(fixture.token)).status,'duplicate');
assert.equal((await verify(fixture.altered)).status,'invalid');
assert.equal((await verify('invalid')).status,'invalid');
console.log('4/4 WebCrypto demo assertions passed');
