'use strict';
// Page copy stays next to the Chinese text it replaces. Bind text nodes once so
// icons, native video controls and active input elements survive a language change.
const lexicon = {
  '这里是云南 · Astra 文旅影像':'This Is Yunnan · Astra Films',
  '在线看《这里是云南》，沿一条弧线走过 16 个州市、129 个县市区。浏览两版影片的 187 个分镜、生成提示词和制作步骤，下载完整工程。':'Watch This Is Yunnan. Explore 187 shots, prompts and tutorials from both cuts and download the projects.',
  '文旅':'Films','影片':'Film','分镜与提示词':'Shots & prompts','制作流程':'Making of','资源下载':'Downloads',
  '在 GitHub 查看项目':'View project on GitHub','这里是云南':'This Is Yunnan',
  '一条弧线，串起云南 16 个州市、129 个县市区。':'One curve links 16 regions and 129 counties, cities and districts across Yunnan.',
  '播放全片':'Watch film','下载完整工程':'Get project','上一张风景':'Previous landscape','下一张风景':'Next landscape',
  '切换影片':'Choose a film','三分钟版':'3 min','20 秒版':'20 sec','按州市筛选':'Filter by region','全部州市':'All regions',
  '搜索地名、风物或镜号':'Place, subject or #','元阳哈尼梯田的弧形田埂':'The curved banks of the Hani rice terraces in Yuanyang',
  '从一条弧线开始':'Start with a curve',
  '把元阳的田埂、昆明的鲜花饼和普洱的茶山放在同一高度。切换画面时，眼睛仍能沿着那条弧线走。':'Line up the banks of the Yuanyang terraces, a rose pastry from Kunming and the tea hills of Pu’er. The eye follows the same curve across each cut.',
  '三分钟版 · 6 步':'3 min · 6 steps','20 秒版 · 11 步':'20 sec · 11 steps',
  '两套工程各自包含无字底图、配乐、时间线和渲染源码。使用 macOS 命令行重建，MP4 成片可单独下载。':'Each project includes clean plates, score, timeline and rendering code for the macOS command line. Download the finished MP4 separately.',
  '全部 15 份文件与校验值':'All 15 release files and checksums',
  'GPT6.3Astra-AI文旅 · 画面由 ImageGen 生成，结合程序动画制作。地貌与民俗细节经过艺术化处理。':'GPT6.3Astra · ImageGen artwork and procedural animation. Landscapes and cultural details are artistic interpretations.',
  '片名字体 Ma Shan Zheng ·':'Chinese title set in Ma Shan Zheng ·','字体许可':'Font licence','素材来源':'Credits (Chinese)',
  '返回顶部':'Back to top','上一镜':'Previous shot','下一镜':'Next shot','关闭分镜':'Close shot','影片放映':'Film player',
  '关闭播放器':'Close player','云南宣传片':'Yunnan travel film','查看当前分镜':'Explore this shot','无法播放视频，请':'Playback failed. ',
  '下载原片':'Download the film'
};
const labels=[];
for(const element of document.querySelectorAll('title,meta[name="description"],body *')){
  for(const node of element.childNodes){
    if(node.nodeType!==Node.TEXT_NODE)continue;
    const key=node.data.trim();
    if(Object.hasOwn(lexicon,key))labels.push([node,'data',node.data,node.data.replace(key,lexicon[key])]);
  }
  for(const attr of ['alt','placeholder','aria-label','content']){
    const node=element.getAttributeNode(attr);
    if(node && Object.hasOwn(lexicon,node.value))labels.push([node,'value',node.value,lexicon[node.value]]);
  }
}
let english=new URL(location.href).searchParams.get('lang')==='en';
const tr=(zh,en)=>english?en:zh;
const edition=v=>v==='180'?tr('三分钟版','3 min'):tr('20 秒版','20 sec');
for(const el of document.querySelectorAll('.langs')){
  el.setAttribute('role','group');
  el.innerHTML='<button data-lang="zh" lang="zh-CN" aria-label="中文">中文</button><button data-lang="en" lang="en" aria-label="English" title="English">EN</button>';
}
function localizeStatic(){
  document.documentElement.lang=tr('zh-CN','en');
  for(const [node,key,zh,en] of labels)node[key]=tr(zh,en);
  for(const el of document.querySelectorAll('.langs')){
    el.setAttribute('aria-label',tr('页面语言','Language'));
    for(const b of el.children)b.setAttribute('aria-pressed',b.dataset.lang===tr('zh','en'));
  }
}
const extras=new Map();
for(const v of ['180','20']){
  film[v].shots.forEach((shot,i)=>extras.set(shot,translations[v].shots[i]));
}
const shotTitle=s=>tr(s.title,extras.get(s).en);
const sceneNames=['Deqin · Meili Snow Mountain','Dali · Erhai Lake','Yuanyang · Hani Terraces','Ninglang · Lugu Lake'];
function updateLandscape(){
  $('#place span').textContent=tr(scenes[scene][1],sceneNames[scene]);
  $$('#scenes img').forEach((img,i)=>img.alt=tr(scenes[i][1],sceneNames[i]));
}
function changeLanguage(en,control){
  if(english===en)return;
  const anchor=control?.closest('section,header');
  const before=anchor?.getBoundingClientRect().top;
  const detailsOpen=selector=>$$(selector).map(d=>d.open);
  const expanded=detailsOpen('#steps details'), originals=detailsOpen('#detail details');
  const ratio=shot.scrollTop/Math.max(1,shot.scrollHeight-shot.clientHeight);
  english=en;
  const url=new URL(location.href);
  if(en)url.searchParams.set('lang','en');
  else url.searchParams.delete('lang');
  history.replaceState(null,'',url);
  localizeStatic();
  updateLandscape();
  updateRegions();
  render();
  guide(guideVersion,expanded);
  packages();
  if(shot.open){
    showShot(activeVersion,activeIndex,activeList);
    $$('#detail details').forEach((d,i)=>d.open=originals[i]);
    shot.scrollTop=ratio*(shot.scrollHeight-shot.clientHeight);
  }
  if(cinema.open){
    $('#edition').textContent=edition(playing);
    sync();
  }
  if(anchor)window.scrollBy({top:anchor.getBoundingClientRect().top-before,behavior:'instant'});
}
for(const b of document.querySelectorAll('[data-lang]')){
  b.onclick=()=>changeLanguage(b.dataset.lang==='en',b);
}
window.addEventListener('popstate',()=>changeLanguage(new URL(location.href).searchParams.get('lang')==='en'));
localizeStatic();
