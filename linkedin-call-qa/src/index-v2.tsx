import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {VideoV2} from './VideoV2';
const Root:React.FC=()=>(
 <Composition id="LinkedInCallQAv2" component={VideoV2} durationInFrames={1350} fps={30} width={1080} height={1350}/>
);
registerRoot(Root);
