// 웹냥이·뮤리꽁 덕담 편지: 두 화면(쓰기·읽기)이 같이 쓰는 코드
// 편지는 보내는 사람 브라우저에서 잠기고(공개 열쇠), 읽기 열쇠가 든 주소로만 풀린다. 읽기 열쇠는 이 저장소에 없다.
const DB='https://webnya-default-rtdb.asia-southeast1.firebasedatabase.app/mk3/mail/';
const WHO={
 wn:{name:'웹냥이',pub:'BF6c-tMwhUuMfvudWFNGXH_BaHm6UX0SItGCuYwSLOoNbAEaZRMbIsPiK3_p5jfODBuMZcQf-sKqznxoRk_XK_g'},
 mu:{name:'뮤리꽁',pub:'BPUXPz2vv_ssaa57LVbEotqHHWOSvw4NO3GA5S5B-xxcZ64K2RzBYzCzYTXS5XE-6n4I9d3jwsy6RB3Thh3fMyY'}
};
const Q=new URLSearchParams(location.search);
// 미리보기(깃허브 주소가 아닌 곳)에서는 서버에 보내지 않고 이 화면 안에서만 움직인다
const LIVE=location.hostname==='ahnickname.github.io'||window.__TESTDB;
const DBU=window.__TESTDB||DB;
const store={get(k,d){try{const v=localStorage.getItem('wn-letter-'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('wn-letter-'+k,JSON.stringify(v))}catch(e){}}};
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const b64=u=>{let s='';new Uint8Array(u).forEach(c=>s+=String.fromCharCode(c));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};
const un64=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
const EC={name:'ECDH',namedCurve:'P-256'};
async function aesKey(priv,pub,use){
 const bits=await crypto.subtle.deriveBits({name:'ECDH',public:pub},priv,256);
 const h=await crypto.subtle.importKey('raw',bits,'HKDF',false,['deriveKey']);
 return crypto.subtle.deriveKey({name:'HKDF',hash:'SHA-256',salt:new Uint8Array(0),info:new TextEncoder().encode('deokdam-1')},h,{name:'AES-GCM',length:256},false,[use]);
}
async function lock(who,obj){
 const pub=await crypto.subtle.importKey('raw',un64(WHO[who].pub),EC,false,[]);
 const me=await crypto.subtle.generateKey(EC,true,['deriveBits']);
 const k=await aesKey(me.privateKey,pub,'encrypt'),iv=crypto.getRandomValues(new Uint8Array(12));
 const d=await crypto.subtle.encrypt({name:'AES-GCM',iv},k,new TextEncoder().encode(JSON.stringify(obj)));
 return{e:b64(await crypto.subtle.exportKey('raw',me.publicKey)),v:b64(iv),d:b64(d)};
}
async function unlock(priv,r){
 const pub=await crypto.subtle.importKey('raw',un64(r.e),EC,false,[]);
 const k=await aesKey(priv,pub,'decrypt');
 return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:un64(r.v)},k,un64(r.d))));
}
const SUN='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="12" cy="12" r="5"/><path d="M12 1.5v3.6M12 18.9v3.6M1.5 12h3.6M18.9 12h3.6M4.6 4.6l2.5 2.5M16.9 16.9l2.5 2.5M4.6 19.4l2.5-2.5M16.9 7.1l2.5-2.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
const MOON='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.5 14.6A9 9 0 1 1 9.4 3.5a7.2 7.2 0 0 0 11.1 11.1Z"/></svg>';
WHO.wn.icon=SUN;WHO.mu.icon=MOON;
// 편지지 한구석 그림: 한지=매화 가지, 해돋이, 달밤, 첫눈 밤
const ART=[
'<svg viewBox="0 0 128 92" fill="none"><path d="M128 6C104 14 92 12 74 28S46 50 24 52M88 18c-2 10-8 18-18 24M58 40c-8-2-14-8-16-16" stroke="#6d5340" stroke-width="2.6" stroke-linecap="round" opacity=".75"/>'+[[74,28,8],[42,24,6.5],[24,53,7],[70,44,5],[104,12,6]].map(([x,y,r])=>[0,1,2,3,4].map(i=>{const a=i*1.2566-.6;return`<circle cx="${(x+Math.cos(a)*r*.72).toFixed(1)}" cy="${(y+Math.sin(a)*r*.72).toFixed(1)}" r="${(r*.56).toFixed(1)}" fill="currentColor" opacity=".82"/>`}).join('')+`<circle cx="${x}" cy="${y}" r="${(r*.3).toFixed(1)}" fill="#ffe7b0"/>`).join('')+'</svg>',
'<svg viewBox="0 0 128 92"><circle cx="82" cy="52" r="25" fill="currentColor" opacity=".9"/><path d="M8 66q22-20 42-5t36-3 42 5v29H8z" fill="#c98f74"/><path d="M8 78q26-12 48-3t72-3v20H8z" fill="#a96b55"/><path d="M26 24q6-6 11 0 6-6 11 0M50 13q4-4 8 0 4-4 8 0" stroke="#8a4a36" stroke-width="2" fill="none" stroke-linecap="round"/></svg>',
'<svg viewBox="0 0 128 92"><path d="M108 40a27 27 0 1 1-33-33 21 21 0 0 0 33 33Z" fill="currentColor" opacity=".85"/><g fill="currentColor"><path d="m34 20 2.4 6.6 6.6 2.4-6.6 2.4L34 38l-2.4-6.6L25 29l6.6-2.4z"/><circle cx="54" cy="12" r="1.8"/><circle cx="48" cy="54" r="2.2"/><circle cx="18" cy="48" r="1.6"/></g></svg>',
'<svg viewBox="0 0 128 92"><path d="M20 92V62l22-16 22 16v30z" fill="#0f2234"/><path d="M14 64l28-21 28 21" stroke="#fbf0d8" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M36 68h12v12H36z" fill="currentColor"/><path d="M96 92V34l-17 24h8L74 76h17v16zM96 92V34l17 24h-8l13 18h-17v16z" fill="#35556a"/><g fill="#fbf0d8">'+[[10,20],[34,14],[60,24],[82,12],[108,20],[120,48],[72,44],[24,36],[50,6]].map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="${1.4+i%3*.6}"/>`).join('')+'</g></svg>'];
const PAPERS=['매화 한지','첫 해','달밤','눈 온 밤'],FONTS=['펜글씨','바른글씨','둥근글씨'];
const ENV='<svg viewBox="0 0 300 200" preserveAspectRatio="none"><path d="M0 0h300v200H0z" fill="var(--env)"/><path d="M0 0l128 104L0 200z" fill="var(--env2)"/><path d="M300 0L172 104l128 96z" fill="var(--env2)"/><path d="M0 200l134-100q16-11 32 0l134 100z" fill="var(--env)"/><path d="M0 200l134-100q16-11 32 0l134 100" stroke="var(--env3)" fill="none"/></svg>';
const FLAP='<svg class="flap" viewBox="0 0 300 200" preserveAspectRatio="none"><path d="M0 0h300L166 114q-16 12-32 0z" fill="var(--env3)"/></svg>';
let tT;function toast(m){let t=$('.toast');if(!t){t=document.createElement('div');t.className='toast';t.setAttribute('role','status');document.body.append(t)}t.textContent=m;requestAnimationFrame(()=>t.classList.add('on'));clearTimeout(tT);tT=setTimeout(()=>t.classList.remove('on'),3800)}
const fmt=t=>{const d=new Date(t);return`${d.getFullYear()}. ${d.getMonth()+1}. ${d.getDate()}.`};
