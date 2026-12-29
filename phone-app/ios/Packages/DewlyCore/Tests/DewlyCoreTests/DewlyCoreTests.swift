import XCTest
@testable import DewlyCore

final class RulesTests: XCTestCase {
    let now = Date(timeIntervalSince1970: 1_800_000_000)

    func testRecentWaterWindowIsTwoHours() {
        var z = Zone(id: 1, name: "Herbs", wetness: 39, dryLimit: 25)
        XCTAssertFalse(HandWatering.gotWaterRecently(z, now: now))
        z.lastWater = now.addingTimeInterval(-(2 * 3600 - 60))
        XCTAssertTrue(HandWatering.gotWaterRecently(z, now: now))
        z.lastWater = now.addingTimeInterval(-(2 * 3600 + 60))
        XCTAssertFalse(HandWatering.gotWaterRecently(z, now: now))
    }

    func testWaitIsLongerAfterWaterByHand() {
        XCTAssertEqual(HandWatering.nextJudgement(after: now, byHand: true), now.addingTimeInterval(86400))
        XCTAssertEqual(HandWatering.nextJudgement(after: now, byHand: false), now.addingTimeInterval(3600))
    }

    func testLitresLeftAndMinutes() {
        let z = Zone(id: 1, name: "Herbs", wetness: 39, dryLimit: 25, dailyLimit: 40, litresToday: 6)
        XCTAssertEqual(HandWatering.litresLeft(z), 34)
        XCTAssertEqual(HandWatering.minutes(for: 24), 4)
        XCTAssertEqual(HandWatering.minutes(for: 1), 1)
    }

    func testWinterLocksOutdoorZonesOnly() {
        let g = MockHub.example(.winter, now: now)
        let tomatoes = g.zone(1)!, greenhouse = g.zone(5)!
        XCTAssertNotNil(HandWatering.blockReason(tomatoes, in: g))
        XCTAssertNil(HandWatering.blockReason(greenhouse, in: g))
    }

    func testHealthIsAWordNotAScore() {
        XCTAssertEqual(MockHub.example(.normal, now: now).health, .smallJobs(3))
        XCTAssertEqual(MockHub.example(.urgent, now: now).health, .actNow)
        XCTAssertEqual(HealthLevel.smallJobs(3).title, "Healthy")
    }

    func testCSVHasHeaderAndOneLinePerZone() {
        let csv = CSVExport.zones(MockHub.example(.normal, now: now), now: now)
        let lines = csv.split(separator: "\n")
        XCTAssertEqual(lines.first, "time,zone,wetness_percent,dry_limit_percent,litres_today,state")
        XCTAssertEqual(lines.count, 6)
        XCTAssertEqual(CSVExport.escape("a,b"), "\"a,b\"")
    }

    func testExampleHistoryAddsUp() {
        let h = MockHub.exampleHistory
        XCTAssertEqual(h.total, 420)
        XCTAssertEqual(h.byZone.reduce(0) { $0 + $1.litres }, 420)
    }
}

final class MockHubTests: XCTestCase {
    func testWaterByHandRunsAndRecordsIt() async throws {
        let hub = MockHub(scenario: .normal, demoLitresPerSecond: 10)
        var g = try await hub.water(zone: 1, litres: 24)
        XCTAssertEqual(g.running?.zoneID, 1)
        g = await hub.advance(seconds: 1)
        XCTAssertEqual(g.running?.done, 10)
        g = await hub.advance(seconds: 5)
        XCTAssertNil(g.running)
        XCTAssertEqual(g.zone(1)?.litresToday, 24)
        XCTAssertEqual(g.zone(1)?.lastWaterByHand, true)
    }

    func testOneZoneAtATime() async throws {
        let hub = MockHub(scenario: .watering)
        do {
            _ = try await hub.water(zone: 2, litres: 10)
            XCTFail("A second zone must not start")
        } catch HubError.refused(let reason) {
            XCTAssertTrue(reason.contains("One zone at a time"))
        }
    }

    func testStopClosesAtOnce() async throws {
        let hub = MockHub(scenario: .watering)
        let g = try await hub.stopAll()
        XCTAssertNil(g.running)
        XCTAssertEqual(g.zone(1)?.state, .fine)
    }

    func testLitresAreCutToTheDailyLimit() async throws {
        let hub = MockHub(scenario: .normal)
        let g = try await hub.water(zone: 3, litres: 100)
        XCTAssertEqual(g.running?.litres, 34)
    }

    func testWinterStopsOutdoorWaterAndRefillUnlocks() async throws {
        let hub = MockHub(scenario: .watering)
        var g = try await hub.setMode(.winter)
        XCTAssertNil(g.running)
        XCTAssertEqual(g.zone(1)?.state, .locked)
        XCTAssertEqual(g.zone(5)?.state, .fine)
        g = try await hub.setMode(.automatic)
        XCTAssertEqual(g.zone(1)?.state, .fine)
    }
}
