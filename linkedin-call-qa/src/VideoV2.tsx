import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

/* Motion language lock (motion_skills):
   Intent: LinkedIn engineers, one message "score 100%, humans review flags", 45s mute-first.
   Tone: calm-confident, sharp. Easing: ease-out cubic-bezier(0.22,1,0.36,1) only.
   Entrances 10f/333ms, stagger 2f/67ms, text holds still after settle, no drift, no bounce.
   Layers: hero number/waveform, secondary red-pen underline + stamp settling late,
   ambient waveform pulse only. Static: ground, rules, footer.
   Design (impeccable_design): printed QA scorecard. Sage paper, green-black ink,
   pass green, red-pen flag, amber once. Ruled rows, no cards, no pills, no chrome. */
const C={paper:'#E9ECE5',ink:'#15211B',muted:'#55635A',rule:'#B9C2B6',green:'#0E7A4D',red:'#C0392B',amber:'#B97A08',panel:'#DFE4DB'};
const disp="'Noto Sans Display','Noto Sans',sans-serif";
const body="'Noto Sans',sans-serif";
const mono="'Noto Sans Mono','DejaVu Sans Mono',monospace";
const ease=Easing.bezier(0.22,1,0.36,1);
const cl={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
/* 333ms entrance, settles then holds perfectly still */
const enter=(f:number,delay=0)=>{const p=interpolate(f,[delay,delay+10],[0,1],{...cl,easing:ease});
 return{opacity:p,transform:`translateY(${(1-p)*18}px)`};};
const scene=(f:number,dur:number,first=false)=>{
 const inn=first?1:interpolate(f,[0,6],[0,1],{...cl,easing:ease});
 const out=interpolate(f,[dur-8,dur],[1,0],{...cl,easing:Easing.in(Easing.cubic)});
 return{opacity:Math.min(inn,out)};};
/* secondary layer: red-pen underline draws after text settles */
const Pen:React.FC<{f:number,delay:number,width?:number,color?:string}>=({f,delay,width=420,color=C.red})=>{
 const w=interpolate(f,[delay,delay+14],[0,width],{...cl,easing:ease});
 return <div style={{height:7,width:w,background:color,borderRadius:4,marginTop:18,transform:'rotate(-0.6deg)'}}/>;};
const Head:React.FC<{kicker:string,title:React.ReactNode,sub?:string,f:number,size?:number}>=({kicker,title,sub,f,size=92})=>(
 <div>
  <div style={{...enter(f,0),fontFamily:mono,fontSize:26,letterSpacing:4,color:C.green,fontWeight:700}}>{kicker}</div>
  <div style={{...enter(f,2),fontFamily:disp,fontSize:size,fontWeight:800,letterSpacing:-2.5,lineHeight:1.02,color:C.ink,marginTop:20}}>{title}</div>
  {sub&&<div style={{...enter(f,4),fontSize:37,color:C.muted,marginTop:20,lineHeight:1.35,fontWeight:500}}>{sub}</div>}
 </div>);
const Foot:React.FC<{f:number}>=({f})=>(
 <div style={{...enter(f,6),display:'flex',justifyContent:'space-between',borderTop:`2px solid ${C.rule}`,paddingTop:22,fontFamily:mono,fontSize:24,letterSpacing:2,color:C.muted}}>
  <span>PRODUCTION VOICE AI</span><span>BANGLA FIRST</span></div>);
const Wave:React.FC<{f:number,color:string,flat?:boolean,h?:number}>=({f,color,flat,h=120})=>(
 <div style={{display:'flex',alignItems:'center',gap:6,height:h}}>
  {Array.from({length:52}).map((_,i)=>{
   const base=flat?8+Math.abs(Math.sin(i*1.3))*12:20+Math.abs(Math.sin(i*0.62))*88;
   const pulse=flat?0:Math.sin(f*0.09+i*0.4)*5; /* ambient layer, bars only */
   return <div key={i} style={{width:11,height:Math.max(6,base+pulse),borderRadius:5,background:color,opacity:flat?0.5:1}}/>;})}
 </div>);
const Row:React.FC<{mark:string,color:string,text:string,f:number,delay:number}>=({mark,color,text,f,delay})=>(
 <div style={{...enter(f,delay),display:'flex',gap:24,alignItems:'baseline',borderTop:`2px solid ${C.rule}`,padding:'30px 0'}}>
  <div style={{fontFamily:disp,fontSize:46,fontWeight:800,color,width:52,flexShrink:0}}>{mark}</div>
  <div style={{fontSize:44,lineHeight:1.25,color:C.ink,fontWeight:600}}>{text}</div></div>);

/* 1 Hook 0-210, frame 0 fully visible */
const S1:React.FC=()=>{const f=useCurrentFrame()+24; /* frame 0 already settled/visible */
 const pct=Math.round(interpolate(f,[48,108],[0,100],{...cl,easing:ease}));
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,210,true)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="CALL QA · PART 2" title={<>We stopped<br/>listening<br/>to calls.</>} sub="Manual QA was checking almost nothing." f={f} size={104}/>
   <div>
    <div style={{...enter(f,8),borderTop:`3px solid ${C.ink}`,paddingTop:28}}>
     <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline'}}>
      <div style={{fontSize:40,fontWeight:700,color:C.ink}}>Manual sampling</div>
      <div style={{fontFamily:disp,fontSize:76,fontWeight:800,color:C.red}}>&lt;2%</div></div>
     <Wave f={f} color={C.red} flat h={64}/>
     <div style={{fontSize:33,color:C.muted,marginTop:8}}>98% of calls invisible.</div></div>
    <div style={{...enter(f,12),borderTop:`3px solid ${C.ink}`,paddingTop:28,marginTop:36}}>
     <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline'}}>
      <div style={{fontSize:40,fontWeight:700,color:C.ink}}>Automated QA</div>
      <div style={{fontFamily:disp,fontSize:76,fontWeight:800,color:C.green}}>{pct}%</div></div>
     <Wave f={f} color={C.green} h={110}/>
     <div style={{fontSize:33,color:C.muted,marginTop:8}}>Every call scored. Bangla and mixed language.</div>
     <Pen f={f} delay={120} width={520} color={C.green}/></div>
   </div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

/* 2 Problem 210-420 */
const S2:React.FC=()=>{const f=useCurrentFrame();
 const big=Math.round(interpolate(f,[10,70],[0,98],{...cl,easing:ease}));
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,210)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="THE BLIND SPOT" title={<>Failures surfaced<br/>as complaints.</>} sub="Not as QA reports." f={f}/>
   <div style={enter(f,6)}>
    <div style={{fontFamily:disp,fontSize:330,fontWeight:800,color:C.ink,lineHeight:0.95,letterSpacing:-8}}>{big}<span style={{color:C.red}}>%</span></div>
    <div style={{fontSize:42,fontWeight:600,color:C.ink}}>of calls never scored</div>
    <Pen f={f} delay={78} width={560}/></div>
   <div>
    <Row mark="×" color={C.red} text="Bangla pronunciation drift, unnoticed" f={f} delay={92}/>
    <Row mark="×" color={C.red} text="CRM tool call fired late, unnoticed" f={f} delay={94}/>
    <Row mark="×" color={C.red} text="Customer complained first" f={f} delay={96}/>
   </div>
   <div style={{...enter(f,112),fontFamily:disp,fontSize:46,fontWeight:700,color:C.ink,lineHeight:1.25}}>
    A complaint became our QA system. That is backwards.</div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

/* 3 Pipeline 420-750 */
const S3:React.FC=()=>{const f=useCurrentFrame();
 const nodes=[{t:'Call recording',s:'every call, not a sample'},{t:'Redis queue',s:'buffered and retryable'},{t:'FastAPI worker',s:'async scoring jobs'},{t:'Soniox STT',s:'Bangla and mixed speech'},{t:'LLM rubric scorer',s:'versioned like code'}];
 const active=Math.min(4,Math.floor(interpolate(f,[20,250],[0,5],cl)));
 const py=interpolate(f,[20,250],[0,640],{...cl,easing:Easing.inOut(Easing.cubic)});
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,330)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="THE PIPELINE" title={<>Score 100%<br/>automatically.</>} sub="Recording in. Scorecard out." f={f}/>
   <div style={{position:'relative',marginLeft:26}}>
    <div style={{position:'absolute',left:0,top:24,width:3,height:664,background:C.rule}}/>
    <div style={{position:'absolute',left:-9,top:24+py,width:21,height:21,borderRadius:'50%',background:C.green,zIndex:2}}/>
    {nodes.map((n,i)=>(
     <div key={i} style={{...enter(f,6+i*2),paddingLeft:56,paddingTop:i?26:0,paddingBottom:26,borderBottom:i<4?`2px solid ${C.rule}`:'none',
       background:i===active?C.panel:'transparent',marginLeft:-26,paddingRight:24,transition:'none'}}>
      <div style={{fontFamily:disp,fontSize:52,fontWeight:800,color:i===active?C.ink:C.muted,letterSpacing:-1}}>{n.t}</div>
      <div style={{fontSize:32,color:C.muted,marginTop:4}}>{n.s}</div>
     </div>))}
   </div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

/* 4 Scorecard 750-1020 */
const S4:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const rows=[{t:'Script compliance',v:92,c:C.green},{t:'Tool-call correctness',v:88,c:C.green},{t:'Bangla drift check',v:85,c:C.amber},{t:'Response latency',v:94,c:C.green}];
 const stamp=spring({frame:f-118,fps,config:{damping:20,stiffness:170,mass:0.9}});
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,270)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="THE RUBRIC" title={<>Four checks.<br/>Every call.</>} sub="Low scores go to a human. The rest pass alone." f={f}/>
   <div style={{borderTop:`3px solid ${C.ink}`}}>
    {rows.map((r,i)=>{const w=interpolate(f,[16+i*6,52+i*6],[0,r.v],{...cl,easing:ease});
     return <div key={i} style={{...enter(f,8+i*2),padding:'30px 0',borderBottom:`2px solid ${C.rule}`}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'baseline'}}>
       <div style={{fontSize:42,fontWeight:600,color:C.ink}}>{r.t}</div>
       <div style={{fontFamily:disp,fontSize:52,fontWeight:800,color:r.c}}>{Math.round(w)}</div></div>
      <div style={{height:14,background:C.panel,marginTop:16}}>
       <div style={{height:14,width:`${w}%`,background:r.c}}/></div>
     </div>;})}
   </div>
   <div style={{display:'flex',gap:36,alignItems:'center'}}>
    <div style={{fontFamily:mono,fontSize:32,fontWeight:700,color:C.green,border:`3px solid ${C.green}`,padding:'14px 26px',transform:'rotate(-2deg)'}}>90 · PASS</div>
    <div style={{fontFamily:mono,fontSize:32,fontWeight:700,color:C.red,border:`3px solid ${C.red}`,padding:'14px 26px',
      opacity:Math.min(1,stamp),transform:`rotate(2deg) scale(${0.85+0.15*stamp})`}}>61 · HUMAN REVIEW</div>
   </div>
   <div style={{...enter(f,140),fontSize:37,color:C.muted,lineHeight:1.4}}>
    A score without evidence is an opinion.<br/>Transcript stays beside every score.</div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

