import { Config } from "@remotion/cli/config";

// Cartoon lines and flat colours: PNG frames, near-lossless x264 (as apps/video).
Config.setVideoImageFormat("png");
Config.setCrf(14);
Config.setX264Preset("slow");
Config.setOverwriteOutput(true);
// WebGL in the headless browser: ANGLE works on this PC's integrated GPU (Windows).
Config.setChromiumOpenGlRenderer("angle");
// The stage's assets (background, depth map, character frames) live with the demo that uses them.
Config.setPublicDir(process.env.STAGE_PUBLIC ?? "../../demo-arif-puchu/hybrid-karim/public");
