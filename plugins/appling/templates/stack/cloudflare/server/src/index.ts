// __NAME__'s server. Each route is small and has a test in test/.
// Keep secret keys here, on the server, never in the iPhone app.

export interface Env {
  APP_NAME: string;
}

const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json" },
  });

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    // The app and Appling's checks call this to see that the server is up.
    if (url.pathname === "/health" && request.method === "GET") {
      return json({ ok: true, app: env.APP_NAME });
    }

    return json({ error: "not found" }, 404);
  },
};
