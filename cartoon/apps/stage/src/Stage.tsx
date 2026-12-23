/**
 * The hybrid stage: a painted background on a three.js quad with depth parallax and depth of
 * field, a cut-out character's pre-rendered frames on top, a contact shadow, shots with slow
 * camera moves, and a light grade. Coordinates are background pixels (y down).
 *
 * Parallax and the camera grammar follow saymi313/cartoon-story-reel (MIT): every shot moves a
 * little; far things move less than near ones.
 */
import { ThreeCanvas } from "@remotion/three";
import { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import * as THREE from "three";

export type Shot = { from: number; to: number; a: [number, number, number]; b: [number, number, number] };
export type StageSpec = {
  width: number; height: number; fps: number; frames: number;
  background: string; depth: string;
  character: { frames: string; pad: number; canvas: [number, number]; feetInCanvas: [number, number]; feetInWorld: [number, number]; scale: number; depth: number };
  shadow: { width: number; height: number; opacity: number };
  parallax: { pan: number; zoom: number };
  dof: { maxBlurPx: number; perShot: number[] };
  grade: { saturate: number; contrast: number; warm: number; vignette: number };
  shots: Shot[];
};

const BG_W = 1920;
const BG_H = 1080;
const ease = (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, t)));

export function cameraAt(shots: Shot[], frame: number) {
  const i = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
  const s = shots[i === -1 ? shots.length - 1 : i];
  const t = ease((frame - s.from) / Math.max(1, s.to - s.from - 1));
  const lerp = (k: number) => s.a[k] + (s.b[k] - s.a[k]) * t;
  return { index: i, x: lerp(0), y: lerp(1), zoom: lerp(2), ref: s.a };
}

const VERT = /* glsl */ `
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const FRAG = /* glsl */ `
precision highp float;
varying vec2 vUv;
uniform sampler2D bg;
uniform sampler2D depthMap;
uniform vec2 cam;      // camera centre, background px
uniform vec2 camRef;   // the shot's first camera centre
uniform float zoom;
uniform float zoomRef;
uniform float dK;      // the character's depth: no parallax, sharp
uniform float pan;
uniform float pz;
uniform float blurPx;  // DOF radius on screen at the far end, px
uniform float pxPerWorld;
const vec2 SIZE = vec2(${BG_W}.0, ${BG_H}.0);

vec2 tuv(vec2 p) { vec2 u = clamp(p / SIZE, vec2(0.0), vec2(1.0)); return vec2(u.x, 1.0 - u.y); }

