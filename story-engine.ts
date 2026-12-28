import { z } from "zod";
import type { CreateDramaInput, DramaPlan } from "./types";

const inputSchema = z.object({
  idea: z.string().trim().min(12).max(3000),
  visualStyle: z.enum(["Realistic cinematic", "3D animation", "Anime", "Dark fantasy"]),
  durationSeconds: z.union([z.literal(30), z.literal(60), z.literal(90)]),
  voiceStyle: z.enum(["Dramatic narrator", "Deep male voice", "Female narrator", "Character dialogue", "No voiceover"])
});

/**
 * Provider seam: replace this deterministic starter with your selected LLM.
 * Keep the response schema stable so the UI and render pipeline do not depend
 * on a particular model vendor.
 */
export async function createDramaPlan(raw: unknown): Promise<DramaPlan> {
  const input: CreateDramaInput = inputSchema.parse(raw);
  const count = input.durationSeconds === 30 ? 3 : input.durationSeconds === 60 ? 5 : 7;
  const sceneTitles = ["The impossible discovery", "A threat emerges", "The first test", "Power has a price", "The truth revealed", "The enemy awakens", "A dangerous promise"];
  const beats = [
    "Open on a striking visual that immediately raises a question.",
    "Reveal the central conflict and establish what the protagonist could lose.",
    "Force the protagonist to make a bold choice under pressure.",
    "Show a surprising consequence that changes the stakes.",
    "Deliver a memorable payoff, then leave one unanswered question."
  ];
  const scenes = Array.from({ length: count }, (_, i) => ({
    index: i + 1,
    title: sceneTitles[i] ?? `Escalation ${i + 1}`,
    durationSeconds: Math.floor(input.durationSeconds / count) + (i < input.durationSeconds % count ? 1 : 0),
    narration: input.voiceStyle === "No voiceover" ? "" : beats[i % beats.length],
    visualPrompt: `${input.visualStyle} vertical 9:16 cinematic shot. Story context: ${input.idea}. Scene beat: ${beats[i % beats.length]} Maintain exact character identity, costume, proportions and visual continuity. Strong composition, expressive movement, coherent lighting, no text, no logos.`,
    soundDesign: i === 0 ? "Immediate cinematic impact, low tension drone" : "Layered ambience, restrained cinematic percussion, clear dialogue space"
  }));
  return {
    title: "Untitled drama",
    logline: input.idea,
    hook: "A single impossible moment changes everything.",
    characters: [{ name: "Main character", description: "Define a memorable silhouette, face, costume and distinguishing features from the story.", continuityNotes: "Reuse the same approved reference image and description in every scene. Only change appearance when the plot explicitly calls for it." }],
    scenes,
    cliffhanger: "End on a visual reveal that creates a clear question for the next episode."
  };
}