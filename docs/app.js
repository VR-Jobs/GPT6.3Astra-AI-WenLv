'use strict';
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const repo = 'https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv';
const release = repo + '/releases/download/yunnan-v1.0.0/Yunnan-';
const raw = 'https://raw.githubusercontent.com/VR-Jobs/GPT6.3Astra-AI-WenLv/main/yunnan/';
const paths = {
  left:'M15 5l-7 7 7 7', right:'M9 5l7 7-7 7', down:'M6 9l6 6 6-6', up:'M5 14l7-7 7 7',
  external:'M6 18 18 6M7 6h11v11', close:'M5 5l14 14M19 5 5 19',
  play:'M6 4a1 1 0 0 1 1.5-.87l13 8a1 1 0 0 1 0 1.74l-13 8A1 1 0 0 1 6 20Z',
  download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 0 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  filter:'M3 5h18M6 12h12M9 19h6',
  copy:'M9 9h12v12H9ZM15 5V3H3v12h2'
};
function icon(key){
  return `<svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.7" fill="${key==='play'?'currentColor':'none'}"><path d="${paths[key]}"/></svg>`;
}
$$('[data-icon]').forEach(i=>i.innerHTML=icon(i.dataset.icon));
function esc(s){return s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')}
const pad = x=>String(x).padStart(2,'0');
function time(frame,exact=false){
  const base = pad(Math.floor(frame/1800))+':'+pad(Math.floor(frame/30)%60);
  return base+(exact ? ':'+pad(frame%30) : frame%30 ? '.'+Math.floor(frame%30/3) : '');
}

const scenes = [['D','德钦 · 梅里雪山',146],['P','大理 · 洱海',1],['N','元阳 · 哈尼梯田',61],['C','宁蒗 · 泸沽湖',136]];
let scene=0;
function change(delta){
  scene=(scene+delta+scenes.length)%scenes.length;
  if($('#scenes').children.length===1){
    scenes.slice(1).forEach(([code,label])=>{
      const image=new Image();
      image.src='media/'+code+'.webp';
      image.alt=label;
      $('#scenes').append(image);
    });
  }
  $$('#scenes img').forEach((n,i)=>n.classList.toggle('active',i===scene));
  updateLandscape();
  $('#index').textContent=pad(scene+1);
  $('.track b').style.width=(scene+1)*25+'%';
}
$('#prev').onclick=()=>change(-1);
$('#next').onclick=()=>change(1);
$('#place').onclick=()=>showShot('180',scenes[scene][2]-1);

let version='180', page=1, filtered=[], activeList=[], activeIndex=0, activeVersion;
const size=12, search=$('#search'), region=$('#region');
for (const v of new Set(film['180'].shots.map(s=>s.region))){
  if(!['片头','片尾','落版'].includes(v))region.add(new Option(v,v));
}
function updateRegions(){
  for(const option of [...region.options].slice(1)){
    option.textContent=tr(option.value,translations.regions[option.value]);
  }
}
const normal=value=>value.toLowerCase().replace(/[’']/g,'').replace(/[-·]+/g,' ').replace(/\s+/g,' ').trim();
function render(){
  const q=normal(search.value);
  filtered=film[version].shots.filter(s=>{
    const x=extras.get(s);
    const keywords=[s.id,s.area,s.region,s.title,s.en,x.area,translations.areas[s.region],s.plate==='P'?'洱海 大理 Erhai Dali':''];
    return (!region.value||s.region===region.value)&&normal(keywords.join(' ')).includes(q);
  });
  const total=filtered.length, start=(page-1)*size, end=Math.min(total,start+size);
  $('#count').textContent=total ? tr(`第 ${start+1}–${end} 镜 · 共 ${total} 镜`,`${start+1}–${end} of ${total} ${total===1?'shot':'shots'}`) : tr('未找到匹配的镜头','No matching shots');
  $('#playVersion').innerHTML=icon('play')+tr(version==='180'?'播放三分钟版':'播放 20 秒版','Play '+edition(version)+' film');
  $('#grid').innerHTML=filtered.slice(start,end).map(s=>`
    <button class="card" data-id="${s.id}" aria-label="${esc(tr(`查看第 ${s.id} 镜 ${s.title} 的分镜与提示词`,`Shot ${s.id} · ${shotTitle(s)} · Details and prompts`))}">
      <span class="frame"><img loading="lazy" width="640" height="360" src="${version}/${s.id}.jpg" alt=""><em>${s.id}</em></span>
      <span class="line"><strong>${esc(shotTitle(s))}</strong><small>${time(s.start)}</small></span>
    </button>`).join('');
  $$('.card').forEach((b,i)=>b.onclick=()=>showShot(version,start+i,filtered));
  const last=Math.ceil(total/size), controls=$('#pages');
  controls.hidden=last===1;
  if(!total){
    controls.innerHTML='<button class="reset">' + tr('清除筛选，查看全部分镜','Clear filters and show all shots') + '</button>';
    controls.firstChild.onclick=()=>switchVersion(version);
    return;
  }
  let html=`<button aria-label="${tr('上一页','Previous page')}"  data-page="${page-1}" ${page===1?'disabled':''}>${icon('left')}</button>`;
  let prev=0;
  for(let i=1;i<=last;i++){
    if(i!==1&&i!==last&&Math.abs(page-i)>1)continue;
    if(i-prev>1)html+='<span>…</span>';
    html+=`<button aria-label="${tr('第 '+i+' 页','Page '+i)}"  data-page="${i}" ${i===page?'aria-current="page"':''}>${i}</button>`;
    prev=i;
  }
  controls.innerHTML=html+`<button aria-label="${tr('下一页','Next page')}"  data-page="${page+1}" ${page===last?'disabled':''}>${icon('right')}</button>`;
  $$('[data-page]').forEach(b=>b.onclick=()=>{
    page=Number(b.dataset.page);render();
    $('.card').focus({preventScroll:true});
    $('#shots').scrollIntoView({behavior:'instant'});
  });
}
function switchVersion(v){
  version=v;
  $$('[data-version]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.version===v));
  region.value=search.value='';
  $('.select').hidden=v==='20';
  page=1;render();guide(v);
}
$$('[data-version]').forEach(b=>b.onclick=()=>switchVersion(b.dataset.version));
search.oninput=region.onchange=()=>{page=1;render()};
const shot=$('#shot'), cinema=$('#cinema'), player=$('video');
for(const modal of [shot,cinema]){
  modal.querySelector('.close').onclick=()=>modal.close();
  modal.addEventListener('click',e=>{
    if(e.target!==modal)return;
    const r=modal.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close();
  });
}
function copyButton(){return '<button class="clipboard">'+icon('copy') + tr('复制提示词','Copy prompt')+'</button>'}
async function copy(e){
  const b=e.currentTarget, paragraph=b.previousElementSibling;
  try{
    await navigator.clipboard.writeText(paragraph.textContent);
    b.textContent=tr('已复制','Copied');
  }catch{
    const range=document.createRange();
    range.selectNodeContents(paragraph);
    const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);
    b.textContent=tr('已选中，请手动复制','Selected. Copy manually.');
  }
  setTimeout(()=>b.innerHTML=icon('copy')+tr('复制提示词','Copy prompt'),2400);
}
function showShot(v,i,list=film[v].shots){
  activeVersion=v;activeList=list;activeIndex=i;
  const s=list[i], full=v==='180', folder=raw+(full?'180s/work/':'20s/project/')+'plates/';
  const ref=s.plate==='P';
  const x=extras.get(s);
  const panel=tr(s.cell,{'单幅':'Single','上格':'Top','中格':'Middle','下格':'Bottom'}[s.cell]);
  const locationText=[...new Set(english?[translations.areas[s.region],x.area]:[s.region,s.area])].filter(Boolean).join(' · ');
  const title=full?(ref?tr('底图 A 的生成提示词 · 中译','Plate A · Original prompt'):
    s.cell==='单幅'?tr('图像生成提示词 · 中译','Original image prompt'):tr('单幅复做提示词','Single-image recreation prompt')):
    (s.id==='007'||s.id==='039'?tr('画面复用指令','Reuse instructions'):tr('单幅提示词 · 教学改写','Single-image teaching prompt'));
  const original=key=>`<details><summary>${key}.png · ${key==='P'?tr('基于 A 的编辑指令 · 中译','Original edit using A'):tr('完整生成提示词 · 中译','Full original prompt')}</summary><p>${esc(tr(translations.plates[key],film.plates[key]))}</p>${copyButton()}</details>`;
  $('#position').textContent=edition(v)+'　'+s.id+' / '+film[v].shots.length;
  $('#back').disabled=i===0;$('#forward').disabled=i===list.length-1;
  $('#detail').innerHTML=`<div id="still">
    <img src="${v}/${s.id}.jpg" alt="${esc(shotTitle(s))} ${tr('成片截图','film still')}">
    <button class="primary" id="seek">${icon('play')}${tr('从此镜播放','Play from here')}</button>
    <p>${time(s.start,true)} – ${time(s.end,true)}　·　${s.end-s.start} ${tr('帧','frames')}<br>${tr('时间码为分、秒、帧，每秒 30 帧。','Timecode in minutes, seconds and frames at 30 fps.')}<br>
    <a href="${folder+s.plate}.png" target="_blank" rel="noopener">${s.plate}.png · ${panel} ↗</a>　${tr('弧顶高度','Crest at')} ${s.y}
    ${ref?`<br><a href="${folder}A.png" target="_blank" rel="noopener">${tr('编辑参考图','Reference')} A.png ↗</a>`:''}</p>
  </div><div id="copyarea">
    <h2 id="name">${esc(shotTitle(s))}</h2>
    <p>${esc(locationText)}${!english?' '+esc(s.en):''}</p>
    <h3>${tr('运镜与剪辑','Camera and editing')}</h3><p>${esc(tr(s.motion,x.motion))}</p>
    ${s.check?'<h3>'+tr('画面检查','Quality check')+'</h3><p>'+esc(tr(s.check,x.check))+'</p>':''}
    <h3>${title}</h3>
    <div class="word"><p>${esc(full?tr(x.prompt,s.prompt):tr(s.prompt,x.prompt))}</p>${copyButton()}</div>
    ${ref?'<p>'+tr('先生成 A，再以 A 为参考图编辑出无人骑行道 P。','Generate A first. Edit it into P to clear the cycle path.')+'</p>':''}
    ${ref&&!full?original('A'):''}
    ${!full||ref||s.cell!=='单幅'?original(s.plate):''}
  </div>`;
  $('#seek').onclick=()=>play(v,s.start);
  $$('.clipboard').forEach(b=>b.onclick=copy);
  if(!shot.open)shot.showModal();
  shot.scrollTop=0;
}
function step(delta){
  const i=activeIndex+delta;
  if(i>=0&&i<activeList.length)showShot(activeVersion,i,activeList);
}
$('#back').onclick=()=>step(-1);
$('#forward').onclick=()=>step(1);
shot.onkeydown=e=>{
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
};
let playing='180';
function current(){
  const frame=Math.floor(player.currentTime*30+0.0001);
  return film[playing].shots.find(s=>s.end>frame)||film[playing].shots.at(-1);
}
function sync(){
  const s=current();
  $('#now').textContent=s.id+'　'+shotTitle(s);
}
function play(v,start=0){
  playing=v;
  if(shot.open)shot.close();
  $('#problem').hidden=true;
  $('#edition').textContent=edition(v);
  $('#problem a').href=release+v+'s-1080p.mp4';
  cinema.showModal();
  if(player.dataset.v!==v){
    player.dataset.v=v;
    player.src='media/'+v+'.mp4';
  }
  player.currentTime=start/30;
  sync();
  player.play().catch(e=>{if(e.name!=='AbortError')$('#problem').hidden=false});
}
$('#watch').onclick=()=>play('180');
$('#playVersion').onclick=()=>play(version);
player.ontimeupdate=player.onseeked=player.onpause=sync;
player.onerror=()=>$('#problem').hidden=false;
cinema.onclose=()=>player.pause();
$('#inspect').onclick=()=>{
  player.pause();
  const i=Number(current().id)-1;
  cinema.close();showShot(playing,i);
};
let guideVersion='180';
function guide(v,expanded=[true]){
  guideVersion=v;
  $$('[data-guide]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.guide===v));
  const steps=english?translations[v].steps:film[v].steps;
  $('#steps').innerHTML=steps.map(([title,body],i)=>{
    if(!english)body=body.replace(/“Create one cinematic.*?”/,'“'+translations.prefix+'”')
      .replace('完整的实际三联生成提示词在附录','分镜详情下方可展开三联图提示词，切换到英文可查看原词');
    return `<details ${expanded[i]?'open':''}><summary><span>${pad(i+1)}</span>${esc(title)}</summary><p>${esc(body)}</p></details>`;
  }).join('');
}
$$('[data-guide]').forEach(b=>b.onclick=()=>guide(b.dataset.guide));
function packages(){
$('#packages').innerHTML=['180','20'].map(v=>{
  const full=v==='180',url=release+v+'s-';
  return `<article class="package" style="--photo:url(media/${full?'P':'C'}.webp)">
    <h3>${edition(v)} · ${film[v].shots.length} ${tr('镜','shots')}</h3>
    <a class="primary" href="${url}source.zip">${icon('download')}${tr('下载完整工程','Get full project')} <small>${full?'238':'105'} MB</small></a>
    <div class="links">
      <a href="${url}1080p.mp4">${tr('高清成片','HD film')}</a>
      <a download href="guide-${v}-${tr('zh','en')}.txt">${tr('中文教程与提示词 TXT','English guide & prompts TXT')}</a>
      <a href="${url}${full?'atlas':'making-of'}.pdf">${full?tr('中文分镜册','Storyboard (Chinese)'):tr('中文教程','Tutorial (Chinese)')} PDF</a>
      <a href="${repo}/blob/main/yunnan/${v}s/${full?'work':'project'}/README.md" target="_blank" rel="noopener">${tr('重建指南','Build notes (Chinese)')} ↗</a>
      <a href="${url}prompts.txt">${tr('原版提示词 TXT','Original workbook (Chinese)')}</a>
    </div>
  </article>`;
}).join('');
}
updateRegions();
updateLandscape();
packages();
switchVersion('180');

// Retain edits separately for each location type when the UI language changes.
let level=0, feedbackTimer;
const places=['','',''];
const field=$('#destination'), mode=$('#skillMode');
function updateSkill(){
  const prompt=tr("$skill-installer 请用 Git 稀疏检出安装 https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/tree/main/skills/manifest-wenlvbaokuan ，如果已有同名技能就停止。","$skill-installer Install https://github.com/VR-Jobs/GPT6.3Astra-AI-WenLv/tree/main/skills/manifest-wenlvbaokuan using Git sparse checkout. Stop if already installed.");
  $('#installPrompt').textContent=prompt;
  $('#installCodex').href='codex://new?prompt='+encodeURIComponent(prompt);
  $('#skillDocs').href=repo+'/blob/main/'+tr('README.md','README.en.md')+'#skill';
  field.placeholder=tr(['杭州','四川省','意大利'],['Hangzhou','Sichuan','Italy'])[level];
  const place=field.value.trim()||field.placeholder;
  const kind=tr(['城市','省份','国家'],['City','Province','Country'])[level];
  const task={
    full:tr('制作 3 分钟文旅宣传片，交付成片、双语逐镜提示词和工程。','Create a 3-minute travel film with bilingual shot prompts and a rebuildable project.'),
    short:tr('制作严格 20 秒的精选短片，使用 39 镜、600 帧。','Create a highlights film lasting exactly 20 seconds, with 39 shots and 600 frames.'),
    plan:tr('只做双语分镜与逐镜提示词，不生成图片或视频。','Write only a bilingual storyboard and per-shot prompts. Do not generate images or video.')
  };
  $('#invoke').textContent='$manifest-wenlvbaokuan '+place+' ('+kind+') '+task[mode.value];
  $('#copyNotice').textContent='';
}
$$('[data-level]').forEach(b=>b.onclick=()=>{
  level=Number(b.dataset.level);
  $$('[data-level]').forEach(btn=>btn.setAttribute('aria-pressed',btn===b));
  field.value=places[level];
  updateSkill();
});
field.oninput=()=>{places[level]=field.value;updateSkill()};
mode.onchange=updateSkill;
$$('[data-clip]').forEach(btn=>btn.onclick=async()=>{
  const target=$('#'+btn.dataset.clip);
  const status=$('#copyNotice');
  btn.after(status);
  clearTimeout(feedbackTimer);
  try{
    await navigator.clipboard.writeText(target.textContent);
    status.textContent=tr('已复制','Copied');
  }catch{
    const fold=target.closest('details');
    if(fold)fold.open=true;
    const selection=window.getSelection();
    selection.selectAllChildren(target);
    status.textContent=tr('已选中，请手动复制','Selected. Copy manually.');
  }
  feedbackTimer=setTimeout(()=>status.textContent='',3500);
});
updateSkill();
