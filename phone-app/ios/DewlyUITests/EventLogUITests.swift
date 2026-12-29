import XCTest

/// Checks the JSON event log by counting events: every tap, screen and hub
/// call adds exactly one event of its module. Keys are `module.kind.name`
/// (guidelines/engineering.md › Logging). The app is launched with
/// `-eventlog-probe`, which exposes the counts to the test.
final class EventLogUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    func testLaunchLogsOneStartAndOneLoad() {
        let app = launch()
        assertEvents(app, [
            "app.launch.start": 1,
            "hub.call.garden": 1, "hub.result.garden": 1,
            "hub.call.history": 1, "hub.result.history": 1,
            "garden.screen.garden": 1
        ])
    }

    func testEveryTapOnWaterNowOpensTheSheetOnce() {
        let app = launch()
        tap(app.buttons["zone-Tomatoes"], opens: app.buttons["water-now"])
        for _ in 0..<2 {
            tap(app.buttons["water-now"], opens: app.buttons["water-close"])
            tap(app.buttons["water-close"])
            XCTAssertTrue(waitGone(app.buttons["water-close"]))
        }
        assertEvents(app, [
            "zone.screen.zone": 1,
            "zone.tap.water-now": 2,
            "waterNow.screen.water-now": 2,
            "waterNow.tap.close": 2,
            "hub.call.water": 0
        ])
    }

    func testMoreAndLessAreCountedPerTap() {
        let app = launch()
        tap(app.buttons["zone-Tomatoes"], opens: app.buttons["water-now"])
        tap(app.buttons["water-now"], opens: app.buttons["More water"])
        for _ in 0..<3 { tap(app.buttons["More water"]) }
        tap(app.buttons["Less water"])
        tap(app.buttons["water-close"])
        assertEvents(app, ["waterNow.tap.more": 3, "waterNow.tap.less": 1, "hub.call.water": 0])
    }

    func testWaterThenStopCallsTheHubOnceEach() {
        let app = launch()
        tap(app.buttons["zone-Tomatoes"], opens: app.buttons["water-now"])
        tap(app.buttons["water-now"], opens: app.buttons["start-watering"])
        tap(app.buttons["start-watering"])
        let stop = app.buttons["stop"]
        XCTAssertTrue(stop.waitForExistence(timeout: 5))
        stop.tap()
        XCTAssertTrue(waitGone(stop))
        assertEvents(app, [
            "waterNow.tap.start-watering": 1,
            "hub.call.water": 1, "hub.result.water": 1, "hub.error.water": 0,
            "runningBar.tap.stop": 1,
            "hub.call.stopAll": 1, "hub.result.stopAll": 1
        ])
    }

    func testEachZoneVisitIsOneZoneScreen() {
        let app = launch()
        for zone in ["Tomatoes", "Lettuce", "Herbs"] {
            tap(app.buttons["zone-\(zone)"], opens: app.buttons["water-now"])
            back(app)
            XCTAssertTrue(app.buttons["health-garden"].waitForExistence(timeout: 5))
        }
        assertEvents(app, ["zone.screen.zone": 3, "zone.tap.water-now": 0])
    }

    func testWinterIsOnePickOneApplyAndOneHubCall() {
        let app = launch()
        tap(app.buttons["mode"], opens: app.buttons["mode-Winter"])
        tap(app.buttons["mode-Winter"])
        tap(app.buttons["mode-apply"])
        XCTAssertTrue(app.staticTexts["Pipes are empty. See you in spring."].waitForExistence(timeout: 5))
        assertEvents(app, [
            "garden.tap.mode": 1,
            "modes.screen.modes": 1,
            "modes.tap.mode-Winter": 1,
            "modes.tap.mode-apply": 1,
            "hub.call.setMode": 1, "hub.result.setMode": 1
        ])
    }

    func testUrgentDoneIsOneTapAndOneReload() {
        let app = launch("urgent", waitForGarden: false)
        XCTAssertTrue(app.staticTexts["Shut the hand tap."].waitForExistence(timeout: 5))
        assertEvents(app, ["urgent.screen.urgent": 1, "hub.call.garden": 1])
        tap(app.buttons["urgent-done"])
        XCTAssertTrue(app.buttons["health-garden"].waitForExistence(timeout: 5))
        assertEvents(app, ["urgent.tap.urgent-done": 1, "hub.call.garden": 2, "hub.result.garden": 2])
    }
}
