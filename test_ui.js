// Offline logic checks using a small DOM stub. No visual or browser assertions.
const fs=require('fs'),vm=require('vm'),assert=require('assert').strict
const html=fs.readFileSync(__dirname+'/BST-005-Release-Review.html','utf8')
const records=fs.readFileSync(__dirname+'/boundary.jsonl','utf8').trim().split('\n').map(x=>JSON.parse(x))
class Element {
 constructor(){this.nodes=[];this.value='0';this.hidden=false}
 set textContent(t){this.nodes=t===''?[]:[t]}
 get textContent(){return this.nodes.map(x=>typeof x==='string'?x:x.textContent).join('')}
 append(...x){this.nodes.push(...x)}
 add(x){this.nodes.push(x)}
 focus(){this.focused=true}
 setAttribute(k,v){this[k]=v}
}
const map=Object.fromEntries(Array.from(html.matchAll(/ id="([^"]+)"/g),m=>[m[1],new Element()]))
const document={getElementById:k=>map[k],createElement:()=>new Element()}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document,Option:class{constructor(k,v){this.label=k;this.value=v}}})
assert.equal(map.client.nodes.length,32)
let count=0
for(const action of ['hold','ship']){
 map[action].onclick()
 assert.equal(map.review.hidden,false)
 assert.equal(map.client.value,'0')
 for(let i=0;i<32;i++){
  map.client.value=String(i);map.client.onchange()
  assert.equal(map.client.nodes[i].label,records[i].id)
  for(const arm of ['reviewed','merged']){
   const item=records[i][arm],q=item.requests[0]
   assert.equal(map.after.textContent,q.method+' '+q.path+'?'+new URLSearchParams(q.query))
   assert.equal(map.answers.textContent.endsWith(JSON.stringify(item.answer)),true)
   assert.equal(map.result.textContent.startsWith('Same'),JSON.stringify(item.answer)===JSON.stringify(records[i].legacy.answer))
   assert.equal(map.cells.nodes.length,32)
   assert.equal(map.totals.textContent.startsWith(arm==='merged'?'32':'20'),true)
   map.toggle.onclick();count++
  }
 }
 map.reset.onclick();assert.equal(map.review.hidden,true)
}
console.log(count,'scripted client/choice/repair states passed')
const samples=fs.readFileSync(__dirname+'/reservations.jsonl','utf8').trim().split('\n').map(x=>JSON.parse(x))
for(const row of samples){
 map.case.value=row.id;map.case.onchange()
 const writes=row.reviewed.writes.map(([where,order])=>where==='east'?'East · 2 units':order.endsWith('=3')?'West · 3 units':'West · 2 units')
 assert.equal(map.recorded.textContent,writes.join(' + '))
 assert.equal(map.flag.textContent,row.id==='unchanged'?'Matched':'Review difference')
}
console.log('Five inventory states passed')