/* 5 Decision + metrics 1020-1230 */
const S5:React.FC=()=>{const f=useCurrentFrame();
 const k1=Math.round(interpolate(f,[64,124],[0,40],{...cl,easing:ease}));
 const k2=Math.round(interpolate(f,[70,130],[0,35],{...cl,easing:ease}));
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,210)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="THE DECISION RULE" title={<>Sample tiny.<br/>Score at scale.</>} sub="Manual sampling only for tiny, high-value volume." f={f}/>
   <div>
    <Row mark="→" color={C.green} text="Volume grows: score 100%" f={f} delay={10}/>
    <Row mark="→" color={C.green} text="Language gets messy: score 100%" f={f} delay={12}/>
    <Row mark="→" color={C.green} text="Humans review flags, not samples" f={f} delay={14}/>
   </div>
   <div style={{...enter(f,58),display:'flex',borderTop:`3px solid ${C.ink}`}}>
    <div style={{flex:1,paddingTop:32,borderRight:`2px solid ${C.rule}`,paddingRight:32}}>
     <div style={{fontFamily:disp,fontSize:132,fontWeight:800,color:C.green,letterSpacing:-4}}>{k1}%+</div>
     <div style={{fontSize:36,fontWeight:600,color:C.ink,marginTop:6}}>manual ops cut</div></div>
    <div style={{flex:1,paddingTop:32,paddingLeft:40}}>
     <div style={{fontFamily:disp,fontSize:132,fontWeight:800,color:C.ink,letterSpacing:-4}}>{k2}%</div>
     <div style={{fontSize:36,fontWeight:600,color:C.ink,marginTop:6}}>faster lead response</div></div>
   </div>
   <div style={{...enter(f,140),fontFamily:mono,fontSize:30,letterSpacing:2,color:C.muted}}>SAVE THIS RULE ↓</div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

