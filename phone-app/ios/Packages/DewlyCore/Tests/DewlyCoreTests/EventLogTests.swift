import XCTest
@testable import DewlyCore

final class EventLogTests: XCTestCase {
    let now = Date(timeIntervalSince1970: 1_800_000_000.125)

    func testOneEventIsOneLineOfJSONWithEveryField() throws {
        let log = EventLog(now: { [now] in now })
        let event = log.record(.zone, .tap, "water-now", fields: ["zone": "1"])
        let line = EventLog.encode(event)

        XCTAssertFalse(line.contains("\n"))
        let object = try XCTUnwrap(JSONSerialization.jsonObject(with: Data(line.utf8)) as? [String: Any])
        XCTAssertEqual(Set(object.keys), ["v", "seq", "ts", "level", "module", "kind", "name", "fields"])
        XCTAssertEqual(object["v"] as? Int, 1)
        XCTAssertEqual(object["seq"] as? Int, 1)
        XCTAssertEqual(object["ts"] as? String, "2027-01-15T08:00:00.125Z")
        XCTAssertEqual(object["level"] as? String, "info")
        XCTAssertEqual(object["module"] as? String, "zone")
        XCTAssertEqual(object["kind"] as? String, "tap")
        XCTAssertEqual(object["name"] as? String, "water-now")
        XCTAssertEqual(object["fields"] as? [String: String], ["zone": "1"])
    }

    func testLinesDecodeBackToTheSameEvent() throws {
        let log = EventLog(now: { [now] in now })
        let event = log.record(.hub, .error, "water", fields: ["outcome": "refused"])
        XCTAssertEqual(try EventLog.decode(line: EventLog.encode(event)), event)
    }

    func testErrorsDefaultToLevelError() {
        let log = EventLog()
        XCTAssertEqual(log.record(.hub, .error, "garden").level, .error)
        XCTAssertEqual(log.record(.hub, .error, "water", level: .warning).level, .warning)
        XCTAssertEqual(log.record(.app, .launch, "start").level, .info)
    }

    func testCountsPerKeyAndPerModule() {
        let log = EventLog()
        log.tap(.zone, "water-now")
        log.tap(.zone, "water-now")
        log.tap(.zone, "back")
        log.screen(.zone, "zone")

        XCTAssertEqual(log.count(.zone, .tap, "water-now"), 2)
        XCTAssertEqual(log.count(.zone, .tap), 3)
        XCTAssertEqual(log.count(.zone, .screen), 1)
        XCTAssertEqual(log.count(.garden, .tap), 0)
        XCTAssertEqual(log.counts(), ["zone.tap.water-now": 2, "zone.tap.back": 1, "zone.screen.zone": 1])
    }

    func testCountsEncodeAsSortedJSON() {
        XCTAssertEqual(EventLog.encode(counts: ["b.tap.x": 2, "a.screen.y": 1]), #"{"a.screen.y":1,"b.tap.x":2}"#)
    }

    func testMemoryKeepsOnlyTheLatestEvents() {
        let log = EventLog(capacity: 3)
        for i in 1...5 { log.tap(.garden, "t\(i)") }
        XCTAssertEqual(log.recent().map(\.name), ["t3", "t4", "t5"])
        XCTAssertEqual(log.count(.garden, .tap), 5, "counts cover every event, not only the kept ones")
    }

    func testSequenceStaysUniqueUnderConcurrentWrites() {
        let log = EventLog(capacity: 1000)
        DispatchQueue.concurrentPerform(iterations: 200) { i in log.tap(.garden, "t\(i % 4)") }
        XCTAssertEqual(Set(log.recent().map(\.seq)), Set(1...200))
        XCTAssertEqual(log.count(.garden, .tap), 200)
    }

    func testObserversSeeEveryEvent() {
        let log = EventLog()
        let seen = Box()
        log.observe { seen.add($0.key) }
        log.tap(.modes, "mode-Winter")
        log.screen(.modes, "modes")
        XCTAssertEqual(seen.items, ["modes.tap.mode-Winter", "modes.screen.modes"])
    }
}

final class JSONLinesFileSinkTests: XCTestCase {
    private var folder: URL!

    override func setUpWithError() throws {
        folder = FileManager.default.temporaryDirectory.appendingPathComponent("eventlog-\(UUID().uuidString)")
    }

    override func tearDownWithError() throws {
        try? FileManager.default.removeItem(at: folder)
    }

