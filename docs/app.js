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
  $('#place span').textContent=scenes[scene][1];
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
function render(){
  const q=search.value.trim().toLowerCase();
  filtered=film[version].shots.filter(s=>(!region.value||s.region===region.value)&&
    (s.id.includes(q)||[s.area,s.region,s.title,s.en,s.plate==='P'?'洱海 大理':''].join(' ').toLowerCase().includes(q)));
  const total=filtered.length, start=(page-1)*size, end=Math.min(total,start+size);
  $('#count').textContent=total ? `第 ${start+1}–${end} 镜 · 共 ${total} 镜` : '未找到匹配的镜头';
  $('#playVersion').innerHTML=icon('play')+(version==='180'?'播放三分钟版':'播放 20 秒版');
  $('#grid').innerHTML=filtered.slice(start,end).map(s=>`
    <button class="card" data-id="${s.id}" aria-label="查看第 ${s.id} 镜 ${esc(s.title)} 的分镜与提示词">
      <span class="frame"><img loading="lazy" width="640" height="360" src="${version}/${s.id}.jpg" alt=""><em>${s.id}</em></span>
      <span class="line"><strong>${esc(s.title)}</strong><small>${time(s.start)}</small></span>
    </button>`).join('');
  $$('.card').forEach((b,i)=>b.onclick=()=>showShot(version,start+i,filtered));
  const last=Math.ceil(total/size), controls=$('#pages');
  controls.hidden=last===1;
  if(!total){
    controls.innerHTML='<button class="reset">清除筛选，查看全部分镜</button>';
    controls.firstChild.onclick=()=>switchVersion(version);
    return;
  }
  let html=`<button aria-label="上一页" data-page="${page-1}" ${page===1?'disabled':''}>${icon('left')}</button>`;
  let prev=0;
  for(let i=1;i<=last;i++){
    if(i!==1&&i!==last&&Math.abs(page-i)>1)continue;
    if(i-prev>1)html+='<span>…</span>';
    html+=`<button aria-label="第 ${i} 页" data-page="${i}" ${i===page?'aria-current="page"':''}>${i}</button>`;
    prev=i;
  }
  controls.innerHTML=html+`<button aria-label="下一页" data-page="${page+1}" ${page===last?'disabled':''}>${icon('right')}</button>`;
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
function copyButton(){return '<button class="clipboard">'+icon('copy')+'复制提示词</button>'}
async function copy(e){
  const b=e.currentTarget, paragraph=b.previousElementSibling;
  try{
    await navigator.clipboard.writeText(paragraph.textContent);
    b.textContent='已复制';
  }catch{
    const range=document.createRange();
    range.selectNodeContents(paragraph);
    const sel=window.getSelection();sel.removeAllRanges();sel.addRange(range);
    b.textContent='已选中，请手动复制';
  }
  setTimeout(()=>b.innerHTML=icon('copy')+'复制提示词',2400);
}
function showShot(v,i,list=film[v].shots){
  activeVersion=v;activeList=list;activeIndex=i;
  const s=list[i], full=v==='180', folder=raw+(full?'180s/work/':'20s/project/')+'plates/';
  const ref=s.plate==='P';
  const title=full?(ref?'底图 A 的生成提示词':s.cell==='单幅'?'图像生成原词':'单幅复做提示词'):(s.id==='007'||s.id==='039'?'画面复用指令':'中文单幅提示词 · 教学改写');
  const original=key=>`<details><summary>${key}.png · ${key==='P'?'基于 A 的编辑指令':'完整生成原词'}</summary><p>${esc(film.plates[key])}</p>${copyButton()}</details>`;
  $('#position').textContent=(full?'三分钟版':'20 秒版')+'　'+s.id+' / '+film[v].shots.length;
  $('#back').disabled=i===0;$('#forward').disabled=i===list.length-1;
  $('#detail').innerHTML=`<div id="still">
    <img src="${v}/${s.id}.jpg" alt="${esc(s.title)}的成片截图">
    <button class="primary" id="seek">${icon('play')}从此镜播放</button>
    <p>${time(s.start,true)} – ${time(s.end,true)}　·　${s.end-s.start} 帧<br>时间码为分、秒、帧，每秒 30 帧。<br>
    <a href="${folder+s.plate}.png" target="_blank" rel="noopener">${s.plate}.png · ${s.cell} ↗</a>　弧顶高度 ${s.y}
    ${ref?`<br><a href="${folder}A.png" target="_blank" rel="noopener">编辑参考图 A.png ↗</a>`:''}</p>
  </div><div id="copyarea">
    <h2 id="name">${esc(s.title)}</h2>
    <p>${[...new Set([s.region,s.area])].filter(Boolean).join(' · ')} ${esc(s.en)}</p>
    <h3>运镜与剪辑</h3><p>${esc(s.motion)}</p>
    ${s.check?'<h3>画面检查</h3><p>'+esc(s.check)+'</p>':''}
    <h3>${title}</h3>
    <div class="word"><p>${esc(s.prompt)}</p>${copyButton()}</div>
    ${ref?'<p>先生成 A，再以 A 为参考图编辑出无人骑行道 P。</p>':''}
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
  $('#now').textContent=s.id+'　'+s.title;
}
function play(v,start=0){
  playing=v;
  if(shot.open)shot.close();
  $('#problem').hidden=true;
  $('#edition').textContent=v==='180'?'三分钟版':'20 秒版';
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
function guide(v){
  $$('[data-guide]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.guide===v));
  $('#steps').innerHTML=film[v].steps.map(([title,body],i)=>
    `<details ${i===0?'open':''}><summary><span>${pad(i+1)}</span>${esc(title)}</summary><p>${esc(body)}</p></details>`).join('');
}
$$('[data-guide]').forEach(b=>b.onclick=()=>guide(b.dataset.guide));
$('#packages').innerHTML=['180','20'].map(v=>{
  const full=v==='180',url=release+v+'s-';
  return `<article class="package" style="--photo:url(media/${full?'P':'C'}.webp)">
    <h3>${full?'三分钟版 · 148 镜':'20 秒版 · 39 镜'}</h3>
    <a class="primary" href="${url}source.zip">${icon('download')}下载完整工程 <small>${full?'238':'105'} MB</small></a>
    <div class="links"><a href="${url}1080p.mp4">高清成片</a><a href="${url}prompts.txt">提示词 TXT</a>
    <a href="${url}${full?'atlas':'making-of'}.pdf">${full?'分镜册':'教程'} PDF</a>
    <a href="${repo}/blob/main/yunnan/${v}s/${full?'work':'project'}/README.md" target="_blank" rel="noopener">重建指南 ↗</a></div>
  </article>`;
}).join('');
switchVersion('180');
