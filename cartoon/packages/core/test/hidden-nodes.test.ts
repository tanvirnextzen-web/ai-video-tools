import { describe, expect, it } from "vitest";
import { nodeToString } from "../src/render";

describe("fully transparent nodes", () => {
  it("are left out of the SVG (a hidden actor's images are not decoded every frame)", () => {
    const img = { kind: "markup" as const, key: "a", markup: "<image href='data:image/png;base64,AAAA'/>" };
    expect(nodeToString({ kind: "group", key: "g", opacity: 0, children: [img] })).toBe("");
    expect(nodeToString({ ...img, opacity: 0 })).toBe("");
    expect(nodeToString({ kind: "path", key: "p", d: "M0 0L1 1", opacity: 0, attrs: {} })).toBe("");
  });
  it("keep everything that shows", () => {
    const img = { kind: "markup" as const, key: "a", markup: "<rect/>" };
    expect(nodeToString({ kind: "group", key: "g", opacity: 0.01, children: [img] })).toContain("<rect/>");
    expect(nodeToString({ kind: "group", key: "g", children: [img] })).toContain("<rect/>");
  });
});
