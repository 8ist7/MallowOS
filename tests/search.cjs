const assert=require('node:assert/strict');
const destination=require('../apps/browser/search.js');
for(const [name,host] of [['DuckDuckGo','duckduckgo.com'],['Brave','search.brave.com'],['Google','www.google.com'],['Bing','www.bing.com']]){
  const phrase='भारत & water + 100% #?';
  const result=new URL(destination(phrase,name));
  assert.equal(result.protocol,'https:');
  assert.equal(result.hostname,host);
  assert.deepEqual([...result.searchParams],[['q',phrase]]);
}
for (const value of ['javascript:alert(1)','data:text/html,x','file:///tmp/x','ftp://example.com','https://user:pw@example.com','   ','https://bad address','https://example.test:99999']){
  assert.throws(()=>destination(value,'Google'));
}
assert.equal(destination('example.org/hello?x=1','Bing'),'https://example.org/hello?x=1');
assert.equal(destination('http://localhost:8000','Bing'),'http://localhost:8000/');
assert.equal(new URL(destination('उदाहरण.भारत','Google')).hostname,new URL('https://उदाहरण.भारत').hostname);
assert.equal(new URL(destination('site:debian.org linux','Google')).searchParams.get('q'),'site:debian.org linux');
console.log('PASS: provider URLs, Unicode encoding, address detection, disallowed input and port bounds');
// Execute the shipping form handler without sending any queries to a provider.
const vm=require('node:vm'), fs=require('node:fs');
const nodes={form:{},'#q':{value:'C++ & math'},'#engine':{value:'DuckDuckGo'},'#message':{}};
const config=new Map();
let loaded,prevented=false;
vm.runInNewContext(fs.readFileSync(require.resolve('../apps/browser/search.js'),'utf8'),{
  URL,document:{querySelector:key=>nodes[key]},location:{assign:url=>loaded=url},
  localStorage:{getItem:key=>config.get(key),setItem:(key,value)=>config.set(key,value)}
});
const submit=()=>nodes.form.onsubmit({preventDefault(){prevented=true;}});
submit();
assert.ok(prevented);
assert.equal(loaded,'https://duckduckgo.com/?q=C%2B%2B+%26+math');
nodes['#engine'].value='Brave';
nodes['#engine'].onchange();
assert.equal(config.get('provider'),'Brave');
submit();
assert.equal(loaded,'https://search.brave.com/search?q=C%2B%2B+%26+math');
nodes['#q'].value='javascript:alert(0)';
loaded=null;
submit();
assert.equal(loaded,null);
assert.ok(nodes['#message'].textContent);
console.log('PASS: submit handler, provider change and blocked script navigation in isolated JS test');
const crypto=require('node:crypto');
const portable=fs.readFileSync('releases/Mallow-Search.html','utf8');
for (const tag of ['style','script']){
 const content=portable.split('<'+tag+'>')[1].split('</'+tag+'>')[0];
 assert.ok(portable.includes("'sha256-"+crypto.createHash('sha256').update(content).digest('base64')+"'"));
 if(tag==='script') assert.equal(content,fs.readFileSync(require.resolve('../apps/browser/search.js'),'utf8'));
}
console.log('PASS: portable page matches browser search code and integrity policy');
