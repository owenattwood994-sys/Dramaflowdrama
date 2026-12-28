/**
 * Video provider contract. Implement this interface for the chosen vendor
 * (for example a hosted text-to-video or image-to-video API).
 * Never expose provider keys to the browser.
 */
export type RenderSceneInput = {
  prompt: string;
  durationSeconds: number;
  aspectRatio: "9:16";
  referenceImageUrls?: string[];
};
export type RenderJob = { providerJobId: string; status: "queued" | "processing" | "completed" | "failed"; videoUrl?: string };

export interface VideoProvider {
  submitScene(input: RenderSceneInput): Promise<RenderJob>;
  getSceneStatus(providerJobId: string): Promise<RenderJob>;
}

/** Safe local stub: returns a queued job without pretending to render video. */
export class MockVideoProvider implements VideoProvider {
  async submitScene(): Promise<RenderJob> {
    return { providerJobId: `mock_${crypto.randomUUID()}`, status: "queued" };
  }
  async getSceneStatus(providerJobId: string): Promise<RenderJob> {
    return { providerJobId, status: "processing" };
  }
}
export function getVideoProvider(): VideoProvider {
  // Replace with a real provider adapter after choosing a vendor and reviewing
  // supported durations, aspect ratios, reference-image support and pricing.
  return new MockVideoProvider();
}