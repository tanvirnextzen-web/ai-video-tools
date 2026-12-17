import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

const C={bg:'#070B14',border:'rgba(148,163,184,0.18)',text:'#F1F5F9',muted:'#94A3B8',cyan:'#38BDF8',emerald:'#10B981',rose:'#F43F5E',amber:'#F59E0B',violet:'#A78BFA'};
const font="Inter,'Helvetica Neue',Arial,'DejaVu Sans',sans-serif";
const mono="'JetBrains Mono','DejaVu Sans Mono',monospace";
const ease=Easing.bezier(0.22,1,0.36,1);
// Smoother: heavily damped spring, no overshoot bounce
const spr=(f:number,fps:number,d=0)=>spring({frame:f-d,fps,config:{damping:30,stiffness:85,mass:1.1}});
const rise=(f:number,fps:number,d=0)=>{const s=spr(f,fps,d);return{opacity:Math.min(1,Math.max(0,0.15+s*0.85)),transform:`translateY(${(1-s)*26}px)`};};
const scene=(f:number,dur:number)=>{const inn=interpolate(f,[0,18],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease});const out=interpolate(f,[dur-18,dur],[1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease});const y=interpolate(f,[0,18],[18,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease});const drift=Math.sin(f*0.012)*4;return{opacity:Math.min(inn,out),transform:`translateY(${y+drift}px)`};};

const Card:React.FC<{style?:React.CSSProperties,children:React.ReactNode,glow?:string}>=({style,children,glow})=>(
 <div style={{background:'linear-gradient(160deg,rgba(30,41,59,0.92),rgba(15,23,42,0.96))',border:`1px solid ${glow?glow+'66':C.border}`,borderRadius:20,boxShadow:'0 10px 28px rgba(0,0,0,0.35)',padding:36,...style}}>{children}</div>);
const Pill:React.FC<{color:string,children:React.ReactNode,style?:React.CSSProperties}>=({color,children,style})=>(
 <div style={{display:'inline-flex',alignItems:'center',gap:10,padding:'10px 22px',borderRadius:999,border:`1px solid ${color}88`,background:`${color}1A`,color,fontFamily:mono,fontSize:29,fontWeight:700,letterSpacing:1,whiteSpace:'nowrap',...style}}>{children}</div>);
const Title:React.FC<{kicker:string,title:string,sub?:string,frame:number,fps:number}>=({kicker,title,sub,frame,fps})=>(
 <div style={{...rise(frame,fps,0),textAlign:'left'}}>
  <div style={{fontFamily:mono,fontSize:27,letterSpacing:5,color:C.cyan,fontWeight:700}}>{kicker}</div>
  <div style={{fontSize:72,fontWeight:800,letterSpacing:-2,lineHeight:1.06,color:C.text,marginTop:14}}>{title}</div>
  {sub&&<div style={{fontSize:36,color:C.muted,marginTop:16,lineHeight:1.35}}>{sub}</div>}
 </div>);
const Wave:React.FC<{frame:number,color:string,flat?:boolean}>=({frame,color,flat})=>(
 <div style={{display:'flex',alignItems:'center',gap:7,height:110}}>
  {Array.from({length:46}).map((_,i)=>{
   const h=flat?10+Math.abs(Math.sin(i*1.3))*10:24+Math.abs(Math.sin(i*0.7+frame*0.07))*80;
   return <div key={i} style={{width:11,height:h,borderRadius:6,background:color,opacity:flat?0.45:0.95}}/>;
  })}
 </div>);
const Packet:React.FC<{x:number,y:number,color?:string}>=({x,y,color=C.cyan})=>(
 <div style={{position:'absolute',left:x,top:y,width:22,height:22,borderRadius:'50%',background:color,boxShadow:`0 0 20px ${color}`}}/>);
const Check:React.FC<{text:string,color:string,frame:number,fps:number,delay:number}>=({text,color,frame,fps,delay})=>(
 <div style={{...rise(frame,fps,delay),display:'flex',gap:18,alignItems:'flex-start',marginTop:30}}>
  <div style={{width:40,height:40,borderRadius:'50%',border:`2px solid ${color}`,color,display:'flex',alignItems:'center',justifyContent:'center',fontSize:26,fontWeight:800,flexShrink:0,marginTop:2}}>✓</div>
  <div style={{fontSize:39,lineHeight:1.28,color:C.text,fontWeight:600}}>{text}</div>
 </div>);

