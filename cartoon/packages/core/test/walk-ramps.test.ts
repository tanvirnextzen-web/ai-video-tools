import { describe, expect, it } from "vitest";
import { type CompiledScene, type SceneDoc, compileScene, evaluateScene } from "../src";
import { stick } from "./fixtures";

const FPS = 24;
const compile = (walk: Record<string, unknown>): CompiledScene =>
  compileScene(
    {
      format: "toon-scene",
      version: 1,
      width: 800,
      height: 400,
      fps: FPS,
      duration: 3,
      background: "#bde6f5",
      characters: { stick: "stick" },
      actors: [{ id: "a", character: "stick", x: 100, y: 350 }],
      script: [{ at: 0, actor: "a", action: "walkTo", x: 700, duration: 2, ...walk }],
    } as unknown as SceneDoc,
    { characters: { stick } },
  );
const x = (sc: CompiledScene, t: number) =>
  (evaluateScene(sc, t).nodes.find((n) => n.key === "actor-a") as unknown as { transform: number[] }).transform[4];

describe("walkTo ramps (rampIn / rampOut)", () => {
  it("by default speeds up from rest and slows to a stop", () => {
    const sc = compile({});
    // in the ramps it covers less ground than at a steady pace
    expect(x(sc, 0.1) - 100).toBeLessThan((600 * 0.1) / 2);
    expect(700 - x(sc, 1.9)).toBeLessThan((600 * 0.1) / 2);
  });

  it("rampIn 0 / rampOut 0: already moving at the start, still moving at the end (a walk across a cut)", () => {
    const sc = compile({ rampIn: 0, rampOut: 0 });
    for (const t of [0.1, 0.5, 1, 1.5, 1.9]) expect(x(sc, t)).toBeCloseTo(100 + 300 * t, 0);
    const walk = sc.actors[0].clips.find((c) => c.clip === "walk")!;
    expect([walk.fadeIn, walk.fadeOut]).toEqual([0, 0]);
  });

  it("one end only: a ramp at the start, none at the end", () => {
    const sc = compile({ rampOut: 0 });
    const walk = sc.actors[0].clips.find((c) => c.clip === "walk")!;
    expect(walk.fadeIn).toBeGreaterThan(0);
    expect(walk.fadeOut).toBe(0);
    // at speed by the end: the last tenth of a second covers a full tenth's ground
    const v = 600 / (2 - 0.3 / 2);
    expect(x(sc, 2) - x(sc, 1.9)).toBeCloseTo(v * 0.1, 0);
  });
});
