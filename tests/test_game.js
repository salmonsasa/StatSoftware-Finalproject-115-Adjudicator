(function testGame() {
  const $ = selector => document.querySelector(selector);
  const click = selector => {
    if (!$(selector)) throw Error(selector + " " + $("#modal-body").textContent.slice(0,100));
    $(selector).click();
  };
  const check = (ok, label) => { if (!ok) throw Error(label); };
  for (let i=0; i<300; i++) {
    const maze = generateMaze(i);
    check(orderedReachable(maze.grid, maze.stations) &&
      JSON.stringify(maze) === JSON.stringify(generateMaze(i)), "seed "+i);
  }
  function walk(target) {
    const queue = [[state.player, []]], seen = new Set();
    for (const [p, path] of queue) {
      if (seen.has(p.r*8+p.c)) continue;
      seen.add(p.r*8+p.c);
      if (p.r === target.r && p.c === target.c) {
        for (const {r,c} of path) {
          click('.tile[data-r="'+r+'"][data-c="'+c+'"]');
          if ($("#ghost-opts")) {
            const health=state.hp;
            click(".ghost-opt-btn");
            check(state.hp===health-(state.ghostHistory.at(-1).correct?0:10),"ghost hp");
            check($("#modal-feedback").textContent.includes("解析"),"ghost");
            click("#ghost-continue-btn");
          }
        }
        return;
      }
      for (const [dr,dc] of [[0,1],[0,-1],[1,0],[-1,0]]) {
        const r=p.r+dr,c=p.c+dc;
        if (state.grid[r]?.[c] && !state.stations.some(s=>s.id>target.id && s.r===r && s.c===c))
          queue.push([{r,c},path.concat({r,c})]);
      }
    }
    throw Error("no path");
  }
  if(!$("#home").hidden){click("#start");click("#skip");}
  check(lookupOK({test:"z",cumulative:.95},16,4)&&lookupOK({test:"z",cumulative:.95},16,5),"Z tie");
  check(!markerOK(.001,-.001)&&markerOK(1.64,1.64485)&&!markerOK(1.67,1.64485),"marker");
  check(!formulaOK({test:"z",xbar:1,mu0:1},{dist:"z",slots:["mu0","−","xbar","÷","sigma","÷","√","n"]}),"identity");
  const results = [];
  QUESTIONS_DATA.forEach((q,questionIdx)=>{
    startRound({questionIdx,seed:100+questionIdx});
    walk(state.stations[0]);
    const before = JSON.stringify([state.turns,state.hp,state.ghosts]);
    click("#modal-close-btn");
    click(".tile-player");
    click("#modal-close-btn");
    document.body.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",bubbles:true}));
    check(before===JSON.stringify([state.turns,state.hp,state.ghosts]),"reopen");
    click('[data-h1="'+q.h1+'"]');
    click("#back");
    walk(state.stations[1]);
    click("#btn-collect-clues");
    click("#back");
    walk(state.stations[2]);
    click('[data-dist="'+q.test+'"]');
    const hp=state.hp;
    click("#btn-calc-stat");
    check(state.hp===hp,"incomplete");
    for(const k of ["xbar","−","mu0","÷",q.test==="z"?"sigma":"s","÷","√","n"])click('[data-key="'+k+'"]');
    click("#clear");click("#undo");
    click("#modal-close-btn");
    const draft=JSON.stringify(state);
    click("#help");click('[data-section="reference"]');click("#forward");click("#book-close");
    check(draft===JSON.stringify(state),"guide preserves draft");
    click(".tile-player");
    click("#modal-close-btn");click(".tile-player");
    click("#btn-calc-stat");
    click("#back");
    walk(state.stations[3]);
    const old=state.hp;
    click("#confirm-table");
    check(old===state.hp && !$(".picked"),"empty table");
    const z=q.test==="z";
    const target=1-q.alpha/(q.h1==="ne"?2:1);
    const i=z?Math.round(100*Math.abs(q.crit)):0;
    const r=z?Math.floor(i/10):q.df-1,c=z?i%10:TABLES.columns.indexOf(target);
    check(!lookupOK(q,r+1,c)&&!lookupOK(q,r,(c+3)%10),"wrong row/column");
    click('[data-row="'+r+'"][data-col="'+c+'"]');
    click("#confirm-table");
    click("#back");
    walk(state.stations[4]);
    const start=state.hp;
    const mark=x=>{$("#coord").value=x;$("#coord").dispatchEvent(new Event("input"));};
    click("#mark");
    check(state.hp===start,"empty court");
    click('[data-tail="'+q.h1+'"]');
    mark(0);click("#mark");
    check(state.hp===start-10 && !state.court.phase,"boundary penalty");
    mark(q.crit);click("#mark");
    click("#modal-close-btn");click(".tile-player");
    click("#modal-close-btn");
    const savedCourt=JSON.stringify(state);
    click("#help");click('[data-section="reference"]');click("#enlarge");click("#shrink");click("#book-close");
    check(savedCourt===JSON.stringify(state),"guide preserves court");
    click(".tile-player");
    mark(-q.stat);click("#mark");
    check(state.hp===start-20 && state.court.phase===1,"signed stat");
    mark(q.stat);click("#mark");
    check(!/p\s*[=≈]|p 值|下一站|🔒/i.test($("#modal-body").textContent+$("#clues-grid").textContent+$("#question-select").textContent+$("#log-box").textContent),"leak");
    click(q.decision==="keep"?"#reject":"#keep");
    check(state.hp===start-30 && state.court.phase===2,"decision penalty");
    click("#"+q.decision);
    check(state.gameStatus==="victory" && $(".summary-list"),"victory");
    results.push([q.id,state.turns,state.ghostHistory.length]);
    click("#review-guide");
    check($('[data-section="walkthrough"]'),"review available");
    click("#book-close");
    click("#btn-victory-retry");
    check(!state.turns && !state.court.phase && !state.pick && state.hp===100 && !$("#clues-grid").textContent,"retry");
  });
  // A negative two-sided observation must not be replaced by its magnitude.
  startRound({questionIdx:2});
  state.question={...state.question,stat:-1.9599999999};
  state.currentStep=5;
  state.court={phase:1,boundary:state.question.crit,stat:null,tail:"ne"};
  state.clues.lookup="k";
  openStation5();
  $("#coord").value=1.96;$("#coord").dispatchEvent(new Event("input"));click("#mark");
  check(state.hp===90 && state.court.phase===1,"negative two-sided");
  $("#coord").value=-1.96;$("#coord").dispatchEvent(new Event("input"));click("#mark");
  check(state.court.phase===2 && state.court.stat===state.question.stat,"calibration");
  state.hp=10;
  click(state.question.decision==="reject"?"#keep":"#reject");
  check(state.gameStatus==="gameover" && state.hp===0,"court death");
  click("#btn-go-retry");
  // Isolate station rules from collisions on a deterministic test board.
  startRound({seed:123});
  state.grid = Array.from({length:8},()=>Array(8).fill(1));
  state.stations.forEach((s,i)=>Object.assign(s,{r:0,c:5-i}));
  state.ghosts = [{id:1,r:7,c:7,alive:true}];
  renderAll();
  for (let i=1; i<=5; i++) {
    click('[data-r="0"][data-c="1"]');
    click(".tile-player");
    document.body.dispatchEvent(new KeyboardEvent("keydown",{key:"Enter",bubbles:true}));
    check(state.hp===100-20*i && state.turns===2*i-1 && state.currentStep===1,"wrong order");
    if (i<5) {
      check(!state.modalOpen,"early verdict");
      click('[data-r="0"][data-c="0"]');
    }
  }
  check(state.gameStatus==="gameover" && $(".summary-list").textContent.includes("臨界值"),"death");
  click("#btn-go-retry");
  check(state.hp===100 && !state.logs.some(l=>l.tone==="bad"),"clean");
  state.grid = Array.from({length:8},()=>Array(8).fill(1));
  state.stations.forEach((s,i)=>Object.assign(s,{r:0,c:i+1}));
  state.ghosts = [{id:1,r:7,c:7,alive:true}];
  renderAll();
  click('[data-r="0"][data-c="1"]');
  const wrong = document.querySelector('[data-h1]:not([data-h1="'+state.question.h1+'"])');
  wrong.click();
  wrong.dispatchEvent(new MouseEvent("click",{detail:2,bubbles:true}));
  check(state.hp===80 && $("#modal-feedback").textContent==="答案錯誤，扣 20 HP","one penalty");
  click('[data-h1="'+state.question.h1+'"]');
  click("#back");
  click('[data-r="0"][data-c="0"]');
  const g=state.ghosts[0], {r,c}=g;
  click('[data-r="0"][data-c="1"]');
  click(".tile-player");
  check(Math.abs(g.r-r)+Math.abs(g.c-c)===1 && !state.modalOpen && state.turns===3 && state.currentStep===2,"pass");
  startRound();
  return results;
})()