/* 6 Outro 1230-1350 */
const S6:React.FC=()=>{const f=useCurrentFrame();
 return <AbsoluteFill style={{padding:'68px 72px 56px',...scene(f,120)}}>
  <div style={{display:'flex',flexDirection:'column',height:'100%',justifyContent:'space-between'}}>
   <Head kicker="NEXT IN THE SERIES" title={<>The duplicate<br/>webhook.</>} sub="One caller. Two tickets. The idempotency fix that killed it." f={f} size={100}/>
   <div>
    <Wave f={f} color={C.ink} h={100}/>
    <Pen f={f} delay={30} width={640}/>
   </div>
   <div style={{...enter(f,44),borderTop:`3px solid ${C.ink}`,paddingTop:34}}>
    <div style={{fontFamily:mono,fontSize:26,letterSpacing:4,color:C.green,fontWeight:700}}>TODAY'S RULE</div>
    <div style={{fontFamily:disp,fontSize:58,fontWeight:800,color:C.ink,lineHeight:1.18,marginTop:16}}>
     Sample tiny. Score at scale.<br/>Humans review flags.</div></div>
   <div style={{...enter(f,60),fontFamily:disp,fontSize:48,fontWeight:800,color:C.green}}>Follow for Part 3 →</div>
   <Foot f={f}/>
  </div></AbsoluteFill>;};

export const VideoV2:React.FC=()=>(
 <AbsoluteFill style={{background:C.paper,fontFamily:body,overflow:'hidden'}}>
  <Sequence from={0} durationInFrames={210}><S1/></Sequence>
  <Sequence from={210} durationInFrames={210}><S2/></Sequence>
  <Sequence from={420} durationInFrames={330}><S3/></Sequence>
  <Sequence from={750} durationInFrames={270}><S4/></Sequence>
  <Sequence from={1020} durationInFrames={210}><S5/></Sequence>
  <Sequence from={1230} durationInFrames={120}><S6/></Sequence>
 </AbsoluteFill>);
