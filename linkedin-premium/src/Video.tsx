import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

const C = {bg:'#070B14',card:'#0F172A',border:'rgba(148,163,184,0.18)',text:'#F1F5F9',muted:'#94A3B8',cyan:'#38BDF8',emerald:'#10B981',rose:'#F43F5E',amber:'#F59E0B',violet:'#A78BFA'};
const font = "Inter, 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif";
const mono = "'JetBrains Mono', 'DejaVu Sans Mono', monospace";

const spr = (frame:number, fps:number, delay=0) => spring({frame: frame-delay, fps, config:{damping:16, stiffness:130, mass:0.9}});
const fadeUp = (frame:number, fps:number, delay=0) => {
  const s = spr(frame, fps, delay);
  return {opacity: Math.min(1, Math.max(0, s)), transform:`translateY(${(1-s)*36}px)`};
};
const sceneFade = (frame:number, dur:number) => {
  const inn = interpolate(frame,[0,12],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const out = interpolate(frame,[dur-12,dur],[1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const y = interpolate(frame,[0,12],[24,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.out(Easing.cubic)});
  return {opacity: Math.min(inn,out), transform:`translateY(${y}px)`};
};

const Card:React.FC<{style?:React.CSSProperties, children:React.ReactNode, glow?:string}> = ({style,children,glow}) => (
  <div style={{background:'linear-gradient(160deg, rgba(30,41,59,0.92), rgba(15,23,42,0.96))', border:`1px solid ${glow?glow+'66':C.border}`, borderRadius:20, boxShadow:'0 10px 28px rgba(0,0,0,0.35)', padding:36, ...style}}>{children}</div>
);
const Pill:React.FC<{color:string, children:React.ReactNode, style?:React.CSSProperties}> = ({color,children,style}) => (
  <div style={{display:'inline-flex',alignItems:'center',gap:10,padding:'10px 22px',borderRadius:999,border:`1px solid ${color}88`,background:`${color}1A`,color,fontFamily:mono,fontSize:30,fontWeight:700,letterSpacing:1,whiteSpace:'nowrap',...style}}>{children}</div>
);
const Title:React.FC<{kicker:string,title:string,sub?:string,frame:number,fps:number,delay?:number}> = ({kicker,title,sub,frame,fps,delay=0}) => (
  <div style={{...fadeUp(frame,fps,delay),textAlign:'left'}}>
    <div style={{fontFamily:mono,fontSize:27,letterSpacing:5,color:C.cyan,fontWeight:700}}>{kicker}</div>
    <div style={{fontSize:74,fontWeight:800,letterSpacing:-2,lineHeight:1.05,color:C.text,marginTop:14}}>{title}</div>
    {sub && <div style={{fontSize:36,color:C.muted,marginTop:16,lineHeight:1.35}}>{sub}</div>}
  </div>
);
const Wave:React.FC<{frame:number,color:string,broken?:boolean}> = ({frame,color,broken}) => (
  <div style={{display:'flex',alignItems:'center',gap:7,height:118}}>
    {Array.from({length:46}).map((_,i)=>{
      const base = broken && i>28 ? 8+Math.abs(Math.sin(i*3.7))*14 : 26+Math.abs(Math.sin(i*0.85+frame*0.16))*84;
      const c = broken && i>28 ? C.rose : color;
      return <div key={i} style={{width:11,height:base,borderRadius:6,background:c,opacity:broken&&i>28?0.55:0.95}}/>;
    })}
  </div>
);
const Packet:React.FC<{x:number,y:number,color?:string,size?:number}> = ({x,y,color=C.cyan,size=22}) => (
  <div style={{position:'absolute',left:x,top:y,width:size,height:size,borderRadius:'50%',background:color,boxShadow:`0 0 18px ${color}`}}/>
);
const Check:React.FC<{text:string,color:string,frame:number,fps:number,delay:number}> = ({text,color,frame,fps,delay}) => (
  <div style={{...fadeUp(frame,fps,delay),display:'flex',gap:18,alignItems:'flex-start',marginTop:36}}>
    <div style={{width:40,height:40,borderRadius:'50%',border:`2px solid ${color}`,color,display:'flex',alignItems:'center',justifyContent:'center',fontSize:26,fontWeight:800,flexShrink:0,marginTop:2}}>✓</div>
    <div style={{fontSize:40,lineHeight:1.25,color:C.text,fontWeight:600}}>{text}</div>
  </div>
);

/* Scene 1 — cards + routing-preview strip filling the bottom */
const S1:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  const shake = frame>55&&frame<95 ? Math.sin(frame*1.6)*5 : 0;
  const shatter = interpolate(frame,[50,80],[0,1],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  const s2 = spr(frame,fps,20);
  return <AbsoluteFill style={{padding:'64px 64px',...sceneFade(frame,180)}}>
    <Title kicker="PRODUCTION VOICE AI · PART 1" title="Speech-to-Speech vs Cascade" sub="English demos lie. Bangla production calls don't." frame={frame} fps={fps}/>
    <Card glow={C.emerald} style={{marginTop:48,...fadeUp(frame,fps,8)}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
        <div style={{fontSize:42,fontWeight:700,color:C.text}}>English Demo</div>
        <Pill color={C.emerald}>320ms · OK</Pill>
      </div>
      <div style={{marginTop:24}}><Wave frame={frame} color={C.emerald}/></div>
      <div style={{fontSize:32,color:C.muted,marginTop:16}}>Smooth. Warm. Magical.</div>
    </Card>
    <Card glow={C.rose} style={{marginTop:36,opacity:Math.min(1,Math.max(0,s2)),transform:`translateX(${shake}px) translateY(${(1-s2)*36}px)`}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
        <div style={{fontSize:42,fontWeight:700,color:C.text}}>Bangla + CRM Webhook</div>
        <Pill color={C.rose}>BROKEN</Pill>
      </div>
      <div style={{marginTop:24,position:'relative'}}>
        <Wave frame={frame} color={C.amber} broken/>
        {shatter>0 && Array.from({length:9}).map((_,i)=>(
          <Packet key={i} size={12} color={C.rose} x={640+Math.cos(i*0.9)*130*shatter} y={44+Math.sin(i*1.3)*58*shatter}/>
        ))}
      </div>
      <div style={{display:'flex',gap:16,marginTop:20}}>
        <Pill color={C.rose}>DRIFT</Pill><Pill color={C.amber}>TOOL TIMEOUT</Pill>
      </div>
    </Card>
    <div style={{...fadeUp(frame,fps,45),marginTop:44,fontFamily:mono,fontSize:29,letterSpacing:3,color:C.muted}}>LATENCY IS NOT THE HARD PART →</div>
    <div style={{display:'flex',gap:24,marginTop:30,...fadeUp(frame,fps,58)}}>
      <Card glow={C.violet} style={{flex:1,padding:'26px 30px'}}>
        <div style={{fontFamily:mono,fontSize:22,letterSpacing:2,color:C.violet,fontWeight:700}}>ENGLISH-ONLY CALLS</div>
        <div style={{fontSize:36,fontWeight:800,color:C.text,marginTop:10}}>Speech-to-Speech</div>
      </Card>
      <Card glow={C.cyan} style={{flex:1,padding:'26px 30px'}}>
        <div style={{fontFamily:mono,fontSize:22,letterSpacing:2,color:C.cyan,fontWeight:700}}>BANGLA / MIXED LANGUAGE</div>
        <div style={{fontSize:36,fontWeight:800,color:C.text,marginTop:10}}>Cascade</div>
      </Card>
    </div>
  </AbsoluteFill>;
};

/* Scene 2 — full-width centred black box, alert chips in a clean row below, no overlap */
const S2:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  const pulse = 1+Math.sin(frame*0.14)*0.07;
  const px = interpolate(frame,[10,70],[90,860],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.cubic)});
  const chip1=spr(frame,fps,80), chip2=spr(frame,fps,96);
  return <AbsoluteFill style={{padding:'64px 64px',...sceneFade(frame,270)}}>
    <Title kicker="OPTION 1" title="Native Speech-to-Speech" sub="One model. One black box." frame={frame} fps={fps}/>
    <div style={{...fadeUp(frame,fps,10),marginTop:48,display:'flex',alignItems:'center',gap:22}}>
      <div style={{fontFamily:mono,fontSize:26,color:C.muted,letterSpacing:2,whiteSpace:'nowrap'}}>CALLER AUDIO</div>
      <div style={{position:'relative',flex:1,height:26}}>
        <div style={{position:'absolute',left:0,right:0,top:12,height:3,background:'rgba(167,139,250,0.30)',borderRadius:2}}/>
        <Packet x={Math.min(px,600)} y={2} color={C.violet}/>
      </div>
      <div style={{fontFamily:mono,fontSize:30,color:C.violet}}>↓</div>
    </div>
    <Card glow={C.violet} style={{marginTop:28,height:560,display:'flex',flexDirection:'column',alignItems:'center',justifyContent:'center',...fadeUp(frame,fps,16)}}>
      <div style={{fontSize:200,fontWeight:800,color:C.violet,transform:`scale(${pulse})`,lineHeight:1}}>?</div>
      <div style={{fontFamily:mono,fontSize:30,color:C.muted,letterSpacing:3,marginTop:28}}>SINGLE BLACK BOX</div>
      <div style={{fontSize:34,color:C.text,marginTop:16,textAlign:'center'}}>STT + LLM + TTS, hidden inside</div>
      <div style={{display:'flex',gap:16,marginTop:30}}>
        <Pill color={C.violet}>STT</Pill><Pill color={C.violet}>LLM</Pill><Pill color={C.violet}>TTS</Pill>
      </div>
    </Card>
    <div style={{display:'flex',gap:20,marginTop:40,justifyContent:'center'}}>
      <div style={{transform:`scale(${chip1})`,opacity:chip1}}><Pill color={C.rose}>⚠ Bangla Drift</Pill></div>
      <div style={{transform:`scale(${chip2})`,opacity:chip2}}><Pill color={C.amber}>⚠ Missed CRM Tool Call</Pill></div>
    </div>
    <div style={{...fadeUp(frame,fps,130),marginTop:56,fontSize:56,fontWeight:800,letterSpacing:-1,color:C.text,lineHeight:1.2,textAlign:'center'}}>
      Ear failed or brain failed?<br/><span style={{color:C.rose}}>You can't tell.</span>
    </div>
  </AbsoluteFill>;
};

/* Scene 3 — rail centred in a narrow gutter, wider cards, footer card fills bottom */
const S3:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  const nodes=[
    {t:'Twilio SIP Trunk',s:'Asterisk PJSIP · call control',c:C.cyan},
    {t:'Provider Router',s:'failover + retries',c:C.rose},
    {t:'STT → LLM + Tools → TTS',s:'Vapi / Speaklar / Bland AI',c:C.cyan},
    {t:'Laravel Retry Queue',s:'CRM Webhook · 200 OK',c:C.emerald},
  ];
  const active = Math.min(3, Math.floor(interpolate(frame,[30,250],[0,4],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})));
  const py = interpolate(frame,[30,250],[402,994],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.quad)});
  return <AbsoluteFill style={{padding:'60px 64px',...sceneFade(frame,330)}}>
    <Title kicker="OPTION 2" title="Cascade Pipeline" sub="Every hop visible. Every hop fixable." frame={frame} fps={fps}/>
    <div style={{position:'absolute',left:85,top:402,width:3,height:592,background:'rgba(56,189,248,0.28)'}}/>
    <Packet x={75} y={py}/>
    <div style={{marginTop:44,marginLeft:44}}>
      {nodes.map((n,i)=>(
        <Card key={i} glow={i===active?n.c:undefined} style={{...fadeUp(frame,fps,10+i*14),marginTop:i?28:0,padding:'38px 36px',opacity:i===active?1:0.62}}>
          <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
            <div>
              <div style={{fontSize:44,fontWeight:700,color:C.text}}>{n.t}</div>
              <div style={{fontSize:31,color:C.muted,marginTop:8}}>{n.s}</div>
            </div>
            {i===3 && <Pill color={C.emerald}>200 OK</Pill>}
          </div>
        </Card>
      ))}
    </div>
    <Card glow={C.amber} style={{marginTop:36,padding:'30px 36px',...fadeUp(frame,fps,120)}}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
        <div style={{fontSize:36,fontWeight:700,color:C.text,lineHeight:1.3}}>Every hop visible.<br/>Every hop fixable.</div>
        <div style={{display:'flex',flexDirection:'column',gap:16,alignItems:'flex-end'}}>
          <Pill color={C.amber}>+400ms</Pill>
          <Pill color={C.emerald}>100% debuggable</Pill>
        </div>
      </div>
    </Card>
  </AbsoluteFill>;
};

