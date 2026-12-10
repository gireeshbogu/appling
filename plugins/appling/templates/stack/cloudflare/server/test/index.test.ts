import { SELF } from "cloudflare:test";
import { describe, expect, it } from "vitest";

describe("__NAME__ server", () => {
  it("says it is up on /health", async () => {
    const res = await SELF.fetch("http://example.com/health");
    expect(res.status).toBe(200);
    expect(await res.json()).toEqual({ ok: true, app: "__NAME__" });
  });

  it("answers 404 for unknown paths", async () => {
    const res = await SELF.fetch("http://example.com/nope");
    expect(res.status).toBe(404);
  });
});
