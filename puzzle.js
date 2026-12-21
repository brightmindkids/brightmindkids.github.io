/* Picture blocks: slide the pieces, matching neighbours join together. Original art and code for Bright Mind Kids. */
{
const INK='#1F2A4A',C=100;
const $=id=>document.getElementById(id);
const rnd=n=>Math.floor(Math.random()*n);
const mix=a=>{for(let i=a.length-1;i>0;i--){const j=rnd(i+1);[a[i],a[j]]=[a[j],a[i]]}return a};

/* ---------- drawing helpers ---------- */
const at=(x,y,s,b,r=0)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})">${b}</g>`;
const O=`stroke="${INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"`;
const cloud=(x,y,s,f='#fff')=>at(x,y,s,`<path d="M-55 22a22 22 0 0 1 4-43 32 32 0 0 1 58-10 26 26 0 0 1 40 18 18 18 0 0 1 4 35z" fill="${f}"/><path d="M-50 22h100" stroke="#B9D9E6" stroke-width="5" stroke-linecap="round" opacity=".7"/>`);
const star=(x,y,s,f='#FFE08A')=>at(x,y,s,`<path d="M0-12l3.5 8 8.5.8-6.500 5.700 2 8.500L0 6.500-7.500 11l2-8.500-6.500-5.700 8.500-.8z" fill="${f}"/>`);
const flower=(x,y,s,f,h=60)=>at(x,y,s,`<path d="M0 0Q-6 ${h/2} 0 ${h}" stroke="#2E7D4F" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M0 ${h*.7}q22-22 34-4-16 16-34 4z" fill="#4CAF6E" ${O}/>`+[0,60,120,180,240,300].map(a=>`<ellipse cx="0" cy="-17" rx="10" ry="14" transform="rotate(${a})" fill="${f}" stroke="${INK}" stroke-width="3"/>`).join('')+`<circle r="10" fill="#FFC94A" stroke="${INK}" stroke-width="3"/>`);
const bird=(x,y,s,f='#fff')=>at(x,y,s,`<path d="M-30-8Q-14-22 0 0 14-22 30-8 16-8 4 12-0 16-4 12-16-8-30-8z" fill="${f}" ${O}/>`);
const face=(dx,y,r=6)=>`<circle cx="${-dx}" cy="${y}" r="${r}" fill="${INK}"/><circle cx="${dx}" cy="${y}" r="${r}" fill="${INK}"/><circle cx="${-dx+r*.35}" cy="${y-r*.35}" r="${r*.35}" fill="#fff"/><circle cx="${dx+r*.35}" cy="${y-r*.35}" r="${r*.35}" fill="#fff"/>`;
const sun=(x,y,s)=>at(x,y,s,`<g stroke="#FFB02E" stroke-width="8" stroke-linecap="round">${[...Array(12)].map((_,i)=>`<path d="M0-52v-14" transform="rotate(${i*30})"/>`).join('')}</g><circle r="40" fill="#FFC94A" ${O}/><path d="M-12 8q12 12 24 0" fill="none" ${O}/>${face(13,-6,4.500)}<circle cx="-23" cy="6" r="6" fill="#FF9F43"/><circle cx="23" cy="6" r="6" fill="#FF9F43"/>`);
const fox=(x,y,s)=>at(x,y,s,`<path d="M45 70Q120 70 110-5 160 60 95 98 65 110 40 95z" fill="#E8893A" ${O}/><path d="M110-5q26 28 14 58-18-12-22-28z" fill="#FFF3D6" ${O}/><path d="M-48 100Q-58 20 0 18 58 20 48 100z" fill="#E8893A" ${O}/><path d="M-22 100Q-30 40 0 38 30 40 22 100z" fill="#FFF3D6"/><path d="M-62-40L-58-108-18-76zM62-40L58-108 18-76z" fill="#E8893A" ${O}/><path d="M-50-62L-49-88-31-74zM50-62L49-88 31-74z" fill="#5B3A2E"/><path d="M-72-22Q-60-78 0-78 60-78 72-22 50 30 0 36-50 30-72-22z" fill="#F29A4A" ${O}/><path d="M-70-18Q-40-26 0 2 40-26 70-18 50 28 0 34-50 28-70-18z" fill="#FFF3D6"/>${face(28,-22,8)}<path d="M-9 4h18l-9 11z" fill="${INK}" ${O}/><path d="M-12 20q12 8 24 0" fill="none" ${O}/><path d="M-46 18Q0 50 46 18l4 18Q0 66-50 36z" fill="#2F8F9D" ${O}/><path d="M20 44l16 38-20 4-10-36z" fill="#2F8F9D" ${O}/><ellipse cx="-24" cy="100" rx="18" ry="10" fill="#5B3A2E" ${O}/><ellipse cx="24" cy="100" rx="18" ry="10" fill="#5B3A2E" ${O}/>`);
const fish=(x,y,s,f,g,flip=1)=>`<g transform="translate(${x} ${y}) scale(${s*flip} ${s})"><path d="M36 0L66-24V24z" fill="${g}" ${O}/><path d="M-10-26Q10-46 24-22z" fill="${g}" ${O}/><path d="M-46 0Q-10-46 42 0-10 46-46 0z" fill="${f}" ${O}/><path d="M-4-22q14 22 0 44M14-18q10 18 0 36" stroke="${g}" stroke-width="7" fill="none"/><circle cx="-24" cy="-5" r="6" fill="${INK}"/><circle cx="-26" cy="-7" r="2" fill="#fff"/><path d="M-38 8q8 6 14 2" fill="none" ${O}/></g>`;
const butterfly=(x,y,s,f,g,r=0)=>at(x,y,s,`<path d="M0-4Q-50-60-62-18-60 12 0 6zM0-4Q50-60 62-18 60 12 0 6z" fill="${f}" ${O}/><path d="M0 4Q-46 8-40 38-18 52 0 12zM0 4Q46 8 40 38 18 52 0 12z" fill="${g}" ${O}/><circle cx="-38" cy="-16" r="9" fill="#FFF3D6"/><circle cx="38" cy="-16" r="9" fill="#FFF3D6"/><path d="M-3-20q-8-20-18-22M3-20q8-20 18-22" fill="none" ${O}/><ellipse rx="7" ry="27" fill="${INK}"/>`,r);
const lantern=(x,y,s,f='#E8604C',cord=40)=>at(x,y,s,`<circle cy="32" r="62" fill="#FFD66B" opacity=".22"/><path d="M0 ${-cord}V-14" stroke="#D9A441" stroke-width="4"/><circle cy="-14" r="6" fill="none" stroke="#D9A441" stroke-width="4"/><path d="M-20 8Q-14-10 0-10 14-10 20 8z" fill="${f}" ${O}/><path d="M-24 8h48l6 38-14 18h-32l-14-18z" fill="#FFE08A" ${O}/><path d="M-9 8l-4 56M9 8l4 56M-30 46h60" stroke="${f}" stroke-width="5"/><path d="M0 22q12 14 0 26-12-12 0-26z" fill="#FF9F43"/><path d="M-16 64h32l-6 11h-20z" fill="${f}" ${O}/>`);
const owl=(x,y,s)=>at(x,y,s,`<path d="M-62-62L-56-112-18-88zM62-62L56-112 18-88z" fill="#8A5A3C" ${O}/><path d="M-72 0Q-76-92 0-92 76-92 72 0 70 88 0 90-70 88-72 0z" fill="#A8714C" ${O}/><path d="M-40 30Q0-6 40 30 40 80 0 82-40 80-40 30z" fill="#F6DDB5"/><path d="M-70-10Q-104 40-62 70-46 30-52-4zM70-10Q104 40 62 70 46 30 52-4z" fill="#8A5A3C" ${O}/><circle cx="-29" cy="-40" r="29" fill="#FFF8EC" ${O}/><circle cx="29" cy="-40" r="29" fill="#FFF8EC" ${O}/>${face(26,-38,14)}<path d="M-10-22h20l-10 18z" fill="#FFC94A" ${O}/><path d="M-58 2Q0 32 58 2l2 18Q0 50-60 20z" fill="#E8604C" ${O}/><path d="M-26 90v10M-14 90v10M14 90v10M26 90v10" stroke="#FFC94A" stroke-width="8" stroke-linecap="round"/>`);
const grad=(id,a,b)=>`<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const waves=(y,w,f,l)=>`<path d="M0 ${y}${[...Array(Math.ceil(w/50))].map(()=>'q25-16 50 0').join('')}V900H0z" fill="${f}"/>`+(l?[...Array(Math.ceil(w/130))].map((_,i)=>`<path d="M${i*130+30} ${y+34+(i%2)*16}q15-10 30 0t30 0" stroke="${l}" stroke-width="5" fill="none" stroke-linecap="round"/>`).join(''):'');

/* ---------- the pictures ---------- */
const LEVELS=[
{name:'Finn on the hill',w:3,h:3,bw:5,bh:5,art:()=>grad('pzg0','#7CCBE8','#D9F2F5')+`<rect width="300" height="300" fill="url(#pzg0)"/>${sun(242,60,.8)}${cloud(66,54,.85)}${cloud(150,30,.4)}<path d="M0 190Q80 130 170 180T300 160V300H0z" fill="#8FD08A"/><path d="M0 236Q150 180 300 232V300H0z" fill="#5DB56B"/><g transform="translate(26 172)"><path d="M-6 0h14v36h-14z" fill="#8A5A3C" ${O}/><circle cy="-14" r="28" fill="#3E9B5A" ${O}/><circle cx="-8" cy="-20" r="5" fill="#E8604C"/><circle cx="10" cy="-6" r="5" fill="#E8604C"/></g>${fox(148,182,.86)}${flower(40,250,.66,'#E8604C')}${flower(262,240,.72,'#C2547A')}${flower(214,274,.45,'#6A5ACD')}`},

{name:'The Ark',w:4,h:3,bw:6,bh:6,art:()=>grad('pzg1','#8ED4EA','#E6F6F2')+`<rect width="400" height="300" fill="url(#pzg1)"/><g fill="none" stroke-width="13"><path d="M30 220A170 170 0 0 1 370 220" stroke="#E8604C"/><path d="M43 220A157 157 0 0 1 357 220" stroke="#FFC94A"/><path d="M56 220A144 144 0 0 1 344 220" stroke="#6BCB77"/><path d="M69 220A131 131 0 0 1 331 220" stroke="#6A5ACD"/></g>${cloud(48,214,.85)}${cloud(354,212,.85)}${cloud(50,40,.6)}${bird(338,42,.8)}<path d="M252 160V88q0-14 14-14h20q12 0 10 12h-24v74z" fill="#FFC94A" ${O}/><path d="M264 74v-12M274 74v-12" ${O}/><circle cx="276" cy="83" r="3.500" fill="${INK}"/><g fill="#C97B2E"><circle cx="261" cy="100" r="5"/><circle cx="264" cy="122" r="5"/><circle cx="260" cy="142" r="5"/></g><g transform="translate(122 140)"><path d="M-34 24Q-40-28 0-28 34-28 32 24z" fill="#9AA9C4" ${O}/><path d="M-30-14q-32 0-24 30 16 14 30-6z" fill="#B9C5DA" ${O}/><path d="M20-10q32 4 26 34" fill="none" stroke="${INK}" stroke-width="18" stroke-linecap="round"/><path d="M20-10q32 4 26 34" fill="none" stroke="#9AA9C4" stroke-width="11" stroke-linecap="round"/><circle cx="12" cy="-8" r="4.500" fill="${INK}"/></g><path d="M158 164v-46h84v46z" fill="#FFF3D6" ${O}/><path d="M146 120l54-40 54 40z" fill="#E8604C" ${O}/><rect x="172" y="130" width="22" height="22" rx="5" fill="#7CCBE8" ${O}/><rect x="206" y="130" width="22" height="22" rx="5" fill="#7CCBE8" ${O}/><path d="M52 162h296q-10 78-62 96H114Q62 240 52 162z" fill="#C97B3A" ${O}/><path d="M57 186h286M68 212h264" stroke="#8A5A3C" stroke-width="5"/><path d="M52 162h296l-3 15H55z" fill="#E8A85C" ${O}/><circle cx="130" cy="200" r="11" fill="#FFE08A" ${O}/><circle cx="200" cy="200" r="11" fill="#FFE08A" ${O}/><circle cx="270" cy="200" r="11" fill="#FFE08A" ${O}/>${waves(236,400,'#2F8FC4','#BDE6F5')}${waves(280,400,'#1F6FA3')}${fish(52,268,.4,'#FFC94A','#E8893A')}`},

{name:'Pip the owl',w:4,h:4,bw:6,bh:7,art:()=>grad('pzg2','#25285E','#7A62B8')+`<rect width="400" height="400" fill="url(#pzg2)"/><circle cx="312" cy="88" r="76" fill="#FFF3C4" opacity=".16"/><circle cx="312" cy="88" r="56" fill="#FFE9A8" ${O}/><circle cx="294" cy="74" r="10" fill="#F2CF7A"/><circle cx="328" cy="104" r="14" fill="#F2CF7A"/><circle cx="334" cy="66" r="6" fill="#F2CF7A"/>${star(40,40,1.300)}${star(110,84,.9)}${star(176,34,1.200)}${star(232,64,.7)}${star(370,196,1.200)}${star(28,150,.8)}${star(330,176,.7)}<path d="M0 330Q90 270 200 318T400 300V400H0z" fill="#3C3A7C"/><path d="M0 368Q120 330 240 364T400 350V400H0z" fill="#2B2A60"/><path d="M400 262Q240 306 0 286V312Q240 336 400 290z" fill="#6E4630" ${O}/><path d="M20 0V286" stroke="#6E4630" stroke-width="0"/>${[[40,288,-30],[92,310,150],[330,280,-20],[372,296,160],[300,312,170]].map(l=>at(l[0],l[1],1,`<path d="M0 0Q8-34 42-30 38 2 0 0z" fill="#4CAF6E" ${O}/>`,l[2])).join('')}${owl(194,196,.98)}${lantern(66,336,.6,'#E8604C',50)}${lantern(338,326,.62,'#2F8F9D',50)}${cloud(74,216,.6,'#8E7CC9')}<circle cx="150" cy="372" r="4" fill="#FFE08A"/><circle cx="216" cy="350" r="4" fill="#FFE08A"/><circle cx="256" cy="382" r="4" fill="#FFE08A"/>`},

{name:'Butterfly garden',w:5,h:4,bw:7,bh:7,art:()=>grad('pzg3','#9BDCEB','#FDF3DC')+`<rect width="500" height="400" fill="url(#pzg3)"/>${sun(70,72,.9)}${cloud(204,48,.8)}${cloud(430,70,.9)}<path d="M0 250Q130 180 260 236T500 210V400H0z" fill="#A5DB92"/><g transform="translate(404 206)"><path d="M-46 60V0h92v60z" fill="#FFF3D6" ${O}/><path d="M-60 2L0-48 60 2z" fill="#E8604C" ${O}/><path d="M-12 60V28a12 12 0 0 1 24 0v32z" fill="#8A5A3C" ${O}/><rect x="-38" y="16" width="18" height="18" rx="3" fill="#7CCBE8" ${O}/><rect x="20" y="16" width="18" height="18" rx="3" fill="#7CCBE8" ${O}/></g><path d="M0 300Q140 250 280 290T500 268V400H0z" fill="#62B96E"/>${butterfly(250,140,1.150,'#C2547A','#FF9F43',-8)}${butterfly(130,192,.6,'#4D96FF','#6A5ACD',14)}${butterfly(330,212,.5,'#FFC94A','#E8604C',10)}${flower(52,286,1.100,'#E8604C')}${flower(130,320,.9,'#6A5ACD')}${flower(444,316,1,'#C2547A')}${flower(364,336,.75,'#FF9F43')}<g transform="translate(248 338)"><path d="M-62 26Q-66-10-40-34L-30-22-18-46-6-28 8-48 18-26 34-38 38-18 54-16Q66 8 58 26z" fill="#8A5A3C" ${O}/><path d="M22 26Q20-14 52-10 78 0 92 16 84 30 60 28z" fill="#F6DDB5" ${O}/><circle cx="93" cy="15" r="6" fill="${INK}"/><circle cx="60" cy="6" r="5" fill="${INK}"/><path d="M66 20q8 2 12-3" fill="none" ${O}/><ellipse cx="-30" cy="28" rx="12" ry="7" fill="#F6DDB5" ${O}/><ellipse cx="34" cy="29" rx="12" ry="7" fill="#F6DDB5" ${O}/></g><path d="M0 384Q30 366 60 384T120 384 180 384 240 384 300 384 360 384 420 384 480 384 540 384V400H0z" fill="#3E9B5A"/>`},

{name:'Under the sea',w:5,h:5,bw:7,bh:8,art:()=>grad('pzg4','#6FD3E3','#1B5C94')+`<rect width="500" height="500" fill="url(#pzg4)"/><path d="M60 0L10 330H90L130 0zM230 0L230 360H320L300 0zM400 0L450 300H500V0z" fill="#fff" opacity=".12"/>${fish(98,86,1,'#FFC94A','#E8893A')}${fish(398,70,.8,'#E8604C','#FFF3D6',-1)}${fish(424,250,.9,'#C2547A','#FFC94A')}${fish(228,48,.45,'#6BCB77','#236A78')}${fish(286,74,.45,'#6BCB77','#236A78')}<g transform="translate(236 196)"><path d="M56-30Q92-80 118-62 106-20 62-2zM-52 30Q-70 72-96 68-92 34-66 16z" fill="#7CC576" ${O}/><path d="M40 34Q66 80 94 72 88 36 58 18z" fill="#7CC576" ${O}/><path d="M-70-14q-46-34-70-6-14 28 12 40 34 10 62-8z" fill="#8FD98A" ${O}/><circle cx="-118" cy="-6" r="6" fill="${INK}"/><path d="M-132 10q10 8 20 2" fill="none" ${O}/><ellipse rx="80" ry="56" fill="#3E9B5A" ${O}/><path d="M-24-24h48l20 26-20 26h-48l-20-26z" fill="#8FD98A" ${O}/><path d="M-24-24l-16-24M24-24l16-24M44 2h36M24 28l14 22M-24 28l-14 22M-44 2h-36" ${O}/></g><path d="M0 420Q120 380 250 414T500 400V500H0z" fill="#F2D49B"/><path d="M0 462Q140 432 300 458T500 448V500H0z" fill="#E3BC78"/><g fill="none" stroke-linecap="round" stroke-width="15"><path d="M34 430q-22-34 0-66t0-66" stroke="#2E7D4F"/><path d="M66 436q20-28 0-56t2-50" stroke="#4CAF6E"/><path d="M470 420q-20-30 0-58t0-50" stroke="#2E7D4F"/></g><g transform="translate(164 392)"><path d="M0 40V-14M0 14Q-30 10-30-20M0 24Q32 20 30-12" stroke="${INK}" stroke-width="24" fill="none" stroke-linecap="round"/><path d="M0 40V-14M0 14Q-30 10-30-20M0 24Q32 20 30-12" stroke="#FF7F6B" stroke-width="16" fill="none" stroke-linecap="round"/></g><g transform="translate(310 380)"><path d="M-46 24q-22 40-44 30M-26 32q-8 42-30 42M0 36v42M26 32q8 42 30 42M46 24q22 40 44 30" fill="none" stroke="${INK}" stroke-width="25" stroke-linecap="round"/><path d="M-46 24q-22 40-44 30M-26 32q-8 42-30 42M0 36v42M26 32q8 42 30 42M46 24q22 40 44 30" fill="none" stroke="#8F7BE0" stroke-width="17" stroke-linecap="round"/><path d="M-58 34Q-70-66 0-66 70-66 58 34 0 58-58 34z" fill="#8F7BE0" ${O}/>${face(22,-14,9)}<path d="M-13 8q13 14 26 0" fill="none" ${O}/><circle cx="-39" cy="6" r="8" fill="#F29AB5"/><circle cx="39" cy="6" r="8" fill="#F29AB5"/></g><g transform="translate(74 468) scale(1.100)"><path d="M0-26l8 17 19 2-14 13 4 19L0 16l-17 9 4-19-14-13 19-2z" fill="#FF9F43" ${O}/></g><path d="M420 470q-4-34 26-36 30 2 26 36z" fill="#F7B6C8" ${O}/><path d="M446 436v32M432 442l6 26M460 442l-6 26" stroke="#C2547A" stroke-width="4"/><g fill="#fff" fill-opacity=".35" stroke="#fff" stroke-width="4"><circle cx="40" cy="176" r="12"/><circle cx="64" cy="210" r="7"/><circle cx="346" cy="150" r="10"/><circle cx="370" cy="122" r="6"/><circle cx="400" cy="330" r="9"/><circle cx="130" cy="300" r="9"/><circle cx="470" cy="150" r="12"/><circle cx="222" cy="318" r="7"/></g>`},

{name:'Lantern night',w:6,h:5,bw:8,bh:9,art:()=>grad('pzg5','#1B2350','#E58A6B')+`<rect width="600" height="500" fill="url(#pzg5)"/><circle cx="470" cy="92" r="88" fill="#FFF3C4" opacity=".14"/><path d="M494 30a66 66 0 1 0 38 92A56 56 0 0 1 494 30z" fill="#FFE08A" ${O}/>${star(44,60,1.300)}${star(130,30,1)}${star(232,120,1.200)}${star(330,34,1.300)}${star(560,40,1.100)}${star(384,120,.8)}${star(566,176,.9)}${star(120,170,.8)}${star(290,180,.8)}<path d="M0 330V250h50v-30h60v50h60v-60q30-50 60 0v60h70v-40h70v60h70v-70h50v50h50v-30h60v110z" fill="#4A3F7D"/><g><path d="M372 420V262h150v158z" fill="#F0C48A" ${O}/><path d="M366 264Q366 176 447 160 528 176 528 264z" fill="#2F8F9D" ${O}/><path d="M447 160v-26" ${O}/><circle cx="447" cy="130" r="8" fill="#FFC94A" ${O}/><path d="M400 340v-34q18-34 36 0v34zM458 340v-34q18-34 36 0v34z" fill="#FFE08A" ${O}/></g><g><path d="M54 430V286h140v144z" fill="#E7A074" ${O}/><path d="M44 286h160v-20h-24v-14h-28v14h-24v-14h-28v14H72v-14H44z" fill="#F0C48A" ${O}/><path d="M78 366v-30q16-30 32 0v30zM138 366v-30q16-30 32 0v30z" fill="#FFE08A" ${O}/></g><path d="M204 440V330h168v110z" fill="#C97B7B" ${O}/><path d="M194 330h188v-16H194z" fill="#F0C48A" ${O}/><path d="M262 440v-50q26-46 52 0v50z" fill="#5B3A5E" ${O}/><circle cx="302" cy="412" r="4" fill="#FFC94A"/><path d="M522 440V320h90v120z" fill="#D98C8C" ${O}/><path d="M544 392v-26q14-26 28 0v26z" fill="#FFE08A" ${O}/><g transform="translate(240 286)"><path d="M24 20q34 0 26-34" fill="none" stroke="${INK}" stroke-width="15" stroke-linecap="round"/><path d="M24 20q34 0 26-34" fill="none" stroke="#FF9F43" stroke-width="8" stroke-linecap="round"/><path d="M-22 28Q-24-6 4-6 30-4 28 28z" fill="#FF9F43" ${O}/><path d="M-32-26L-32-50-14-40H-2L16-50V-26Q14-2-8-2-30-2-32-26z" fill="#FF9F43" ${O}/><circle cx="-18" cy="-22" r="4" fill="${INK}"/><circle cx="2" cy="-22" r="4" fill="${INK}"/><path d="M-14-13q6 6 12 0" fill="none" ${O}/></g><path d="M0 424Q150 400 300 424T600 420V500H0z" fill="#6B4A7E"/><path d="M0 424Q150 400 300 424T600 420" fill="none" ${O}/>${[60,190,330,450,556].map((x,i)=>`<ellipse cx="${x}" cy="${462+(i%2)*14}" rx="36" ry="9" fill="#8A639C"/>`).join('')}<path d="M0 96Q150 190 300 90T600 206" fill="none" stroke="#D9A441" stroke-width="5"/>${lantern(74,152,.8,'#E8604C',24)}${lantern(178,160,.75,'#2F8F9D',26)}${lantern(330,112,.8,'#C2547A',34)}${lantern(566,226,.72,'#E8604C',30)}<g transform="translate(130 448)">${lantern(0,-24,.6,'#6A5ACD',10)}</g><g transform="translate(424 452)">${lantern(0,-24,.6,'#E8604C',10)}</g>${flower(30,440,.6,'#FFC94A',50)}${flower(500,444,.55,'#C2547A',50)}`}
];

/* ---------- shared picture definitions ---------- */
const defs=document.createElementNS('http://www.w3.org/2000/svg','svg');
defs.setAttribute('aria-hidden','true');defs.style.cssText='position:absolute;width:0;height:0;overflow:hidden';
defs.innerHTML='<defs>'+LEVELS.map((l,i)=>`<clipPath id="pzframe${i}"><rect width="${l.w*C}" height="${l.h*C}"/></clipPath><g id="pzpic${i}" clip-path="url(#pzframe${i})">${l.art()}</g>`).join('')+'</defs>';
document.body.prepend(defs);
const thumb=i=>`<svg viewBox="0 0 ${LEVELS[i].w*C} ${LEVELS[i].h*C}" aria-hidden="true"><use href="#pzpic${i}"/></svg>`;

/* ---------- puzzle logic ---------- */
const board=$('pzBoard'),win=$('pzWin'),picks=$('pzPicks'),K=(x,y)=>x+','+y;
let L,lv=0,groups=[],drag=null,sel=null,moves=0,over=false,uid=0;
const doneSet=new Set();

function cut(w,h){ // random picture pieces of 2 to 5 squares
  const own={},ps=[],near=([x,y])=>[[x+1,y],[x-1,y],[x,y+1],[x,y-1]].filter(([a,b])=>a>=0&&b>=0&&a<w&&b<h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    if(own[K(x,y)])continue;
    const p=[[x,y]],size=2+rnd(3);own[K(x,y)]=p;
    while(p.length<size){const o=p.flatMap(near).filter(c=>!own[K(...c)]);if(!o.length)break;const c=o[rnd(o.length)];own[K(...c)]=p;p.push(c)}
    ps.push(p);
  }
  for(const p of ps.filter(p=>p.length===1)){ // tuck single squares into a small neighbour
    const n=near(p[0]).map(c=>own[K(...c)]).filter(q=>q!==p&&q.length<5).sort((a,b)=>a.length-b.length)[0];
    if(n){n.push(p[0]);own[K(...p[0])]=n;p.length=0}
  }
  return ps.filter(p=>p.length);
}
const cellsAt=(g,x=g.x,y=g.y)=>g.cells.map(([a,b])=>[a+x,b+y]);
const inside=cs=>cs.every(([x,y])=>x>=0&&y>=0&&x<L.bw&&y<L.bh);
const taken=skip=>{const m=new Map();for(const g of groups)if(!skip.includes(g))for(const c of cellsAt(g))m.set(K(...c),g);return m};
const touch=(a,b)=>{const s=new Set(b.cells.map(c=>K(...c)));return a.cells.some(([x,y])=>s.has(K(x+1,y))||s.has(K(x-1,y))||s.has(K(x,y+1))||s.has(K(x,y-1)))};
const fits=(a,b)=>a.x===b.x&&a.y===b.y&&touch(a,b);

function scatter(ps){
  for(let t=0;t<800;t++){
    groups=[];let ok=true;
    for(const cells of mix(ps.slice()).sort((a,b)=>b.length-a.length)){
      const g={id:++uid,cells},m=taken([]),spots=[];
      for(let y=-L.h;y<L.bh;y++)for(let x=-L.w;x<L.bw;x++){const cs=cellsAt(g,x,y);
        if(inside(cs)&&cs.every(c=>!m.has(K(...c)))&&!groups.some(o=>o.x===x&&o.y===y))spots.push([x,y])}
      if(!spots.length){ok=false;break}
      [g.x,g.y]=spots[rnd(spots.length)];groups.push(g);
    }
    if(ok)return true;
  }
  return false;
}
function outline(cells){ // rounded outline around any set of squares
  const s=new Set(cells.map(c=>K(...c))),e=new Map(),add=(a,b,c,d)=>{const k=K(a,b);e.has(k)||e.set(k,[]);e.get(k).push([c,d])};
  for(const [x,y] of cells){if(!s.has(K(x,y-1)))add(x,y,x+1,y);if(!s.has(K(x+1,y)))add(x+1,y,x+1,y+1);if(!s.has(K(x,y+1)))add(x+1,y+1,x,y+1);if(!s.has(K(x-1,y)))add(x,y+1,x,y)}
  let d='';const R=15;
  while(e.size){
    const start=e.keys().next().value.split(',').map(Number),pts=[];let p=start,dir=null;
    do{const o=e.get(K(...p));let i=0;
      if(o.length>1&&dir)i=Math.max(0,o.findIndex(q=>q[0]-p[0]===-dir[1]&&q[1]-p[1]===dir[0]));
      const q=o.splice(i,1)[0];if(!o.length)e.delete(K(...p));
      dir=[q[0]-p[0],q[1]-p[1]];pts.push([p,dir]);p=q}while(p[0]!==start[0]||p[1]!==start[1]);
    const v=pts.filter(([,b],i)=>{const a=pts[(i+pts.length-1)%pts.length][1];return a[0]!==b[0]||a[1]!==b[1]});
    v.forEach(([q,b],i)=>{const a=v[(i+v.length-1)%v.length][1],X=q[0]*C,Y=q[1]*C;
      d+=`${i?'L':'M'}${X-a[0]*R} ${Y-a[1]*R}Q${X} ${Y} ${X+b[0]*R} ${Y+b[1]*R}`});
    d+='z';
  }
  return d;
}
const place=(g,x=g.x*C,y=g.y*C)=>{g.el.style.transform=`translate(${x}px,${y}px)`};
function draw(g){
  const d=outline(g.cells);
  if(!g.el){g.el=document.createElementNS('http://www.w3.org/2000/svg','g');g.el.setAttribute('class','pzp');g.el.setAttribute('tabindex','0');g.el.setAttribute('role','button');g.el.pz=g;board.append(g.el)}
  g.el.setAttribute('aria-label',`Picture piece, ${g.cells.length} squares. Use the arrow keys to move it.`);
  g.el.innerHTML=`<clipPath id="pzc${g.id}"><path d="${d}" clip-rule="evenodd"/></clipPath><path class="pzs" d="${d}" transform="translate(0 9)"/><g clip-path="url(#pzc${g.id})"><use href="#pzpic${lv}"/></g><path class="pzo" d="${d}"/>`;
  place(g);
}
function stat(){$('pzMoves').textContent=moves;$('pzLeft').textContent=groups.length}
function select(g){if(sel&&sel.el)sel.el.classList.remove('sel');sel=g;if(g)g.el.classList.add('sel')}

function join(g){
  let any=false,o;
  while((o=groups.find(q=>q!==g&&fits(g,q)))){g.cells=g.cells.concat(o.cells);groups.splice(groups.indexOf(o),1);o.el.remove();any=true}
  if(any){draw(g);g.el.classList.remove('joined');void g.el.getBoundingClientRect();g.el.classList.add('joined')}
  return any;
}
/* Try to put g at x,y. Smaller pieces in the way shuffle to the nearest free space. */
function moveTo(g,x,y){
  if(x===g.x&&y===g.y){place(g);return false}
  const cs=cellsAt(g,x,y);if(!inside(cs)){place(g);return false}
  const m=taken([g]),block=[...new Set(cs.map(c=>m.get(K(...c))).filter(Boolean))];
  const old=[g,...block].map(q=>[q,q.x,q.y]);
  if(block.some(b=>b.cells.length>g.cells.length)){place(g);nope(g);return false}
  g.x=x;g.y=y;
  const waiting=block.slice();
  for(const b of block){
    const t=taken(waiting);let best=null,bd=1e9;
    for(let yy=-L.h;yy<L.bh;yy++)for(let xx=-L.w;xx<L.bw;xx++){const c2=cellsAt(b,xx,yy),dd=Math.hypot(xx-b.x,yy-b.y);
      if(dd<bd&&inside(c2)&&c2.every(c=>!t.has(K(...c)))){best=[xx,yy];bd=dd}}
    if(!best){old.forEach(([q,a,c])=>{q.x=a;q.y=c;place(q)});nope(g);return false}
    [b.x,b.y]=best;waiting.splice(waiting.indexOf(b),1);
  }
  [g,...block].forEach(q=>place(q));moves++;
  join(g);for(const b of block)if(groups.includes(b))join(b);
  stat();if(groups.length===1)finish();
  return true;
}
function nope(g){g.el.classList.remove('nope');void g.el.getBoundingClientRect();g.el.classList.add('nope')}
function finish(){
  over=true;select(null);doneSet.add(lv);marks();const g=groups[0];
  g.el.classList.add('whole');g.x=(L.bw-L.w)/2;g.y=(L.bh-L.h)/2;place(g);
  g.el.setAttribute('aria-label','Finished picture: '+L.name);
  $('pzNext').textContent=lv===LEVELS.length-1?'Play again from the start':'Next picture';
  setTimeout(()=>{if(over)win.classList.add('show')},450);
}
function marks(){picks.querySelectorAll('.pick').forEach((b,i)=>{b.setAttribute('aria-pressed',String(i===lv));b.lastChild.textContent=(doneSet.has(i)?'⭐ ':'')+LEVELS[i].name})}
function load(i){
  lv=i;L=LEVELS[i];over=false;drag=null;sel=null;moves=0;win.classList.remove('show');
  let ps,t=0;do ps=cut(L.w,L.h);while((ps.length<[4,4,5,6,8,10][i]&&t<40||!scatter(ps))&&++t<80);
  board.setAttribute('viewBox',`-6 -6 ${L.bw*C+12} ${L.bh*C+24}`);
  let h='';for(let y=0;y<L.bh;y++)for(let x=0;x<L.bw;x++)h+=`<rect x="${x*C+14}" y="${y*C+14}" width="72" height="72" rx="16" fill="#EADFC8"/>`;
  board.innerHTML=h;groups.forEach(draw);
  $('pzPeek').innerHTML=thumb(i);$('pzLevel').textContent=i+1;stat();marks();
}

/* ---------- touch, mouse, tap and keyboard ---------- */
const pt=e=>{const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(board.getScreenCTM().inverse());return [p.x,p.y]};
board.addEventListener('pointerdown',e=>{
  if(over||drag)return;const [x,y]=pt(e),el=e.target.closest('.pzp');
  if(!el){ // tap a piece, then tap a space
    if(sel){const g=sel,cx=Math.floor(x/C),cy=Math.floor(y/C);const [a,b]=g.grab||g.cells[0];moveTo(g,cx-a,cy-b);select(null)}
    return}
  e.preventDefault();const g=el.pz,was=sel===g;el.focus({preventScroll:true});
  board.append(el);el.focus({preventScroll:true});select(g);g.grab=[Math.floor(x/C)-g.x,Math.floor(y/C)-g.y];
  drag={g,x,y,id:e.pointerId,was,far:false};el.classList.add('drag');
  try{board.setPointerCapture(e.pointerId)}catch(_){}
});
board.addEventListener('pointermove',e=>{
  if(!drag||e.pointerId!==drag.id)return;const [x,y]=pt(e),{g}=drag;
  const xs=g.cells.map(c=>c[0]),ys=g.cells.map(c=>c[1]),lim=(v,a,b)=>Math.max(a,Math.min(b,v));
  drag.nx=lim(g.x+(x-drag.x)/C,-Math.min(...xs),L.bw-1-Math.max(...xs));
  drag.ny=lim(g.y+(y-drag.y)/C,-Math.min(...ys),L.bh-1-Math.max(...ys));
  if(Math.hypot(x-drag.x,y-drag.y)>14)drag.far=true;
  if(drag.far)place(g,drag.nx*C,drag.ny*C);
});
function drop(e){
  if(!drag||e.pointerId!==drag.id)return;const d=drag;drag=null;d.g.el.classList.remove('drag');
  if(e.type==='pointercancel'){place(d.g);select(null);return}
  if(d.far){moveTo(d.g,Math.round(d.nx),Math.round(d.ny));select(null)}else if(d.was)select(null);
}
board.addEventListener('pointerup',drop);board.addEventListener('pointercancel',drop);
board.addEventListener('keydown',e=>{
  const m={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key],el=e.target.closest('.pzp');
  if(!m||!el)return;e.preventDefault();e.stopPropagation();if(over)return;
  const g=el.pz;for(let i=1;i<10;i++){const x=g.x+m[0]*i,y=g.y+m[1]*i,cs=cellsAt(g,x,y);if(!inside(cs))break;
    const t=taken([g]);if(cs.every(c=>!t.has(K(...c)))){moveTo(g,x,y);break}}
});
picks.innerHTML=LEVELS.map((l,i)=>`<button class="pick" data-i="${i}">${thumb(i)}<span></span></button>`).join('');
picks.addEventListener('click',e=>{const b=e.target.closest('.pick');if(b)load(+b.dataset.i)});
$('pzNew').onclick=()=>load(lv);
$('pzNext').onclick=()=>{load((lv+1)%LEVELS.length);$('blocks').scrollIntoView({block:'start'})};
$('pzShow').onclick=e=>{const p=$('pzPeek');p.hidden=!p.hidden;e.currentTarget.setAttribute('aria-pressed',String(!p.hidden))};
load(0);
}
