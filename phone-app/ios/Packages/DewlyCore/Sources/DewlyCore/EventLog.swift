import Foundation
#if canImport(os)
import os
#endif

/// Where in the app an event comes from. One value per screen or part, so
/// tests can count the events of one module.
public enum EventModule: String, Codable, Sendable, CaseIterable {
    case app, garden, zone, waterNow, modes, runningBar, urgent, soil, history, settings, designCheck, store, hub
}

/// What happened.
/// - `launch`: the app started.
/// - `screen`: a screen appeared.
/// - `tap`: the person used a control.
/// - `call`: the app asked the hub for something.
/// - `result`: the hub answered.
/// - `error`: something failed or was refused.
public enum EventKind: String, Codable, Sendable, CaseIterable {
    case launch, screen, tap, call, result, error
}

public enum EventLevel: String, Codable, Sendable {
    case debug, info, warning, error
}

/// One line of the event log. Encoded as one JSON object per line (JSON Lines).
///
/// `{"fields":{"zone":"1"},"kind":"tap","level":"info","module":"zone","name":"water-now","seq":7,"ts":"2026-12-29T15:20:01.123Z","v":1}`
public struct AppEvent: Codable, Sendable, Equatable {
    /// Schema version of this line. Raise it when a field changes meaning.
    public var v: Int = AppEvent.schemaVersion
    /// 1, 2, 3, … from app start, so the order survives equal time stamps.
    public var seq: Int
    public var ts: Date
    public var level: EventLevel
    public var module: EventModule
    public var kind: EventKind
    /// Short and stable: an accessibility identifier, a screen name or a hub call.
    public var name: String
    /// Small string values only: ids, numbers, outcomes. Never personal data.
    public var fields: [String: String]

    public static let schemaVersion = 1

    /// `module.kind.name`, the key that tests count.
    public var key: String { EventLog.key(module, kind, name) }
}

/// Receives each event after it is recorded.
public protocol EventSink: Sendable {
    func write(_ event: AppEvent, line: String)
}

/// The app's event log: it numbers events, counts them per key, keeps the
/// latest in memory and passes each one to its sinks.
///
/// Thread-safe, and synchronous on purpose, so a button action can log
/// without `await`.
public final class EventLog: @unchecked Sendable {
    private let lock = NSLock()
    private var seq = 0
    private var countByKey: [String: Int] = [:]
    private var latest: [AppEvent] = []
    private let capacity: Int
    private let sinks: [EventSink]
    private let now: @Sendable () -> Date
    private var observers: [@Sendable (AppEvent) -> Void] = []

    /// - Parameters:
    ///   - capacity: events kept in memory for `recent()`; older ones are dropped.
    ///   - sinks: where each line also goes, for example a file.
    public init(capacity: Int = 500, sinks: [EventSink] = [], now: @escaping @Sendable () -> Date = { Date() }) {
        self.capacity = max(1, capacity)
        self.sinks = sinks
        self.now = now
    }

    /// Called after every event, on the thread that recorded it.
    public func observe(_ observer: @escaping @Sendable (AppEvent) -> Void) {
        lock.lock(); observers.append(observer); lock.unlock()
    }

    @discardableResult
    public func record(_ module: EventModule, _ kind: EventKind, _ name: String,
                       level: EventLevel? = nil, fields: [String: String] = [:]) -> AppEvent {
        lock.lock()
        seq += 1
        let event = AppEvent(seq: seq, ts: now(), level: level ?? (kind == .error ? .error : .info),
                             module: module, kind: kind, name: name, fields: fields)
        countByKey[event.key, default: 0] += 1
        latest.append(event)
        if latest.count > capacity { latest.removeFirst(latest.count - capacity) }
        let observers = self.observers
        lock.unlock()

        let line = EventLog.encode(event)
        for sink in sinks { sink.write(event, line: line) }
        for observer in observers { observer(event) }
        return event
    }

    // MARK: Shortcuts for screens

    public func screen(_ module: EventModule, _ name: String, fields: [String: String] = [:]) {
        record(module, .screen, name, fields: fields)
    }

    public func tap(_ module: EventModule, _ name: String, fields: [String: String] = [:]) {
        record(module, .tap, name, fields: fields)
    }

    // MARK: Reading

    /// How often `module.kind.name` was recorded; with `name` nil, all names of that module and kind.
    public func count(_ module: EventModule, _ kind: EventKind, _ name: String? = nil) -> Int {
        lock.lock(); defer { lock.unlock() }
        if let name { return countByKey[EventLog.key(module, kind, name)] ?? 0 }
        let prefix = "\(module.rawValue).\(kind.rawValue)."
        return countByKey.filter { $0.key.hasPrefix(prefix) }.values.reduce(0, +)
    }

    /// Every key with its count, since app start.
    public func counts() -> [String: Int] {
        lock.lock(); defer { lock.unlock() }
        return countByKey
    }

