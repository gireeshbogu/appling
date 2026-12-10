import Foundation

/// Where __NAME__'s backend lives. Made by Appling (/appling:stack).
///
/// - UI tests: Appling starts local copies of the backend and passes their addresses in as
///   APPLING_* settings, which the UI test hands to the app (see `launchEnvironment`).
/// - Debug builds: the local copies on this Mac (`supabase start`, `npm run dev` in server/).
/// - Release builds: the deployed backend. Fill in the addresses below when you deploy.
///
/// Secret keys never go in the app. The Supabase "anon" key is fine here: row level
/// security in the database decides what each person can see.
enum Backend {
    private static let env = ProcessInfo.processInfo.environment

    #if DEBUG
    private static let isDebug = true
    #else
    private static let isDebug = false
    #endif

    /// Supabase: the database, sign-in and file storage.
    static var supabaseURL: URL {
        address("APPLING_SUPABASE_URL", local: "http://127.0.0.1:54321", deployed: "https://YOUR-PROJECT.supabase.co")
    }

    /// Supabase's public key. Locally, Appling passes it in; for Xcode runs, set
    /// APPLING_SUPABASE_ANON_KEY in Product > Scheme > Edit Scheme > Run > Arguments.
    static var supabaseAnonKey: String {
        env["APPLING_SUPABASE_ANON_KEY"] ?? (isDebug ? "" : "YOUR-ANON-KEY")
    }

    /// The app's own server, a Cloudflare Worker (server/ in this project).
    static var serverURL: URL {
        address("APPLING_WORKER_URL", local: "http://127.0.0.1:8787", deployed: "https://__SLUG__-api.YOUR-SUBDOMAIN.workers.dev")
    }

    /// True when the app is talking to local copies, for example to show a small "local" badge.
    static var isLocal: Bool { supabaseURL.host == "127.0.0.1" || serverURL.host == "127.0.0.1" }

    private static func address(_ key: String, local: String, deployed: String) -> URL {
        if let value = env[key], let url = URL(string: value) { return url }
        return URL(string: isDebug ? local : deployed)!
    }
}

extension Backend {
    /// Calls the app's server and decodes the JSON answer, e.g.
    /// `let health: Health = try await Backend.server("health")`.
    static func server<T: Decodable>(_ path: String, method: String = "GET", body: Encodable? = nil,
                                     accessToken: String? = nil) async throws -> T {
        var request = URLRequest(url: serverURL.appending(path: path))
        request.httpMethod = method
        if let body {
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
            request.httpBody = try JSONEncoder().encode(body)
        }
        if let accessToken {
            request.setValue("Bearer \(accessToken)", forHTTPHeaderField: "Authorization")
        }
        let (data, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw URLError(.badServerResponse)
        }
        return try JSONDecoder().decode(T.self, from: data)
    }

    struct Health: Decodable { let ok: Bool }
}
