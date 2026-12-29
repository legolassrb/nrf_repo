import XCTest

/// Walks the main paths on the simulated hub. Run with Cmd-U in Xcode.
final class DewlyUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    func testFourTabsOpen() {
        let app = launch()
        for tab in ["Soil", "History", "Settings", "Garden"] {
            tap(app.tabBars.buttons[tab])
            XCTAssertTrue(app.tabBars.buttons[tab].isSelected, tab)
        }
    }

    func testWaterByHandWarnsAfterRecentWater() {
        let app = launch()
        tap(app.buttons["zone-Herbs"], opens: app.buttons["water-now"])
        tap(app.buttons["water-now"])
        XCTAssertTrue(app.otherElements["recent-warning"].waitForExistence(timeout: 3)
                      || app.staticTexts["More now can soak the roots. You can still go on."].exists)
    }

    func testWaterThenStop() {
        let app = launch()
        tap(app.buttons["zone-Tomatoes"], opens: app.buttons["water-now"])
        tap(app.buttons["water-now"], opens: app.buttons["start-watering"])
        tap(app.buttons["start-watering"])
        let stop = app.buttons["stop"]
        XCTAssertTrue(stop.waitForExistence(timeout: 3))
        stop.tap()
        XCTAssertTrue(waitGone(stop), "Stop bar still shown")
    }

    func testWinterModeFromTheMenu() {
        let app = launch()
        tap(app.buttons["mode"], opens: app.buttons["mode-Winter"])
        tap(app.buttons["mode-Winter"])
        tap(app.buttons["mode-apply"])
        XCTAssertTrue(app.staticTexts["Pipes are empty. See you in spring."].waitForExistence(timeout: 3))
    }

    func testUrgentFaultCoversTheApp() {
        let app = launch("urgent", waitForGarden: false)
        XCTAssertTrue(app.staticTexts["Shut the hand tap."].waitForExistence(timeout: 3))
        tap(app.buttons["urgent-done"])
        XCTAssertTrue(app.tabBars.buttons["Garden"].waitForExistence(timeout: 3))
    }
}
