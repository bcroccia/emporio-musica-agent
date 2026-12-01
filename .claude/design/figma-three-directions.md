# Três direções visuais no Figma

Script para o `use_figma` do MCP do Figma, no arquivo https://www.figma.com/design/C6hXHDbB56W3YxlaHzsH6E.
Em 01/12/2026 a chamada parou no limite de uso do MCP do plano Starter; rodar de novo quando liberar.

```js
// Três direções visuais do chat da Empório da Música, para rodar no MCP do Figma (use_figma).
// Arquivo: https://www.figma.com/design/C6hXHDbB56W3YxlaHzsH6E
// Em 01/12/2026 a chamada parou no limite de chamadas MCP do plano Starter; rodar de novo quando liberar.
await figma.loadFontAsync({family:"Inter",style:"Regular"});
await figma.loadFontAsync({family:"Inter",style:"Medium"});
await figma.loadFontAsync({family:"Inter",style:"Semi Bold"});
const C={z50:{r:.98,g:.98,b:.98},z100:{r:.957,g:.957,b:.961},z200:{r:.894,g:.894,b:.906},z400:{r:.631,g:.631,b:.667},z500:{r:.443,g:.443,b:.478},z600:{r:.322,g:.322,b:.357},z800:{r:.153,g:.153,b:.165},z900:{r:.094,g:.094,b:.106},z950:{r:.035,g:.035,b:.043},w:{r:1,g:1,b:1},blue:{r:.145,g:.388,b:.922},sky:{r:.22,g:.741,b:.973},green:{r:.02,g:.588,b:.412}};
const S=(c,o)=>[{type:'SOLID',color:c,opacity:o===undefined?1:o}];
function T(s,size,weight,color,width){const t=figma.createText();t.fontName={family:"Inter",style:weight||"Regular"};t.characters=s;t.fontSize=size;t.fills=S(color);t.lineHeight={unit:'PERCENT',value:150};if(width){t.resize(width,20);t.textAutoResize='HEIGHT';}return t;}
function AL(dir,props){const f=figma.createAutoLayout(dir,props||{});f.fills=[];return f;}
function pill(label,th,primary){const p=AL('HORIZONTAL',{itemSpacing:6,paddingLeft:14,paddingRight:14,paddingTop:8,paddingBottom:8,cornerRadius:999});p.fills=primary?S(th.accent):S(th.chip);if(!primary){p.strokes=S(th.border);p.strokeWeight=1;}p.appendChild(T(label,13,"Medium",primary?th.onAccent:th.text));return p;}
function tag(label,th){const p=AL('HORIZONTAL',{paddingLeft:8,paddingRight:8,paddingTop:2,paddingBottom:2,cornerRadius:999});p.fills=S(th.chip);p.appendChild(T(label,11,"Medium",th.muted));return p;}
const products=[["Tagima Memphis AC-39","Nylon, corpo leve","R$ 429,90","PIX R$ 408,41 · 5x R$ 85,98","15 em estoque"],["Rozini RC-104","Nylon, estudante","R$ 459,90","PIX R$ 436,91 · 5x R$ 91,98","Em estoque"],["Shelby SN-100","Folk, aço, preto","R$ 549,00","PIX R$ 521,55 · 6x R$ 91,50","Em estoque"]];
function productCard(p,th,w){const c=AL('VERTICAL',{itemSpacing:6,paddingLeft:16,paddingRight:16,paddingTop:14,paddingBottom:14,cornerRadius:20});c.fills=S(th.card,th.cardOpacity);c.strokes=S(th.border);c.strokeWeight=1;c.resize(w,10);c.primaryAxisSizingMode='AUTO';c.counterAxisSizingMode='FIXED';
 const top=AL('HORIZONTAL',{itemSpacing:8});c.appendChild(top);top.layoutSizingHorizontal='FILL';top.primaryAxisAlignItems='SPACE_BETWEEN';top.appendChild(T(p[0],14,"Semi Bold",th.text));top.appendChild(tag(p[4],th));
 c.appendChild(T(p[1],12,"Regular",th.muted));c.appendChild(T(p[2],18,"Semi Bold",th.text));c.appendChild(T(p[3],12,"Regular",th.muted));return c;}
function productRow(p,th,w){const r=AL('HORIZONTAL',{itemSpacing:12,paddingTop:10,paddingBottom:10});r.resize(w,10);r.counterAxisSizingMode='AUTO';r.primaryAxisSizingMode='FIXED';r.primaryAxisAlignItems='SPACE_BETWEEN';r.strokes=S(th.border);r.strokeBottomWeight=1;r.strokeTopWeight=0;r.strokeLeftWeight=0;r.strokeRightWeight=0;
 const l=AL('VERTICAL',{itemSpacing:2});l.appendChild(T(p[0],14,"Medium",th.text));l.appendChild(T(p[3],12,"Regular",th.muted));r.appendChild(l);const rr=AL('VERTICAL',{itemSpacing:2,counterAxisAlignItems:'MAX'});rr.appendChild(T(p[2],14,"Semi Bold",th.text));rr.appendChild(T(p[4],12,"Regular",th.muted));r.appendChild(rr);return r;}
function userBubble(s,th){const b=AL('HORIZONTAL',{paddingLeft:16,paddingRight:16,paddingTop:10,paddingBottom:10,cornerRadius:20});b.fills=S(th.userBubble,th.userBubbleOpacity);b.appendChild(T(s,14,"Regular",th.userText));return b;}
function toolChip(s,th){const p=AL('HORIZONTAL',{itemSpacing:6,paddingLeft:10,paddingRight:10,paddingTop:4,paddingBottom:4,cornerRadius:999,counterAxisAlignItems:'CENTER'});p.strokes=S(th.border);p.strokeWeight=1;const d=figma.createEllipse();d.resize(6,6);d.fills=S(th.accent);p.appendChild(d);p.appendChild(T(s,11,"Medium",th.muted));return p;}
function header(th,w,compact){const h=AL('HORIZONTAL',{itemSpacing:12,paddingLeft:compact?16:24,paddingRight:compact?16:24,paddingTop:14,paddingBottom:14,counterAxisAlignItems:'CENTER'});h.resize(w,10);h.primaryAxisSizingMode='FIXED';h.counterAxisSizingMode='AUTO';h.primaryAxisAlignItems='SPACE_BETWEEN';h.fills=S(th.bg,th.headerOpacity||1);h.strokes=S(th.border);h.strokeBottomWeight=1;h.strokeTopWeight=0;h.strokeLeftWeight=0;h.strokeRightWeight=0;
 const l=AL('HORIZONTAL',{itemSpacing:10,counterAxisAlignItems:'CENTER'});const logo=AL('HORIZONTAL',{paddingLeft:8,paddingRight:8,paddingTop:6,paddingBottom:6,cornerRadius:999});logo.fills=S(th.accent);logo.appendChild(T("EM",12,"Semi Bold",th.onAccent));l.appendChild(logo);const nm=AL('VERTICAL',{itemSpacing:0});nm.appendChild(T("Empório da Música",15,"Semi Bold",th.text));nm.appendChild(T("Tom, assistente virtual",12,"Regular",th.muted));l.appendChild(nm);h.appendChild(l);
 const st=AL('HORIZONTAL',{itemSpacing:6,paddingLeft:10,paddingRight:10,paddingTop:4,paddingBottom:4,cornerRadius:999,counterAxisAlignItems:'CENTER'});st.fills=S(th.chip);const d=figma.createEllipse();d.resize(6,6);d.fills=S(C.green);st.appendChild(d);st.appendChild(T(compact?"Aberto":"Aberto agora · fecha às 18h",12,"Medium",th.text));h.appendChild(st);return h;}
function composer(th,w){const c=AL('HORIZONTAL',{itemSpacing:8,paddingLeft:20,paddingRight:6,paddingTop:6,paddingBottom:6,cornerRadius:999,counterAxisAlignItems:'CENTER'});c.resize(w,10);c.primaryAxisSizingMode='FIXED';c.counterAxisSizingMode='AUTO';c.primaryAxisAlignItems='SPACE_BETWEEN';c.fills=S(th.card,th.cardOpacity);c.strokes=S(th.border);c.strokeWeight=1;c.effects=[{type:'DROP_SHADOW',color:{r:0,g:0,b:0,a:.06},offset:{x:0,y:2},radius:8,spread:0,visible:true,blendMode:'NORMAL'}];c.appendChild(T("Pergunte sobre preço, estoque, pedido ou trocas",14,"Regular",th.muted));const send=AL('HORIZONTAL',{paddingLeft:10,paddingRight:10,paddingTop:10,paddingBottom:10,cornerRadius:999});send.fills=S(th.accent);send.appendChild(T("↑",14,"Semi Bold",th.onAccent));c.appendChild(send);return c;}
function suggestions(th){const r=AL('HORIZONTAL',{itemSpacing:8});["Violões até R$ 1.000","Status do pedido","Trocas e devoluções","Horário e endereço"].forEach(s=>r.appendChild(pill(s,th,false)));return r;}
function conversation(th,w,mode){const col=AL('VERTICAL',{itemSpacing:16});col.resize(w,10);col.primaryAxisSizingMode='AUTO';col.counterAxisSizingMode='FIXED';
 const u1=AL('HORIZONTAL',{primaryAxisAlignItems:'MAX'});col.appendChild(u1);u1.layoutSizingHorizontal='FILL';u1.appendChild(userBubble("Quais violões vocês têm até R$ 1.000?",th));
 const a=AL('VERTICAL',{itemSpacing:10});col.appendChild(a);a.layoutSizingHorizontal='FILL';a.appendChild(toolChip("Consultou o catálogo",th));a.appendChild(T("Separei os que estão em estoque, do mais barato ao mais caro:",14,"Regular",th.text,w));
 if(mode==='rows'){products.forEach(p=>a.appendChild(productRow(p,th,w)));}
 else if(mode==='grid'){const g=AL('HORIZONTAL',{itemSpacing:12});products.forEach(p=>g.appendChild(productCard(p,th,(w-24)/3)));a.appendChild(g);}
 else {products.forEach(p=>a.appendChild(productCard(p,th,w)));}
 const u2=AL('HORIZONTAL',{primaryAxisAlignItems:'MAX'});col.appendChild(u2);u2.layoutSizingHorizontal='FILL';u2.appendChild(userBubble("Qual é melhor para começar?",th));
 col.appendChild(T("Para começar, eu iria no Tagima Memphis AC-39: corpo leve e cordas de nylon, que machucam menos os dedos. Quer que eu veja as formas de pagamento?",14,"Regular",th.text,w));return col;}
function screen(name,th,w,h,mode,variant){const f=figma.createFrame();f.name=name;f.resize(w,h);f.fills=S(th.bg);f.clipsContent=true;f.layoutMode='VERTICAL';f.primaryAxisSizingMode='FIXED';f.counterAxisSizingMode='FIXED';f.itemSpacing=0;
 const mobile=w<500;f.appendChild(header(th,w,mobile));
 const body=AL('HORIZONTAL',{itemSpacing:0});f.appendChild(body);body.layoutSizingHorizontal='FILL';body.layoutSizingVertical='FILL';
 if(variant==='rail'&&!mobile){const rail=AL('VERTICAL',{itemSpacing:16,paddingLeft:24,paddingRight:24,paddingTop:24,paddingBottom:24});body.appendChild(rail);rail.resize(320,10);rail.layoutSizingVertical='FILL';rail.fills=S(th.panel);rail.strokes=S(th.border);rail.strokeRightWeight=1;rail.strokeLeftWeight=0;rail.strokeTopWeight=0;rail.strokeBottomWeight=0;
  rail.appendChild(T("Tire dúvidas e consulte o catálogo em tempo real.",13,"Regular",th.muted,272));
  const info=AL('VERTICAL',{itemSpacing:8,paddingLeft:16,paddingRight:16,paddingTop:16,paddingBottom:16,cornerRadius:20});rail.appendChild(info);info.layoutSizingHorizontal='FILL';info.fills=S(th.card);info.strokes=S(th.border);info.strokeWeight=1;
  [["Horário","Seg a sex 9h às 18h · Sáb 9h às 13h"],["Endereço","Rua 14 de Maio, 3200, Centro"],["WhatsApp","(67) 3341-4444"]].forEach(([k,v])=>{const r=AL('VERTICAL',{itemSpacing:2});r.appendChild(T(k,11,"Medium",th.muted));r.appendChild(T(v,13,"Regular",th.text,240));info.appendChild(r);});
  rail.appendChild(T("Atalhos",11,"Medium",th.muted));["Violões até R$ 1.000","Status do pedido","Trocas e devoluções","Formas de pagamento"].forEach(s=>rail.appendChild(pill(s,th,false)));}
 const main=AL('VERTICAL',{itemSpacing:20,paddingTop:mobile?16:32,paddingBottom:mobile?12:24,paddingLeft:mobile?16:0,paddingRight:mobile?16:0,counterAxisAlignItems:'CENTER',primaryAxisAlignItems:'SPACE_BETWEEN'});body.appendChild(main);main.layoutSizingHorizontal='FILL';main.layoutSizingVertical='FILL';
 const cw=mobile?w-32:(variant==='rail'?760:720);
 main.appendChild(conversation(th,cw,mobile?'stack':mode));
 const foot=AL('VERTICAL',{itemSpacing:10});main.appendChild(foot);if(!mobile)foot.appendChild(suggestions(th));else{const r=AL('HORIZONTAL',{itemSpacing:8});r.appendChild(pill("Status do pedido",th,false));r.appendChild(pill("Trocas",th,false));foot.appendChild(r);}
 foot.appendChild(composer(th,cw));return f;}
const themes={
 light:{bg:C.w,panel:C.z50,card:C.w,cardOpacity:1,chip:C.z100,border:C.z200,text:C.z900,muted:C.z500,accent:C.blue,onAccent:C.w,userBubble:C.z100,userBubbleOpacity:1,userText:C.z900},
 dark:{bg:C.z950,panel:C.z900,card:C.z900,cardOpacity:.8,chip:C.z800,border:C.z800,text:C.z50,muted:C.z400,accent:C.sky,onAccent:C.z950,userBubble:C.z800,userBubbleOpacity:.8,userText:C.z50,headerOpacity:.85}};
const dirs=[["Direção 1 · Balcão","Uma coluna central, resposta sem balão (ChatGPT/Claude), produtos em linhas densas.",themes.light,'rows','single'],
 ["Direção 2 · Vitrine","Trilho com dados da loja e atalhos (Granola/Linear), produtos em cartões de 20 px.",themes.light,'grid','rail'],
 ["Direção 3 · Noturno","Tema escuro com vidro a 80%, acento ciano, cartões empilhados.",themes.dark,'stack','single']];
let y=0;const out=[];
for(const [name,desc,th,mode,variant] of dirs){const sec=figma.createSection();sec.name=name;sec.x=0;sec.y=y;
 const label=T(name+": "+desc,20,"Semi Bold",C.z900,1400);sec.appendChild(label);label.x=40;label.y=32;
 const d=screen(name+" / Computador 1440",th,1440,900,mode,variant);sec.appendChild(d);d.x=40;d.y=90;
 const m=screen(name+" / Celular 375",th,375,812,mode,variant);sec.appendChild(m);m.x=1520;m.y=90;
 sec.resizeWithoutConstraints(1975,1030);y+=1130;out.push({section:sec.id,desktop:d.id,mobile:m.id});}
return out;
```