    /// The latest events, oldest first.
    public func recent() -> [AppEvent] {
        lock.lock(); defer { lock.unlock() }
        return latest
    }

    // MARK: JSON

    public static func key(_ module: EventModule, _ kind: EventKind, _ name: String) -> String {
        "\(module.rawValue).\(kind.rawValue).\(name)"
    }

    /// One line of JSON, keys sorted, time in UTC with milliseconds.
    public static func encode(_ event: AppEvent) -> String {
        guard let data = try? encoder.encode(event), let line = String(data: data, encoding: .utf8) else {
            return #"{"error":"encode","v":1}"#
        }
        return line
    }

    public static func decode(line: String) throws -> AppEvent {
        try decoder.decode(AppEvent.self, from: Data(line.utf8))
    }

    /// The counts as one line of JSON, keys sorted. UI tests read this.
    public static func encode(counts: [String: Int]) -> String {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        guard let data = try? encoder.encode(counts) else { return "{}" }
        return String(decoding: data, as: UTF8.self)
    }

    private static let encoder: JSONEncoder = {
        let e = JSONEncoder()
        e.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
        e.dateEncodingStrategy = .custom { date, encoder in
            var c = encoder.singleValueContainer()
            try c.encode(timestamp.string(from: date))
        }
        return e
    }()

    private static let decoder: JSONDecoder = {
        let d = JSONDecoder()
        d.dateDecodingStrategy = .custom { decoder in
            let c = try decoder.singleValueContainer()
            let s = try c.decode(String.self)
            guard let date = timestamp.date(from: s) else {
                throw DecodingError.dataCorruptedError(in: c, debugDescription: "Bad time stamp: \(s)")
            }
            return date
        }
        return d
    }()

    nonisolated(unsafe) private static let timestamp: ISO8601DateFormatter = {
        let f = ISO8601DateFormatter()
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        f.timeZone = TimeZone(identifier: "UTC")
        return f
    }()
}

/// Writes JSON Lines to a file, and starts a new file when it is full.
/// `events.jsonl` is the newest; `events.1.jsonl` … `events.<keep>.jsonl` are older.
public final class JSONLinesFileSink: EventSink, @unchecked Sendable {
    public let url: URL
    private let maxBytes: Int
    private let keep: Int
    private let lock = NSLock()

    /// - Parameters:
    ///   - maxBytes: size at which the file is rotated.
    ///   - keep: older files kept after rotation.
    public init(url: URL, maxBytes: Int = 512 * 1024, keep: Int = 2) {
        self.url = url
        self.maxBytes = maxBytes
        self.keep = max(0, keep)
        try? FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
    }

    public func write(_ event: AppEvent, line: String) {
        lock.lock(); defer { lock.unlock() }
        let data = Data((line + "\n").utf8)
        let fm = FileManager.default
        if let size = (try? fm.attributesOfItem(atPath: url.path)[.size] as? NSNumber)?.intValue,
           size + data.count > maxBytes {
            rotate()
        }
        if !fm.fileExists(atPath: url.path) {
            fm.createFile(atPath: url.path, contents: nil)
        }
        guard let handle = try? FileHandle(forWritingTo: url) else { return }
        defer { try? handle.close() }
        _ = try? handle.seekToEnd()
        try? handle.write(contentsOf: data)
    }

    /// All files, oldest first.
    public func files() -> [URL] {
        ((1...max(1, keep)).reversed().map(rotated) + [url]).filter { FileManager.default.fileExists(atPath: $0.path) }
    }

    private func rotated(_ n: Int) -> URL {
        url.deletingPathExtension().appendingPathExtension("\(n)").appendingPathExtension(url.pathExtension)
    }

    private func rotate() {
        let fm = FileManager.default
        guard keep > 0 else { try? fm.removeItem(at: url); return }
        try? fm.removeItem(at: rotated(keep))
        for n in stride(from: keep - 1, through: 1, by: -1) where fm.fileExists(atPath: rotated(n).path) {
            try? fm.moveItem(at: rotated(n), to: rotated(n + 1))
        }
        try? fm.moveItem(at: url, to: rotated(1))
    }
}

#if canImport(os)
/// Passes each line to the unified log, so Xcode's console and Console.app show it.
public struct OSLogSink: EventSink {
    private let subsystem: String

    public init(subsystem: String) { self.subsystem = subsystem }

    public func write(_ event: AppEvent, line: String) {
        let logger = Logger(subsystem: subsystem, category: event.module.rawValue)
        switch event.level {
        case .debug: logger.debug("\(line, privacy: .public)")
        case .info: logger.info("\(line, privacy: .public)")
        case .warning: logger.warning("\(line, privacy: .public)")
        case .error: logger.error("\(line, privacy: .public)")
        }
    }
}
#endif
