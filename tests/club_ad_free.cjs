const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const base = fs.readFileSync('compound/site/templates/base.html', 'utf8');
const gate = base.match(/<script>\n(\(function \(\) \{\n  window\.compoundClubAdFreeEnabled[\s\S]*?\}\)\(\);)\n<\/script>/)[1];
const loader = base.match(/<script>\n(if \(!window\.compoundClubAdFree\) \{[\s\S]*?\n\})\n<\/script>/)[1];
for (const [pref, blocked, expected] of [[null,false,false],['signup-requested',false,true],['123456789',false,false],[null,true,false]]) {
  const scripts = [], classes = [];
  const context = {window:{}, localStorage:{getItem(){if(blocked)throw Error('blocked'); return pref;}}, document:{
    documentElement:{classList:{add:x=>classes.push(x)}}, createElement:()=>({}), head:{appendChild:x=>scripts.push(x)}
  }};
  vm.runInNewContext(gate, context);
  vm.runInNewContext(loader, context);
  assert.equal(context.window.compoundClubAdFree,expected);
  assert.equal(scripts.length,expected?0:1);
  assert.equal(classes.includes('compound-club-ad-free'),expected);
}
const signup = fs.readFileSync('compound/site/static/compound-club.js','utf8');
const wmm = fs.readFileSync('compound/site/static/wheres-my-money-ads.js','utf8');
vm.runInNewContext(wmm,{window:{compoundClubAdFree:true},document:{querySelectorAll(){throw Error('member ad slots must not initialise');}}});
assert(signup.includes('window.compoundClubAdFreeEnabled === true && preferenceSaved'));
console.log('PASS: member loader blocked, visitors and unavailable storage retain ads, manual tool ads blocked');