void main() {
  vec2 s = vec2(vUv.x, 1.0 - vUv.y);
  vec2 p = cam + (s - 0.5) * SIZE / zoom;
  float d = texture2D(depthMap, tuv(p)).r;
  float rel = dK - d;                                   // > 0: behind the character
  vec2 q = p + (cam - camRef) * rel * pan;              // far things follow the camera
  q = cam + (q - cam) * pow(zoom / zoomRef, rel * pz);  // and grow less on a push-in
  d = texture2D(depthMap, tuv(q)).r;
  float r = blurPx * clamp(abs(dK - d) / 0.6, 0.0, 1.0) / pxPerWorld;
  vec4 c = texture2D(bg, tuv(q)) * 0.2;
  float w = 0.2;
  // 12-tap disc
  vec2 taps[12];
  taps[0] = vec2(1.0, 0.0); taps[1] = vec2(0.5, 0.866); taps[2] = vec2(-0.5, 0.866);
  taps[3] = vec2(-1.0, 0.0); taps[4] = vec2(-0.5, -0.866); taps[5] = vec2(0.5, -0.866);
  taps[6] = vec2(0.0, 0.5); taps[7] = vec2(0.433, -0.25); taps[8] = vec2(-0.433, -0.25);
  taps[9] = vec2(0.0, -0.5); taps[10] = vec2(0.433, 0.25); taps[11] = vec2(-0.433, 0.25);
  for (int i = 0; i < 12; i++) {
    float k = i < 6 ? 0.075 : 0.058;
    c += texture2D(bg, tuv(q + taps[i] * r)) * k;
    w += k;
  }
  gl_FragColor = vec4(c.rgb / w, 1.0);
}`;

function useTextures(urls: string[]) {
  const [tex, setTex] = useState<THREE.Texture[] | null>(null);
  const [handle] = useState(() => delayRender("stage textures"));
  useEffect(() => {
    const loader = new THREE.TextureLoader();
    Promise.all(urls.map((u) => loader.loadAsync(u))).then((ts) => {
      for (const t of ts) {
        t.colorSpace = THREE.NoColorSpace; // pass pixels through untouched
        t.minFilter = THREE.LinearMipMapLinearFilter;
        t.anisotropy = 4;
        t.needsUpdate = true;
      }
      setTex(ts);
      continueRender(handle);
    });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  return tex;
}

const Background = ({ spec, frame, tex }: { spec: StageSpec; frame: number; tex: THREE.Texture[] }) => {
  const cam = cameraAt(spec.shots, frame);
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG,
        uniforms: {
          bg: { value: null }, depthMap: { value: null },
          cam: { value: new THREE.Vector2() }, camRef: { value: new THREE.Vector2() },
          zoom: { value: 1 }, zoomRef: { value: 1 }, dK: { value: spec.character.depth },
          pan: { value: spec.parallax.pan }, pz: { value: spec.parallax.zoom },
          blurPx: { value: 0 }, pxPerWorld: { value: 1 },
        },
        depthTest: false,
        depthWrite: false,
      }),
    [spec],
  );
  const u = material.uniforms;
  u.bg.value = tex[0];
  u.depthMap.value = tex[1];
  u.cam.value.set(cam.x, cam.y);
  u.camRef.value.set(cam.ref[0], cam.ref[1]);
  u.zoom.value = cam.zoom;
  u.zoomRef.value = cam.ref[2];
  u.blurPx.value = spec.dof.maxBlurPx * (spec.dof.perShot[cam.index] ?? 1);
  u.pxPerWorld.value = (cam.zoom * spec.width) / BG_W;
  return (
    <mesh frustumCulled={false} material={material}>
      <planeGeometry args={[2, 2]} />
    </mesh>
  );
};

export const Stage = ({ spec }: { spec: StageSpec }) => {
  const frame = useCurrentFrame();
  // textures load before the canvas mounts: Remotion's ThreeCanvas draws only when the frame
  // changes, so a texture arriving after mount would leave the first frame black
  const tex = useTextures([staticFile(spec.background), staticFile(spec.depth)]);
  const cam = cameraAt(spec.shots, frame);
  const k = (cam.zoom * spec.width) / BG_W; // screen px per background px
  const toScreen = (x: number, y: number) => [(x - cam.x) * k + spec.width / 2, (y - cam.y) * k + spec.height / 2];
  const ch = spec.character;
  const [fx, fy] = toScreen(ch.feetInWorld[0], ch.feetInWorld[1]);
  const left = fx - ch.feetInCanvas[0] * ch.scale * k;
  const top = fy - ch.feetInCanvas[1] * ch.scale * k;
  const n = String(frame).padStart(ch.pad, "0");
  const sh = spec.shadow;
  const g = spec.grade;
  return (
    <AbsoluteFill style={{ filter: `saturate(${g.saturate}) contrast(${g.contrast})`, backgroundColor: "black" }}>
      {tex && (
        <ThreeCanvas width={spec.width} height={spec.height} flat linear orthographic camera={{ position: [0, 0, 1] }}>
          <Background spec={spec} frame={frame} tex={tex} />
        </ThreeCanvas>
      )}
      <div
        style={{
          position: "absolute",
          left: fx - (sh.width * k) / 2,
          top: fy - (sh.height * k) / 2,
          width: sh.width * k,
          height: sh.height * k,
          background: `radial-gradient(closest-side, rgba(40,24,10,${sh.opacity}) 0%, rgba(40,24,10,${sh.opacity * 0.55}) 55%, rgba(40,24,10,0) 100%)`,
        }}
      />
      <Img
        src={staticFile(ch.frames.replace("{n}", n))}
        style={{ position: "absolute", left, top, width: ch.canvas[0] * ch.scale * k, height: ch.canvas[1] * ch.scale * k }}
      />
      <AbsoluteFill style={{ backgroundColor: `rgba(255,190,110,${g.warm})`, mixBlendMode: "soft-light" }} />
      <AbsoluteFill
        style={{ background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 58%, rgba(0,0,0,${g.vignette}) 100%)` }}
      />
    </AbsoluteFill>
  );
};
