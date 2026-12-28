import { NextResponse } from "next/server";
import { getVideoProvider } from "@/lib/video-provider";

/**
 * Starter endpoint demonstrating the provider boundary.
 * Production version must authenticate the user, enforce credit limits,
 * persist the job, and dispatch a queue worker before returning.
 */
export async function POST(request: Request) {
  try {
    const body = await request.json();
    if (typeof body.prompt !== "string" || body.prompt.length < 10) {
      return NextResponse.json({ error: "A scene prompt is required." }, { status: 400 });
    }
    const provider = getVideoProvider();
    const job = await provider.submitScene({
      prompt: body.prompt,
      durationSeconds: Number(body.durationSeconds) || 6,
      aspectRatio: "9:16"
    });
    return NextResponse.json({ job, note: "Mock provider selected. Connect a real video provider to render footage." }, { status: 202 });
  } catch {
    return NextResponse.json({ error: "Could not start render." }, { status: 500 });
  }
}