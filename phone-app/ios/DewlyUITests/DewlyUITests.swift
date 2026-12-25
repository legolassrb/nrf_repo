import XCTest

/// Walks the main paths on the simulated hub. Run with Cmd-U in Xcode.
final class DewlyUITests: XCTestCase {
    override func setUp() {
        continueAfterFailure = false
    }

    private func launch(_ scenario: String = "normal") -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-scenario", scenario]
        app.launch()
        return app
    }

    func testFourTabsOpen() {
        let app = launch()
        for tab in ["Soil", "History", "Settings", "Garden"] {
            app.tabBars.buttons[tab].tap()
            XCTAssertTrue(app.tabBars.buttons[tab].isSelected, tab)
        }
    }

    func testWaterByHandWarnsAfterRecentWater() {
        let app = launch()
        app.buttons["zone-Herbs"].tap()
        app.buttons["water-now"].tap()
        XCTAssertTrue(app.otherElements["recent-warning"].waitForExistence(timeout: 3)
                      || app.staticTexts["More now can soak the roots. You can still go on."].exists)
    }

    func testWaterThenStop() {
        let app = launch()
        app.buttons["zone-Tomatoes"].tap()
        app.buttons["water-now"].tap()
        app.buttons["start-watering"].tap()
        let stop = app.buttons["stop"]
        XCTAssertTrue(stop.waitForExistence(timeout: 3))
        stop.tap()
        XCTAssertFalse(stop.waitForExistence(timeout: 2))
    }

    func testWinterModeFromTheMenu() {
        let app = launch()
        app.buttons["mode"].tap()
        app.buttons["mode-Winter"].tap()
        app.buttons["mode-apply"].tap()
        XCTAssertTrue(app.staticTexts["Pipes are empty. See you in spring."].waitForExistence(timeout: 3))
    }

    func testUrgentFaultCoversTheApp() {
        let app = launch("urgent")
        XCTAssertTrue(app.staticTexts["Shut the hand tap."].waitForExistence(timeout: 3))
        app.buttons["urgent-done"].tap()
        XCTAssertTrue(app.tabBars.buttons["Garden"].waitForExistence(timeout: 3))
    }
}