/* 1 Hook 0-210 Frame0 visible */
const S1:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const pct=Math.round(interpolate(f,[30,120],[0,100],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease}));
 return <AbsoluteFill style={{padding:'64px 64px',...scene(f,210)}}>
  <Title kicker="PRODUCTION VOICE AI · PART 2" title="We stopped listening to calls." sub="Manual QA was checking almost nothing." frame={f} fps={fps}/>
  <Card glow={C.rose} style={{marginTop:46,...rise(f,fps,6)}}>
   <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
    <div style={{fontSize:42,fontWeight:700,color:C.text}}>Manual QA Sampling</div><Pill color={C.rose}>&lt;2% checked</Pill></div>
   <div style={{marginTop:22}}><Wave frame={f} color={C.rose} flat/></div>
   <div style={{fontSize:32,color:C.muted,marginTop:14}}>98% of calls invisible.</div>
  </Card>
  <Card glow={C.emerald} style={{marginTop:34,...rise(f,fps,18)}}>
   <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
    <div style={{fontSize:42,fontWeight:700,color:C.text}}>Automated Call QA</div><Pill color={C.emerald}>{pct}% scored</Pill></div>
   <div style={{marginTop:22}}><Wave frame={f} color={C.emerald}/></div>
   <div style={{fontSize:32,color:C.muted,marginTop:14}}>Every call. Bangla and mixed language.</div>
  </Card>
  <div style={{...rise(f,fps,55),marginTop:42,fontFamily:mono,fontSize:29,letterSpacing:3,color:C.muted}}>NO ONE PRESSES PLAY →</div>
  <div style={{display:'flex',gap:24,marginTop:30,...rise(f,fps,70)}}>
   <Card glow={C.rose} style={{flex:1,padding:'26px 30px'}}><div style={{fontFamily:mono,fontSize:22,letterSpacing:2,color:C.rose,fontWeight:700}}>OLD WAY</div><div style={{fontSize:35,fontWeight:800,color:C.text,marginTop:10}}>Sample and hope</div></Card>
   <Card glow={C.emerald} style={{flex:1,padding:'26px 30px'}}><div style={{fontFamily:mono,fontSize:22,letterSpacing:2,color:C.emerald,fontWeight:700}}>NEW WAY</div><div style={{fontSize:35,fontWeight:800,color:C.text,marginTop:10}}>Score everything</div></Card>
  </div>
 </AbsoluteFill>;};

/* 2 Problem 210-420 */
const S2:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const big=Math.round(interpolate(f,[15,90],[0,98],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease}));
 return <AbsoluteFill style={{padding:'64px 64px',...scene(f,210)}}>
  <Title kicker="THE BLIND SPOT" title="Failures surfaced as complaints." sub="Not as QA reports." frame={f} fps={fps}/>
  <Card glow={C.amber} style={{marginTop:52,textAlign:'center',padding:'52px 36px',...rise(f,fps,10)}}>
   <div style={{fontFamily:mono,fontSize:170,fontWeight:800,color:C.amber,lineHeight:1}}>{big}%</div>
   <div style={{fontSize:38,color:C.text,fontWeight:600,marginTop:18}}>of calls never scored</div>
  </Card>
  <div style={{marginTop:40}}>
   <Check text="Bangla pronunciation drift, unnoticed" color={C.rose} frame={f} fps={fps} delay={45}/>
   <Check text="CRM tool call fired late, unnoticed" color={C.amber} frame={f} fps={fps} delay={62}/>
   <Check text="Customer complained first" color={C.rose} frame={f} fps={fps} delay={79}/>
  </div>
  <Card glow={C.rose} style={{marginTop:52,padding:'34px 40px',...rise(f,fps,105)}}>
   <div style={{fontFamily:mono,fontSize:25,letterSpacing:3,color:C.rose,fontWeight:700}}>THE REAL COST</div>
   <div style={{fontSize:40,color:C.text,fontWeight:600,marginTop:14,lineHeight:1.35}}>A complaint became our QA system. That is backwards.</div>
  </Card>
 </AbsoluteFill>;};

