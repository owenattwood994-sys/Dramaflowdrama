export type VisualStyle = "Realistic cinematic" | "3D animation" | "Anime" | "Dark fantasy";
export type Duration = 30 | 60 | 90;
export type VoiceStyle = "Dramatic narrator" | "Deep male voice" | "Female narrator" | "Character dialogue" | "No voiceover";
export type CreateDramaInput = {
  idea: string;
  visualStyle: VisualStyle;
  durationSeconds: Duration;
  voiceStyle: VoiceStyle;
};
export type ScenePlan = {
  index: number;
  title: string;
  durationSeconds: number;
  narration: string;
  visualPrompt: string;
  soundDesign: string;
};
export type DramaPlan = {
  title: string;
  logline: string;
  hook: string;
  characters: { name: string; description: string; continuityNotes: string }[];
  scenes: ScenePlan[];
  cliffhanger: string;
};