import { Composition } from "remotion";
import karim from "../../../demo-arif-puchu/hybrid-karim/stage.json";
import motion from "../../../demo-arif-puchu/hybrid-karim/public/motion.json";
import { type Motion, Stage, type StageSpec } from "./Stage";

const spec = karim as unknown as StageSpec;

export const RemotionRoot = () => (
  <Composition
    id="KarimHybrid"
    component={Stage}
    durationInFrames={spec.frames}
    fps={spec.fps}
    width={spec.width}
    height={spec.height}
    defaultProps={{ spec, motion: motion as Motion }}
  />
);