/* 3 Pipeline 420-750 */
const S3:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const nodes=[{t:'Call Recording',s:'every call, not a sample',c:C.cyan},{t:'Redis Queue',s:'buffered and retryable',c:C.rose},{t:'FastAPI Worker',s:'async scoring jobs',c:C.violet},{t:'Soniox STT',s:'Bangla and mixed speech',c:C.cyan},{t:'LLM Rubric Scorer',s:'versioned like code',c:C.emerald}];
 const active=Math.min(4,Math.floor(interpolate(f,[25,270],[0,5],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})));
 const py=interpolate(f,[25,270],[380,1000],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.cubic)});
 return <AbsoluteFill style={{padding:'60px 64px',...scene(f,330)}}>
  <Title kicker="THE PIPELINE" title="Score 100% automatically." sub="Recording in. Scorecard out." frame={f} fps={fps}/>
  <div style={{position:'absolute',left:85,top:380,width:3,height:620,background:'rgba(56,189,248,0.28)'}}/>
  <Packet x={75} y={py} color={C.emerald}/>
  <div style={{marginTop:40,marginLeft:44}}>
   {nodes.map((n,i)=>(
    <Card key={i} glow={i===active?n.c:undefined} style={{...rise(f,fps,8+i*16),marginTop:i?22:0,padding:'30px 36px',opacity:i===active?1:0.6,transform:`scale(${i===active?1.015:1})`}}>
     <div style={{fontSize:42,fontWeight:700,color:C.text}}>{n.t}</div>
     <div style={{fontSize:30,color:C.muted,marginTop:6}}>{n.s}</div>
    </Card>))}
  </div>
 </AbsoluteFill>;};

/* 4 Scorecard 750-1020 */
const S4:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const rows=[{t:'Script compliance',v:92,c:C.emerald},{t:'Tool-call correctness',v:88,c:C.cyan},{t:'Bangla drift check',v:85,c:C.amber},{t:'Response latency',v:94,c:C.emerald}];
 return <AbsoluteFill style={{padding:'64px 64px',...scene(f,270)}}>
  <Title kicker="THE RUBRIC" title="Four checks. Every call." sub="Low scores go to a human. The rest pass alone." frame={f} fps={fps}/>
  <Card glow={C.cyan} style={{marginTop:48,padding:'44px 40px',...rise(f,fps,10)}}>
   {rows.map((r,i)=>{const w=interpolate(f,[30+i*22,95+i*22],[0,r.v],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease});
    return <div key={i} style={{marginTop:i?38:0}}>
     <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
      <div style={{fontSize:37,fontWeight:600,color:C.text}}>{r.t}</div>
      <div style={{fontFamily:mono,fontSize:37,fontWeight:800,color:r.c}}>{Math.round(w)}</div></div>
     <div style={{height:16,borderRadius:8,background:'rgba(148,163,184,0.16)',marginTop:14}}>
      <div style={{height:16,borderRadius:8,width:`${w}%`,background:r.c,boxShadow:`0 0 14px ${r.c}66`}}/></div>
    </div>;})}
  </Card>
  <div style={{display:'flex',gap:18,marginTop:40,justifyContent:'center',...rise(f,fps,105)}}>
   <Pill color={C.emerald}>Score 90 · PASS</Pill><Pill color={C.rose}>Score 61 · HUMAN REVIEW</Pill>
  </div>
  <div style={{...rise(f,fps,125),marginTop:38,fontSize:34,color:C.muted,textAlign:'center',lineHeight:1.4}}>A score without evidence is an opinion.<br/>Transcript stays beside every score.</div>
 </AbsoluteFill>;};

/* 5 Decision + metrics 1020-1230 */
const S5:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 const k1=Math.round(interpolate(f,[70,140],[0,40],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease}));
 const k2=Math.round(interpolate(f,[82,152],[0,35],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:ease}));
 return <AbsoluteFill style={{padding:'64px 64px',...scene(f,210)}}>
  <Title kicker="THE DECISION RULE" title="Sample tiny. Score at scale." sub="Manual sampling only for tiny high-value volume." frame={f} fps={fps}/>
  <div style={{marginTop:36}}>
   <Check text="Volume grows: score 100%" color={C.emerald} frame={f} fps={fps} delay={25}/>
   <Check text="Language gets messy: score 100%" color={C.cyan} frame={f} fps={fps} delay={42}/>
   <Check text="Humans review flags, not samples" color={C.violet} frame={f} fps={fps} delay={59}/>
  </div>
  <div style={{display:'flex',gap:28,marginTop:52,...rise(f,fps,68)}}>
   <Card glow={C.emerald} style={{flex:1,padding:'34px 36px'}}>
    <div style={{fontFamily:mono,fontSize:88,fontWeight:800,color:C.emerald}}>{k1}%+</div>
    <div style={{fontSize:33,color:C.text,fontWeight:600,marginTop:10}}>Manual Ops Cut</div></Card>
   <Card glow={C.cyan} style={{flex:1,padding:'34px 36px'}}>
    <div style={{fontFamily:mono,fontSize:88,fontWeight:800,color:C.cyan}}>{k2}%</div>
    <div style={{fontSize:33,color:C.text,fontWeight:600,marginTop:10}}>Faster Lead Response</div></Card>
  </div>
  <div style={{...rise(f,fps,120),marginTop:44,display:'flex',justifyContent:'center'}}><Pill color={C.amber} style={{fontSize:33,padding:'15px 34px'}}>🔖 Save this rule</Pill></div>
 </AbsoluteFill>;};