    func testEveryLineInTheFileIsOneEvent() throws {
        let sink = JSONLinesFileSink(url: folder.appendingPathComponent("events.jsonl"))
        let log = EventLog(sinks: [sink])
        log.record(.app, .launch, "start", fields: ["version": "0.1.0"])
        log.tap(.garden, "mode")
        log.record(.hub, .call, "setMode", fields: ["mode": "winter"])

        let text = try String(contentsOf: sink.url, encoding: .utf8)
        let lines = text.split(separator: "\n").map(String.init)
        XCTAssertEqual(lines.count, 3)
        XCTAssertEqual(try lines.map { try EventLog.decode(line: $0).key },
                       ["app.launch.start", "garden.tap.mode", "hub.call.setMode"])
    }

    func testFullFileIsRotatedAndOldestDropped() throws {
        let sink = JSONLinesFileSink(url: folder.appendingPathComponent("events.jsonl"), maxBytes: 400, keep: 2)
        let log = EventLog(sinks: [sink])
        for i in 1...40 { log.tap(.garden, "tap-\(i)") }

        let files = sink.files()
        XCTAssertEqual(files.map(\.lastPathComponent), ["events.2.jsonl", "events.1.jsonl", "events.jsonl"])
        for file in files {
            let size = try XCTUnwrap(FileManager.default.attributesOfItem(atPath: file.path)[.size] as? NSNumber)
            XCTAssertLessThanOrEqual(size.intValue, 400)
        }
        let newest = try String(contentsOf: sink.url, encoding: .utf8)
        XCTAssertTrue(newest.contains("\"tap-40\""))
        let all = try files.map { try String(contentsOf: $0, encoding: .utf8) }.joined()
        XCTAssertFalse(all.contains("\"tap-1\""), "the oldest events are gone after two rotations")
    }
}

final class LoggingHubClientTests: XCTestCase {
    func testEachCallLogsOneCallAndOneResult() async throws {
        let log = EventLog()
        let hub = LoggingHubClient(MockHub(scenario: .normal), log: log)

        _ = try await hub.garden()
        _ = try await hub.water(zone: 1, litres: 24)
        _ = try await hub.stopAll()

        XCTAssertEqual(log.count(.hub, .call), 3)
        XCTAssertEqual(log.count(.hub, .result), 3)
        XCTAssertEqual(log.count(.hub, .error), 0)
        let water = try XCTUnwrap(log.recent().first { $0.key == "hub.result.water" })
        XCTAssertEqual(water.fields["zone"], "1")
        XCTAssertEqual(water.fields["litres"], "24")
        XCTAssertEqual(water.fields["outcome"], "ok")
        XCTAssertNotNil(water.fields["ms"])
    }

    func testRefusalIsLoggedAsWarningAndStillThrown() async throws {
        let log = EventLog()
        let hub = LoggingHubClient(MockHub(scenario: .watering), log: log)

        do {
            _ = try await hub.water(zone: 2, litres: 10)
            XCTFail("a second zone must not start")
        } catch HubError.refused {}

        XCTAssertEqual(log.count(.hub, .call, "water"), 1)
        XCTAssertEqual(log.count(.hub, .result, "water"), 0)
        XCTAssertEqual(log.count(.hub, .error, "water"), 1)
        let error = try XCTUnwrap(log.recent().last)
        XCTAssertEqual(error.level, .warning)
        XCTAssertEqual(error.fields["outcome"], "refused")
        XCTAssertTrue(error.fields["reason"]?.contains("One zone at a time") == true)
    }

    func testModeIsLoggedWithItsName() async throws {
        let log = EventLog()
        let hub = LoggingHubClient(MockHub(), log: log)
        _ = try await hub.setMode(.pause(days: 3))
        let call = try XCTUnwrap(log.recent().first)
        XCTAssertEqual(call.key, "hub.call.setMode")
        XCTAssertEqual(call.fields, ["mode": "pause", "days": "3"])
    }

    func testSimulatedClockIsNotLogged() async {
        let log = EventLog()
        let hub = LoggingHubClient(MockHub(scenario: .watering), log: log)
        for _ in 0..<10 { _ = await hub.advance(seconds: 1) }
        XCTAssertTrue(log.recent().isEmpty)
    }
}

/// Collects values from another thread in tests.
private final class Box: @unchecked Sendable {
    private let lock = NSLock()
    private var storage: [String] = []
    func add(_ s: String) { lock.lock(); storage.append(s); lock.unlock() }
    var items: [String] { lock.lock(); defer { lock.unlock() }; return storage }
}
