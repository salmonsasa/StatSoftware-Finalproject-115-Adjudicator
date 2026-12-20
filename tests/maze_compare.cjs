// From the root of the trusted local project at 26a578b, run node path/to/maze_compare.cjs
const fs=require('node:fs'),vm=require('node:vm')
const html=fs.readFileSync('src/game_template.html','utf8')
const code=html.slice(html.indexOf('function mulberry32('),html.indexOf('/* ================= Game Lifecycle'))
const clause='allOk && orderedReachable(grid, stations)'
if(!code.includes(clause))throw Error('Use the specified version')
function generator(text){ return vm.runInNewContext(text+'\ngenerateMaze',{STATION_META:[1,2,3,4,5].map(id=>({id}))}) }
// Independent depth-first search. Block sites not yet due.
function failure({grid,stations}){
 const id=p=>p.r*8+p.c
 let start=0
 for(let i=0;i<5;i++){
 const stack=[start],blocked=new Set(stations.slice(i+1).map(id)),seen=new Set()
 while(stack.length){
 const k=stack.pop(),r=k>>3,c=k%8
 if(seen.has(k)||blocked.has(k)||grid[r][c]!==1)continue
 seen.add(k)
 if(r>0)stack.push(k-8)
 if(r<7)stack.push(k+8)
 if(c>0)stack.push(k-1)
 if(c<7)stack.push(k+1)
 }
 start=id(stations[i]);if(!seen.has(start))return i+1
 }
 return 0
}
const base=generator(code.replace(clause,'allOk')),full=generator(code)
console.log('seed,baseline_first_blocked_stage,current_first_blocked_stage')
for(let seed=0;seed<300;seed++)console.log([seed,failure(base(seed)),failure(full(seed))].join(','))