/* 6 Outro 1230-1350 */
const S6:React.FC=()=>{const f=useCurrentFrame();const{fps}=useVideoConfig();
 return <AbsoluteFill style={{padding:'72px 64px',...scene(f,120)}}>
  <div style={rise(f,fps,0)}>
   <div style={{fontFamily:mono,fontSize:28,letterSpacing:5,color:C.cyan,fontWeight:700}}>PRODUCTION VOICE AI</div>
   <div style={{fontSize:84,fontWeight:800,letterSpacing:-2,color:C.text,marginTop:18}}>Part 2 of 4</div>
   <div style={{display:'flex',gap:14,marginTop:36}}>
    {[0,1,2,3].map(i=><div key={i} style={{flex:1,height:12,borderRadius:6,background:i<2?C.cyan:'rgba(148,163,184,0.25)'}}/>)}
   </div></div>
  <Card glow={C.cyan} style={{marginTop:56,...rise(f,fps,16)}}>
   <div style={{fontFamily:mono,fontSize:27,letterSpacing:4,color:C.muted}}>NEXT IN THE SERIES</div>
   <div style={{fontSize:58,fontWeight:800,color:C.text,marginTop:16,lineHeight:1.14}}>The Duplicate Webhook</div>
   <div style={{display:'flex',gap:16,marginTop:28}}><Pill color={C.rose}>Two tickets</Pill><Pill color={C.emerald}>Idempotency fix</Pill></div>
   <div style={{fontSize:34,color:C.muted,marginTop:28,lineHeight:1.4}}>One caller. Two tickets. The fix that killed it.</div>
  </Card>
  <Card glow={C.emerald} style={{marginTop:36,padding:'32px 40px',...rise(f,fps,34)}}>
   <div style={{fontFamily:mono,fontSize:26,letterSpacing:4,color:C.emerald,fontWeight:700}}>TODAY'S RULE</div>
   <div style={{fontSize:39,color:C.text,fontWeight:600,marginTop:14,lineHeight:1.35}}>Sample tiny. Score at scale. Humans review flags.</div>
  </Card>
  <div style={{...rise(f,fps,52),marginTop:48,textAlign:'center'}}><Pill color={C.amber} style={{fontSize:38,padding:'20px 44px'}}>Follow for Part 3 →</Pill></div>
  <div style={{...rise(f,fps,62),marginTop:48,fontFamily:mono,fontSize:28,letterSpacing:3,color:C.muted,textAlign:'center'}}>PRODUCTION VOICE AI · BANGLA FIRST</div>
 </AbsoluteFill>;};

export const Video:React.FC=()=>{const f=useCurrentFrame();const{durationInFrames}=useVideoConfig();
 const driftX=Math.sin(f*0.008)*10;
 return <AbsoluteFill style={{background:C.bg,fontFamily:font,overflow:'hidden'}}>
  <div style={{position:'absolute',inset:-40,transform:`translateX(${driftX}px)`,background:'radial-gradient(900px 700px at 50% 18%,rgba(56,189,248,0.12),transparent 65%)'}}/>
  <div style={{position:'absolute',inset:0,backgroundImage:'radial-gradient(rgba(148,163,184,0.13) 1.6px,transparent 1.6px)',backgroundSize:'44px 44px'}}/>
  <Sequence from={0} durationInFrames={210}><S1/></Sequence>
  <Sequence from={210} durationInFrames={210}><S2/></Sequence>
  <Sequence from={420} durationInFrames={330}><S3/></Sequence>
  <Sequence from={750} durationInFrames={270}><S4/></Sequence>
  <Sequence from={1020} durationInFrames={210}><S5/></Sequence>
  <Sequence from={1230} durationInFrames={120}><S6/></Sequence>
  <div style={{position:'absolute',top:0,left:0,height:4,width:`${(f/durationInFrames)*100}%`,background:`linear-gradient(90deg,${C.cyan},${C.emerald})`}}/>
 </AbsoluteFill>;};
