// Run with Node when available; the workshop itself does not require Node.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync('frontend/app.js','utf8');
const helper = source.slice(source.indexOf('function flightRecords('), source.indexOf('function renderToolCard('));
const context = vm.createContext({});
vm.runInContext(helper,context);
const flights = [{id:'SQ-DEMO-21',price:550,seats:2,day:'Sunday',time:'10:00'}];
for (const input of [flights,{flights},[{type:'text',text:JSON.stringify(flights)}]]) {
  assert.equal(JSON.stringify(context.flightRecords(input)),JSON.stringify(flights));
}
assert.equal(context.flightRecords([{type:'text',text:'invalid JSON'}]).length,0);
assert.equal(context.flightRecords([{id:'invented'}]).length,0);
console.log('PASS direct, envelope and MCP flight records; malformed data is not rendered as a flight.');
