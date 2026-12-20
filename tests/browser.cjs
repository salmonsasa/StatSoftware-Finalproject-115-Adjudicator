// Optional development-only browser suite. Run from the project root.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {pathToFileURL} = require("node:url");
const path = require("node:path");
const url = pathToFileURL(path.resolve("index.html")).href;
const pages = JSON.parse(fs.readFileSync("src/guide.json","utf8"));
async function verify(browser,mobile){
  const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1360,height:960},
    hasTouch:mobile,isMobile:mobile,offline:true,reducedMotion:"reduce"});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  page.on("request",r=>{if(!r.url().startsWith("data:")&&r.url()!==url)errors.push(r.url());});
  const press=s=>mobile?page.tap(s):page.click(s);
  const stateText=()=>page.evaluate(()=>JSON.stringify(state,(_,v)=>v instanceof Set?[...v]:v));
  const shot=async name=>{
    if(process.env.CAPTURE)await page.screenshot({path:"docs/screenshots/guide-"+name+(mobile?"-mobile":"")+".jpg",quality:90});
  };
  page.setDefaultTimeout(4500);
  await page.goto(url);
  const home=await stateText();
  await press("#guide");
  await shot("index");
  async function read(section){
    await press('[data-section="'+section+'"]:not([data-index])');
    for(const [i,id] of pages[section].entries()){
      const valid=await page.evaluate(async id=>{
        const img=document.querySelector("#enlarge img");
        await img.decode();
        const book=document.querySelector("#book");
        return img.naturalWidth>0 && img.src===GUIDE.images[id] && book.scrollWidth<=book.clientWidth+1 &&
          document.querySelectorAll(".spread p").length===3 && document.body.scrollWidth<=innerWidth;
      },id);
      assert(valid,id);
      if(i===0){
        await shot(section);
        await press("#enlarge");
        await shot("zoom");
        await page.locator("#pan").evaluate(p=>p.scrollLeft=90);
        assert(await page.locator("#pan").evaluate(p=>p.scrollLeft>0));
        if(mobile)await press("#shrink");else await page.keyboard.press("Escape");
        await page.waitForSelector("#enlarge",{state:"visible"});
        if(mobile){await press("#forward");await press("#prev");}
        else {await page.keyboard.press("ArrowRight");await page.keyboard.press("ArrowLeft");}
        assert.equal(await page.locator("#book-title").textContent(),pages.pages[id][0]);
      }
      if(i+1<pages[section].length)await press("#forward");
    }
    await press("#contents");
  }
  for(const key of ["quick","reference","walkthrough"])await read(key);
  await press("#book-close");
  assert.equal(await stateText(),home);
  await press("#start");await press("#skip");
  if(mobile)await press(".tile-adjacent");
  else await page.keyboard.press(await page.evaluate(()=>document.querySelector(".tile-adjacent").dataset.r==="1"?"ArrowDown":"ArrowRight"));
  assert.equal(await page.evaluate(()=>state.turns),1);
  if(await page.locator("#ghost-opts").count()){
    await press(".ghost-opt-btn");await press("#ghost-continue-btn");
  } else if(await page.locator("#modal-close-btn").isVisible())await press("#modal-close-btn");
  const before=await stateText();
  await press("#help");
  assert.equal(await page.locator('[data-section]:not([data-section=reference])').count(),0);
  assert.deepEqual([...pages.reference].sort(),"departure mobile settings ghost hypothesis calculator sample boundary observation decision t-blank z-blank".split(" ").sort());
  await shot("field");
  await read("reference");
  await page.keyboard.press("Escape");
  await page.waitForSelector("#book",{state:"hidden"});
  await press("#help");await press("#book-close");
  assert.equal(await stateText(),before);
  await page.waitForFunction(()=>document.activeElement.id==="help");
  assert(!/\/\*__\w+__\*\/|__GATE__|__TILES__/.test(fs.readFileSync("index.html","utf8")));
  const runs=await page.evaluate(fs.readFileSync("tests/test_game.js","utf8"));
  assert.equal(runs.length,6);
  assert.deepEqual(errors,[]);
  console.log(mobile?"touch":"desktop",runs.length,"games, all guide pages, offline PASS");
  await page.close();
}
(async()=>{
  const browser=await chromium.launch({channel:process.env.CHROME_CHANNEL||"chrome"});
  try {for(const mobile of [false,true])await verify(browser,mobile);}
  finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
