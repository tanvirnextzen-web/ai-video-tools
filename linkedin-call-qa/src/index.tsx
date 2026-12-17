import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Video} from './Video';
const Root:React.FC=()=>(
 <Composition id="LinkedInCallQA" component={Video} durationInFrames={1350} fps={30} width={1080} height={1350}/>
);
registerRoot(Root);
