import Foundation

/// Wraps any `HubClient` and logs every call and its answer as `hub` events:
/// one `call` before, then one `result` or one `error` after.
///
/// `advance(seconds:)` is not logged: it is the mock hub's clock, called every
/// second while water runs, and would hide the events that matter.
public struct LoggingHubClient: HubClient {
    public let base: HubClient
    public let log: EventLog

    public init(_ base: HubClient, log: EventLog) {
        self.base = base
        self.log = log
    }

    public func garden() async throws -> Garden {
        try await logged("garden") { try await base.garden() }
    }

    public func history() async throws -> History {
        try await logged("history") { try await base.history() }
    }

    public func water(zone: Int, litres: Double) async throws -> Garden {
        try await logged("water", ["zone": "\(zone)", "litres": LoggingHubClient.number(litres)]) {
            try await base.water(zone: zone, litres: litres)
        }
    }

    public func stopAll() async throws -> Garden {
        try await logged("stopAll") { try await base.stopAll() }
    }

    public func setMode(_ mode: GardenMode) async throws -> Garden {
        var fields = ["mode": mode.title.lowercased()]
        if case .pause(let days) = mode { fields["days"] = "\(days)" }
        return try await logged("setMode", fields) { try await base.setMode(mode) }
    }

    public func advance(seconds: Double) async -> Garden {
        await base.advance(seconds: seconds)
    }

    private func logged<T>(_ name: String, _ fields: [String: String] = [:],
                           _ call: () async throws -> T) async throws -> T {
        log.record(.hub, .call, name, fields: fields)
        let start = Date()
        do {
            let answer = try await call()
            var done = fields
            done["ms"] = "\(Int(Date().timeIntervalSince(start) * 1000))"
            done["outcome"] = "ok"
            log.record(.hub, .result, name, fields: done)
            return answer
        } catch {
            var failed = fields
            failed["ms"] = "\(Int(Date().timeIntervalSince(start) * 1000))"
            switch error {
            case HubError.refused(let reason):
                failed["outcome"] = "refused"
                failed["reason"] = reason
                log.record(.hub, .error, name, level: .warning, fields: failed)
            default:
                failed["outcome"] = "failed"
                failed["reason"] = String(describing: error)
                log.record(.hub, .error, name, fields: failed)
            }
            throw error
        }
    }

    /// `24` rather than `24.0`, so fields stay short and stable.
    static func number(_ value: Double) -> String {
        value == value.rounded() ? String(Int(value)) : String(value)
    }
}