/* Scene 4 — taller decision cards, wrong-route line in a full-width footer card */
const S4:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  return <AbsoluteFill style={{padding:'64px 56px',...sceneFade(frame,300)}}>
    <Title kicker="THE DECISION RULE" title="Production Routing Rule" sub="Screenshot this. Use it on your next build." frame={frame} fps={fps}/>
    <div style={{display:'flex',gap:32,marginTop:52}}>
      <Card glow={C.violet} style={{flex:1,padding:40,...fadeUp(frame,fps,12)}}>
        <div style={{fontFamily:mono,fontSize:27,letterSpacing:3,color:C.violet,fontWeight:700}}>USE</div>
        <div style={{fontSize:48,fontWeight:800,color:C.text,marginTop:12,lineHeight:1.1}}>Speech-to-Speech</div>
        <Check text="English-only calls" color={C.violet} frame={frame} fps={fps} delay={30}/>
        <Check text="Casual conversation" color={C.violet} frame={frame} fps={fps} delay={42}/>
        <Check text="Sub-500ms latency first" color={C.violet} frame={frame} fps={fps} delay={54}/>
      </Card>
      <Card glow={C.cyan} style={{flex:1,padding:40,...fadeUp(frame,fps,22)}}>
        <div style={{fontFamily:mono,fontSize:27,letterSpacing:3,color:C.cyan,fontWeight:700}}>USE</div>
        <div style={{fontSize:48,fontWeight:800,color:C.text,marginTop:12,lineHeight:1.1}}>Cascade</div>
        <Check text="Bangla / mixed language" color={C.cyan} frame={frame} fps={fps} delay={66}/>
        <Check text="Strict CRM webhooks" color={C.cyan} frame={frame} fps={fps} delay={78}/>
        <Check text="Step-by-step debugging" color={C.cyan} frame={frame} fps={fps} delay={90}/>
      </Card>
    </div>
    <div style={{...fadeUp(frame,fps,115),marginTop:48,display:'flex',justifyContent:'center'}}>
      <Pill color={C.amber} style={{fontSize:34,padding:'16px 36px'}}>🔖 Save this rule</Pill>
    </div>
    <Card glow={C.rose} style={{marginTop:44,padding:'34px 40px',...fadeUp(frame,fps,135)}}>
      <div style={{fontFamily:mono,fontSize:25,letterSpacing:3,color:C.rose,fontWeight:700}}>WRONG ROUTE</div>
      <div style={{fontSize:40,color:C.text,fontWeight:600,marginTop:14,lineHeight:1.35}}>Wrong route = drift, missed webhooks and 2am debugging.</div>
    </Card>
  </AbsoluteFill>;
};

