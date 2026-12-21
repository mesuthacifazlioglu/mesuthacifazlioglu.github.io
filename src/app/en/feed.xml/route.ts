import { rss } from "../../../lib/rss.ts";

export const dynamic = "force-static";

export function GET() {
  return rss("en");
}
