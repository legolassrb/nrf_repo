import XCTest

/// Shared steps for the UI tests. They wait instead of racing the simulator.
extension XCTestCase {
    /// Starts the app on a simulated-hub scenario, with the event probe on.
    func launch(_ scenario: String = "normal", waitForGarden: Bool = true) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-scenario", scenario, "-eventlog-probe"]
        app.launch()
        // The garden loads from the hub after launch; wait until it is shown.
        if waitForGarden {
            XCTAssertTrue(app.buttons["health-garden"].waitForExistence(timeout: 10), "garden did not load")
        }
        return app
    }

    /// Waits for an element before tapping it.
    func tap(_ element: XCUIElement, file: StaticString = #filePath, line: UInt = #line) {
        XCTAssertTrue(element.waitForExistence(timeout: 5), "missing: \(element)", file: file, line: line)
        element.tap()
    }

    /// Taps until `next` appears, at most three times. On a slow simulator the
    /// first tap after launch is sometimes lost while the first frame settles.
    func tap(_ element: XCUIElement, opens next: XCUIElement, file: StaticString = #filePath, line: UInt = #line) {
        for _ in 0..<3 {
            tap(element, file: file, line: line)
            if next.waitForExistence(timeout: 5) { return }
        }
        XCTFail("tapping \(element) did not open \(next)", file: file, line: line)
    }

    /// True once `element` is gone, false if it is still there after `timeout`.
    func waitGone(_ element: XCUIElement, timeout: TimeInterval = 5) -> Bool {
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: element)
        return XCTWaiter.wait(for: [gone], timeout: timeout) == .completed
    }

    /// Goes back one screen in the current navigation stack.
    func back(_ app: XCUIApplication, file: StaticString = #filePath, line: UInt = #line) {
        tap(app.navigationBars.buttons.element(boundBy: 0), file: file, line: line)
    }

    // MARK: Event log

    /// The app's event counts, `module.kind.name` → count, read from the probe.
    func eventCounts(_ app: XCUIApplication, file: StaticString = #filePath, line: UInt = #line) -> [String: Int] {
        let probe = app.staticTexts["event-counts"].firstMatch
        guard probe.waitForExistence(timeout: 5) else {
            XCTFail("no event probe; launch with -eventlog-probe", file: file, line: line)
            return [:]
        }
        let json = probe.value as? String ?? "{}"
        return (try? JSONDecoder().decode([String: Int].self, from: Data(json.utf8))) ?? [:]
    }

    /// Waits until every key has its expected count, then checks them all.
    /// Counts reach the probe a moment after the tap, so it polls.
    func assertEvents(_ app: XCUIApplication, _ expected: [String: Int], timeout: TimeInterval = 5,
                      file: StaticString = #filePath, line: UInt = #line) {
        let deadline = Date().addingTimeInterval(timeout)
        var counts = eventCounts(app, file: file, line: line)
        while Date() < deadline, expected.contains(where: { counts[$0.key, default: 0] != $0.value }) {
            Thread.sleep(forTimeInterval: 0.25)
            counts = eventCounts(app, file: file, line: line)
        }
        for (key, value) in expected.sorted(by: { $0.key < $1.key }) {
            XCTAssertEqual(counts[key, default: 0], value, key, file: file, line: line)
        }
    }
}
