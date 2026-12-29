import XCTest

/// Walks the main paths on the simulated hub. Run with Cmd-U in Xcode.
final class DewlyUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    private func launch(_ scenario: String = "normal", waitForGarden: Bool = true) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-scenario", scenario]
        app.launch()
        // The garden loads from the hub after launch; wait until it is shown.
        if waitForGarden {
            XCTAssertTrue(app.buttons["health-garden"].waitForExistence(timeout: 10), "garden did not load")
        }
        return app
    }

    /// Waits for an element before tapping it, so a slow simulator or a
    /// navigation animation does not fail the test.
    private func tap(_ element: XCUIElement, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(element.waitForExistence(timeout: 5), "missing: \(element)", file: file, line: line)
        element.tap()
    }

    /// Taps until `next` appears, at most three times. On a slow simulator the
    /// first tap after launch is sometimes lost while the first frame settles.
    private func tap(_ element: XCUIElement, opens next: XCUIElement, file: StaticString = #filePath, line: UInt = #line) {
        for _ in 0..<3 {
            tap(element, file: file, line: line)
            if next.waitForExistence(timeout: 5) { return }
        }
        XCTFail("tapping \(element) did not open \(next)", file: file, line: line)
    }

    /// True once `element` is gone, false if it is still there after `timeout`.
    private func waitGone(_ element: XCUIElement, timeout: TimeInterval = 5) -> Bool {
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: element)
        return XCTWaiter.wait(for: [gone], timeout: timeout) == .completed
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