/* Scene 5 — rail centred in a narrow gutter, wider/taller cards, KPI + footer pill row */
const S5:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  const steps=[{t:'Call Audio',c:C.cyan},{t:'FastAPI Worker',c:C.violet},{t:'Soniox STT',c:C.cyan},{t:'LLM Rubric Scorer',c:C.emerald}];
  const active=Math.min(3,Math.floor(interpolate(frame,[20,130],[0,4],{extrapolateLeft:'clamp',extrapolateRight:'clamp'})));
  const py=interpolate(frame,[20,130],[396,864],{extrapolateLeft:'clamp',extrapolateRight:'clamp',easing:Easing.inOut(Easing.quad)});
  const k1=Math.round(interpolate(frame,[128,163],[0,40],{extrapolateLeft:'clamp',extrapolateRight:'clamp'}));
  const k2=Math.round(interpolate(frame,[138,173],[0,35],{extrapolateLeft:'clamp',extrapolateRight:'clamp'}));
  return <AbsoluteFill style={{padding:'60px 64px',...sceneFade(frame,210)}}>
    <Title kicker="THE SAFETY NET" title="Closed-Loop Call QA" sub="Score every call. Listen to none manually." frame={frame} fps={fps}/>
    <div style={{position:'absolute',left:85,top:396,width:3,height:468,background:'rgba(56,189,248,0.28)'}}/>
    <Packet x={75} y={py} color={C.emerald}/>
    <div style={{marginTop:44,marginLeft:44}}>
      {steps.map((n,i)=>(
        <Card key={i} glow={i===active?n.c:undefined} style={{...fadeUp(frame,fps,8+i*12),marginTop:i?24:0,padding:'36px 36px',opacity:i===active?1:0.62}}>
          <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}>
            <div style={{fontSize:42,fontWeight:700,color:C.text}}>{n.t}</div>
            {i===3 && <Pill color={C.emerald}>Score 94/100</Pill>}
          </div>
        </Card>
      ))}
    </div>
    <div style={{display:'flex',gap:28,marginTop:40,...fadeUp(frame,fps,122)}}>
      <Card glow={C.emerald} style={{flex:1,padding:'34px 36px'}}>
        <div style={{fontFamily:mono,fontSize:88,fontWeight:800,color:C.emerald}}>{k1}%+</div>
        <div style={{fontSize:34,color:C.text,fontWeight:600,marginTop:10}}>Manual Ops Cut</div>
      </Card>
      <Card glow={C.cyan} style={{flex:1,padding:'34px 36px'}}>
        <div style={{fontFamily:mono,fontSize:88,fontWeight:800,color:C.cyan}}>{k2}%</div>
        <div style={{fontSize:34,color:C.text,fontWeight:600,marginTop:10}}>Faster Lead Response</div>
      </Card>
    </div>
    <div style={{display:'flex',gap:18,marginTop:36,justifyContent:'center',...fadeUp(frame,fps,148)}}>
      <Pill color={C.violet}>FastAPI</Pill><Pill color={C.cyan}>Soniox</Pill><Pill color={C.emerald}>LLM Scoring</Pill>
    </div>
  </AbsoluteFill>;
};

