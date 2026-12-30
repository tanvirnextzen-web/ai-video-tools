import { describe, expect, it } from "vitest";
import { type SceneDoc, compileScene } from "../src";
import { stick } from "./fixtures";

const scene = (tracks: Record<string, unknown>) =>
  compileScene(
    {
      format: "toon-scene",
      version: 1,
      width: 800,
      height: 400,
      fps: 24,
      duration: 3,
      background: "#bde6f5",
      characters: { stick: "stick" },
      actors: [{ id: "a", character: "stick", x: 100, y: 350 }],
      tracks,
      script: [{ at: 0, actor: "a", action: "walkTo", x: 700, duration: 2 }],
    } as unknown as SceneDoc,
    { characters: { stick } },
  );

describe("a walk into the depth (scale keyed over the walk)", () => {
  it("steps by the size it has at each moment: the clip runs faster where it is smaller", () => {
    const sc = scene({ "actors.a.scale": [[0, 1], [2, 0.5]] });
    const walk = sc.actors[0].clips.find((c) => c.clip === "walk")!;
    expect(walk.times).toBeDefined();
    const v = walk.times!.v, n = v.length;
    const early = v[Math.floor(n * 0.45)] - v[Math.floor(n * 0.4)];
    const late = v[Math.floor(n * 0.65)] - v[Math.floor(n * 0.6)];
    expect(late).toBeGreaterThan(early * 1.15);
  });

  it("a walk at one size keeps its even clip time", () => {
    const sc = scene({});
    expect(sc.actors[0].clips.find((c) => c.clip === "walk")!.times).toBeUndefined();
  });
});
