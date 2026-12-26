// ChatGPT-bildekø (sist 26.12.2026). Lim inn på chatgpt.com (NY chat for hver ca. 30 bilder), sett window.QA=[["navn","prompt"],…] og window.SFX, kjør run(1).
// Køen lagres i localStorage 'ffq' så den tåler ny innlasting: QA=JSON.parse(localStorage.getItem('ffq')). Slett 'ffq' når alt er ferdig.
// Bildene lastes bare når de er synlige: scr() legger den siste bestillingen øverst, så bildet under er i syne. IKKE bytt ut IntersectionObserver (krasjer siden).
// imgFor(prompt) finner bildet som hører til riktig bestilling. Status: LOG.join('; '). For å starte på nytt: GEN=2; run(2).
window.STOP=false;window.LOG=[];window.GEN=1;
const wk=new Worker(URL.createObjectURL(new Blob(['onmessage=e=>setTimeout(()=>postMessage(e.data[0]),e.data[1])'])));let wid=0;const wm={};wk.onmessage=e=>{wm[e.data]&&wm[e.data]();delete wm[e.data]};
window.sl=ms=>new Promise(r=>{const i=++wid;wm[i]=r;wk.postMessage([i,ms])});
window.SFX=window.SFX||" Cinematic, atmospheric and photorealistic, Nordic folklore mood, natural colours, wide 16:9 landscape format, no text, no watermark.";
window.imgs=()=>[...document.querySelectorAll('main img')].filter(i=>i.src.startsWith('blob:')&&i.naturalWidth>=1000);
window.busy=()=>!!document.querySelector('[data-testid="stop-button"],button[aria-label="Stopp"],button[aria-label="Stop"]');
window.sendp=async t=>{const ed=document.querySelector('.ProseMirror');if(!ed)return false;ed.focus();if(ed.innerText.trim()){document.execCommand('selectAll');document.execCommand('delete')}document.execCommand('insertText',false,t);await sl(1500);const b=document.querySelector('button[aria-label="Send"],[data-testid="send-button"]');if(!b)return false;b.click();return true};
window.dl=async(src,name)=>{const bl=await (await fetch(src)).blob();const a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=name+'.png';document.body.appendChild(a);a.click();a.remove();return bl.size};
window.bub=()=>[...document.querySelectorAll('main *')].filter(e=>e.childElementCount===0&&e.textContent.startsWith('Create a new image'));
window.scr=()=>{const b=bub().pop();b&&b.scrollIntoView({block:'start'})};
window.imgFor=p=>{const B=bub(),I=imgs();for(let i=B.length-1;i>=0;i--){if(!B[i].textContent.includes(p))continue;const nx=B[i+1];const c=I.filter(m=>(B[i].compareDocumentPosition(m)&4)&&(!nx||(nx.compareDocumentPosition(m)&2)));if(c.length)return c.pop()}return null};
window.run=async g=>{let fail=0;while(QA.length&&!STOP&&g===GEN){const [k,p]=QA[0];let got=imgFor(p);if(!got){if(!await sendp('Create a new image (not based on earlier images): '+p+SFX)){LOG.push(k+' NOSEND');if(++fail>5)break;await sl(15000);continue}let t=0,idle=0;while(t<480&&!STOP&&g===GEN){await sl(4000);t+=4;scr();got=imgFor(p);if(got&&!busy())break;got=null;if(t>60&&!busy()){if(++idle>30)break}else idle=0}}
if(g!==GEN)return;if(got){await sl(3000);try{const s=await dl((imgFor(p)||got).src,k);LOG.push(k+' ok '+s);QA.shift();localStorage.setItem('ffq',JSON.stringify(QA));fail=0}catch(e){LOG.push(k+' dlerr '+e)}await sl(2000)}else{LOG.push(k+' noimg '+document.querySelector('main').innerText.slice(-120).replace(/\n/g,'/'));if(++fail>4){STOP=true;break}await sl(10000)}}LOG.push('END '+QA.length)};
