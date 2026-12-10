import{r as n,j as e}from"./index-DbeiUUGw.js";import{u as R,a as d,g as I,b as F,h as K,O as $,Q as k,d as B,s as T}from"./AdminPanelV2-CUa0POf6.js";const h={block:String.raw`
   ▄████▄   ██▓     ▄▄▄       █    ██ ▓█████▄ ▓█████
  ▒██▀ ▀█  ▓██▒    ▒████▄     ██  ▓██▒▒██▀ ██▌▓█   ▀
  ▒▓█    ▄ ▒██░    ▒██  ▀█▄  ▓██  ▒██░░██   █▌▒███
  ▒▓▓▄ ▄██▒▒██░    ░██▄▄▄▄██ ▓▓█  ░██░░▓█▄   ▌▒▓█  ▄
  ▒ ▓███▀ ░░██████▒ ▓█   ▓██▒▒▒█████▓ ░▒████▓ ░▒████▒
  `,slant:String.raw`
     ________                __
    / ____/ /___ ___  ______/ /__
   / /   / / __ \`/ / / / __  / _ \
  / /___/ / /_/ / /_/ / /_/ /  __/
  \____/_/\__,_/\__,_/\__,_/\___/
  `,banner:String.raw`
   ######  ##         ###    ##     ## ########  ########
  ##    ## ##        ## ##   ##     ## ##     ## ##
  ##       ##       ##   ##  ##     ## ##     ## ##
  ##       ##      ##     ## ##     ## ##     ## ######
  ##       ##      ######### ##     ## ##     ## ##
  ##    ## ##      ##     ## ##     ## ##     ## ##
   ######  ######## ##     ##  #######  ########  ########
  `,small:String.raw`
   _   _
  | | | |
  | |_| |__   ___
  | __| '_ \ / _ \
  | |_| | | |  __/
   \__|_| |_|\___|
  `,bunny:String.raw`
       (\_/)
      ( •_•)
     / >🥕  bunny.cli
  `,matrix:String.raw`
  01000011 01001100
  10101010 01010101
   ░▒▓█ CLAUDE █▓▒░
  01010101 10101010
  `},_={default:{brand:"var(--brand)",bg:"var(--background)",fg:"var(--foreground)"},matrix:{brand:"#00ff66",bg:"#000000",fg:"#9bff9b"},amber:{brand:"#ffb000",bg:"#1a0f00",fg:"#ffd27a"},ice:{brand:"#7dd3fc",bg:"#03101e",fg:"#cfe9ff"},synth:{brand:"#ff39a8",bg:"#1a0033",fg:"#f0c0ff"},paper:{brand:"#111111",bg:"#f5f0e6",fg:"#1a1a1a"}};function Q(){const i=R(),b=i.brand,{conversations:r,activeId:x,newChat:f}=d(),y=I(s=>s.balance),v=I(s=>s.infinite),E=F(),j=K(E.personaId),[w,o]=n.useState(""),[M,S]=n.useState(!1),[L,p]=n.useState(!1),[m,A]=n.useState(()=>localStorage.getItem("cli.ascii")||"block"),[l,O]=n.useState(()=>localStorage.getItem("cli.theme")||"default"),N=n.useRef(null),[P,U]=n.useState(()=>$()&&k());n.useEffect(()=>{const s=()=>U($()&&k()),a=c=>{(!c.key||c.key.startsWith("axio."))&&s()};return window.addEventListener("axio:cliParticles",s),window.addEventListener("axio:terminated",s),window.addEventListener("storage",a),()=>{window.removeEventListener("axio:cliParticles",s),window.removeEventListener("axio:terminated",s),window.removeEventListener("storage",a)}},[]),n.useEffect(()=>{localStorage.setItem("cli.ascii",m)},[m]),n.useEffect(()=>{localStorage.setItem("cli.theme",l)},[l]);const u=r.find(s=>s.id===x);n.useEffect(()=>{x||f()},[x,f]),n.useEffect(()=>{N.current?.scrollIntoView({behavior:"smooth"})},[u?.messages.length,u?.messages.at(-1)?.content]);const g=!v&&y<.4,C=B(b),t=_[l]??_.default,z=h[m]??h.block,D=async s=>{s.preventDefault();const a=w.trim();if(!(!a||M||g)){if(a==="/exit"||a==="exit"||a==="quit"){i.set({cliMode:!1});return}if(a==="/settingscc"||a==="/settings"){p(!0),o("");return}if(a==="/clear"||a==="clear"){d.getState().wipe(),f(),o("");return}if(a==="/help"){const c=d.getState().activeId;d.getState().addMessage(c,{id:crypto.randomUUID(),role:"assistant",content:`Commands:
  /exit       leave CLI
  /clear      wipe chats
  /help       show this
  /model      show active model
  /settingscc CLI themes & ASCII art`,ts:Date.now()}),o("");return}if(a==="/model"){const c=d.getState().activeId;d.getState().addMessage(c,{id:crypto.randomUUID(),role:"assistant",content:`Active model: ${j.name}`,ts:Date.now()}),o("");return}o(""),S(!0);try{await T(a)}finally{S(!1)}}};return e.jsxs("div",{className:"fixed inset-0 z-40 font-mono p-4 md:p-8 overflow-auto",style:{background:t.bg,color:t.fg},children:[e.jsx("div",{className:"max-w-4xl mx-auto relative",children:e.jsxs("div",{className:"rounded-xl overflow-hidden relative",style:{border:`1px solid ${t.brand}`,background:t.bg,boxShadow:`0 0 0 1px ${t.brand}30, 0 20px 60px -10px ${t.brand}55, inset 0 0 0 1px ${t.brand}25`},children:[P&&e.jsx(W,{color:t.brand}),e.jsxs("div",{className:"flex items-center gap-1.5 px-3 py-2",style:{borderBottom:`1px solid ${t.brand}60`,background:`linear-gradient(180deg, ${t.brand}25, ${t.brand}08)`},children:[e.jsx("span",{className:"size-3 rounded-full",style:{background:t.brand,boxShadow:`0 0 6px ${t.brand}`}}),e.jsx("span",{className:"size-3 rounded-full",style:{background:`${t.brand}b0`}}),e.jsx("span",{className:"size-3 rounded-full",style:{background:`${t.brand}60`}}),e.jsxs("span",{className:"ml-3 text-xs opacity-80",children:[C.toLowerCase(),"-cli — ",j.short," · ",v?"∞":y.toFixed(2)," BC · theme:",l]}),e.jsx("button",{onClick:()=>p(!0),className:"ml-auto text-xs opacity-70 hover:opacity-100",children:"[~] settings"}),e.jsx("button",{onClick:()=>i.set({cliMode:!1}),className:"text-xs opacity-70 hover:opacity-100",children:"[x] exit"})]}),e.jsxs("div",{className:"p-4 md:p-6",children:[e.jsx("pre",{className:"text-[10px] md:text-xs leading-tight whitespace-pre",style:{color:t.brand},children:z}),e.jsxs("div",{className:"mt-2 text-xs opacity-70",children:[e.jsx("span",{style:{color:t.brand},children:"*"})," Welcome to ",C," Code · type ",e.jsx("span",{style:{color:t.fg},children:"/help"})," for commands · ",e.jsx("span",{style:{color:t.fg},children:"/settingscc"})," for themes"]}),e.jsxs("div",{className:"mt-6 space-y-3 text-sm",children:[u?.messages.map(s=>e.jsx("div",{children:s.role==="user"?e.jsxs("div",{children:[e.jsx("span",{style:{color:t.brand},children:"$"})," ",e.jsx("span",{style:{color:t.fg},children:s.content})]}):e.jsxs("div",{className:"whitespace-pre-wrap",children:[e.jsx("span",{style:{color:t.brand},children:"▌"})," ",s.thinking&&e.jsxs("span",{className:"opacity-60 italic",children:["[reasoning · ",s.thinking.length,"c hidden]",`
`]}),s.content]})},s.id)),e.jsx("div",{ref:N})]}),e.jsxs("form",{onSubmit:D,className:"mt-4 flex items-center gap-2",children:[e.jsx("span",{style:{color:t.brand},children:"$"}),e.jsx("input",{autoFocus:!0,value:w,onChange:s=>o(s.target.value),disabled:g,placeholder:g?"out of credits — type /exit to leave":"type a message or /settingscc…",className:"flex-1 bg-transparent outline-none cursor-blink",style:{color:t.fg}})]})]})]})}),L&&e.jsx("div",{className:"fixed inset-0 z-50 grid place-items-center bg-black/70 p-4",onClick:()=>p(!1),children:e.jsxs("div",{onClick:s=>s.stopPropagation(),className:"w-full max-w-2xl rounded-lg p-5 font-mono",style:{background:t.bg,border:`1px solid ${t.brand}`,color:t.fg},children:[e.jsxs("div",{className:"flex items-center justify-between mb-4",children:[e.jsx("h2",{className:"text-sm uppercase tracking-widest",style:{color:t.brand},children:"// cli settings"}),e.jsx("button",{onClick:()=>p(!1),className:"text-xs opacity-70 hover:opacity-100",children:"[close]"})]}),e.jsxs("div",{className:"mb-5",children:[e.jsx("div",{className:"text-xs uppercase tracking-wider opacity-70 mb-2",children:"Color theme"}),e.jsx("div",{className:"grid grid-cols-2 md:grid-cols-3 gap-2",children:Object.entries(_).map(([s,a])=>e.jsxs("button",{onClick:()=>O(s),className:"text-left p-2 rounded text-xs",style:{background:a.bg,color:a.fg,border:`1px solid ${s===l?a.brand:a.brand+"40"}`,outline:s===l?`2px solid ${a.brand}`:"none"},children:[e.jsxs("div",{style:{color:a.brand},children:["● ",s]}),e.jsx("div",{className:"opacity-70",children:"$ echo hi"})]},s))})]}),e.jsxs("div",{children:[e.jsx("div",{className:"text-xs uppercase tracking-wider opacity-70 mb-2",children:"ASCII art"}),e.jsx("div",{className:"grid grid-cols-1 md:grid-cols-2 gap-2 max-h-72 overflow-auto",children:Object.entries(h).map(([s,a])=>e.jsxs("button",{onClick:()=>A(s),className:"text-left p-2 rounded",style:{border:`1px solid ${s===m?t.brand:t.brand+"40"}`,outline:s===m?`2px solid ${t.brand}`:"none"},children:[e.jsx("div",{className:"text-[10px] uppercase opacity-70 mb-1",children:s}),e.jsx("pre",{className:"text-[8px] leading-tight whitespace-pre overflow-hidden",style:{color:t.brand},children:a})]},s))})]})]})})]})}function W({color:i}){const b=n.useMemo(()=>Array.from({length:36},()=>({x:Math.random()*100,y:Math.random()*100,d:4+Math.random()*12,s:.3+Math.random()*.9,delay:-Math.random()*8})),[]);return e.jsxs("div",{className:"pointer-events-none absolute inset-0 z-0 overflow-hidden","aria-hidden":!0,children:[e.jsx("style",{children:`
        @keyframes axioCliFloat {
          0%   { transform: translate3d(0,0,0) scale(1); opacity: 0; }
          15%  { opacity: 1; }
          50%  { transform: translate3d(20px,-40px,0) scale(1.15); }
          85%  { opacity: 1; }
          100% { transform: translate3d(-15px,-90px,0) scale(0.9); opacity: 0; }
        }
      `}),b.map((r,x)=>e.jsx("span",{style:{position:"absolute",left:`${r.x}%`,top:`${r.y}%`,width:r.d,height:r.d,borderRadius:"9999px",background:i,boxShadow:`0 0 ${r.d*1.5}px ${i}`,opacity:.55*r.s,animation:`axioCliFloat ${8+r.s*6}s ease-in-out ${r.delay}s infinite`,filter:"blur(0.5px)"}},x))]})}export{Q as C};