/* Scene 6 — decision-rule recap mini-card fills the lower half */
const S6:React.FC = () => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig();
  return <AbsoluteFill style={{padding:'72px 64px',...sceneFade(frame,150)}}>
    <div style={fadeUp(frame,fps,0)}>
      <div style={{fontFamily:mono,fontSize:28,letterSpacing:5,color:C.cyan,fontWeight:700}}>PRODUCTION VOICE AI</div>
      <div style={{fontSize:84,fontWeight:800,letterSpacing:-2,color:C.text,marginTop:18}}>Part 1 of 4</div>
      <div style={{display:'flex',gap:14,marginTop:36}}>
        {[0,1,2,3].map(i=>(
          <div key={i} style={{flex:1,height:12,borderRadius:6,background:i===0?C.cyan:'rgba(148,163,184,0.25)',}}/>
        ))}
      </div>
    </div>
    <Card glow={C.cyan} style={{marginTop:56,...fadeUp(frame,fps,20)}}>
      <div style={{fontFamily:mono,fontSize:27,letterSpacing:4,color:C.muted}}>NEXT IN THE SERIES</div>
      <div style={{fontSize:62,fontWeight:800,color:C.text,marginTop:16,lineHeight:1.12}}>Automated Call QA</div>
      <div style={{display:'flex',gap:16,marginTop:30}}>
        <Pill color={C.violet}>FastAPI</Pill><Pill color={C.cyan}>Soniox</Pill><Pill color={C.emerald}>LLM Scoring</Pill>
      </div>
      <div style={{fontSize:34,color:C.muted,marginTop:30,lineHeight:1.4}}>How every call gets scored automatically, without manual listening.</div>
    </Card>
    <Card glow={C.amber} style={{marginTop:36,padding:'34px 40px',...fadeUp(frame,fps,42)}}>
      <div style={{fontFamily:mono,fontSize:26,letterSpacing:4,color:C.amber,fontWeight:700}}>THE DECISION RULE</div>
      <div style={{display:'flex',gap:28,marginTop:24}}>
        <div style={{flex:1}}>
          <div style={{fontSize:34,fontWeight:800,color:C.violet}}>Speech-to-Speech</div>
          <div style={{fontSize:30,color:C.text,marginTop:12,lineHeight:1.4}}>English-only calls<br/>Casual conversation<br/>Sub-500ms latency first</div>
        </div>
        <div style={{width:2,background:'rgba(148,163,184,0.22)'}}/>
        <div style={{flex:1}}>
          <div style={{fontSize:34,fontWeight:800,color:C.cyan}}>Cascade</div>
          <div style={{fontSize:30,color:C.text,marginTop:12,lineHeight:1.4}}>Bangla / mixed language<br/>Strict CRM webhooks<br/>Step-by-step debugging</div>
        </div>
      </div>
    </Card>
    <div style={{...fadeUp(frame,fps,62),marginTop:48,textAlign:'center'}}>
      <Pill color={C.amber} style={{fontSize:38,padding:'20px 44px'}}>Follow for Part 2 →</Pill>
    </div>
    <div style={{...fadeUp(frame,fps,82),marginTop:48,fontFamily:mono,fontSize:28,letterSpacing:3,color:C.muted,textAlign:'center'}}>PRODUCTION VOICE AI · BANGLA FIRST</div>
  </AbsoluteFill>;
};

export const Video:React.FC = () => {
  const frame=useCurrentFrame(); const {durationInFrames}=useVideoConfig();
  const progress=frame/durationInFrames;
  return <AbsoluteFill style={{background:C.bg,fontFamily:font,overflow:'hidden'}}>
    <div style={{position:'absolute',inset:0,background:'radial-gradient(900px 700px at 50% 18%, rgba(56,189,248,0.12), transparent 65%)'}}/>
    <div style={{position:'absolute',inset:0,backgroundImage:'radial-gradient(rgba(148,163,184,0.13) 1.6px, transparent 1.6px)',backgroundSize:'44px 44px'}}/>
    <Sequence from={0} durationInFrames={180}><S1/></Sequence>
    <Sequence from={180} durationInFrames={270}><S2/></Sequence>
    <Sequence from={450} durationInFrames={330}><S3/></Sequence>
    <Sequence from={780} durationInFrames={300}><S4/></Sequence>
    <Sequence from={1080} durationInFrames={210}><S5/></Sequence>
    <Sequence from={1290} durationInFrames={150}><S6/></Sequence>
    <div style={{position:'absolute',top:0,left:0,height:4,width:`${progress*100}%`,background:`linear-gradient(90deg, ${C.cyan}, ${C.emerald})`}}/>
  </AbsoluteFill>;
};
