import SwiftUI
import DewlyCore

@main
struct DewlyApp: App {
    @State private var store = DewlyApp.makeStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(store)
                .tint(.dewlyAction)
                .task { await store.load() }
        }
    }

    static func makeStore() -> GardenStore {
        let log = EventLog(sinks: [JSONLinesFileSink(url: eventLogURL), OSLogSink(subsystem: "com.example.dewly")])
        let store = GardenStore(scenario: launchScenario, log: log, probe: probeOn)
        log.record(.app, .launch, "start", fields: ["version": Bundle.main.appVersion, "scenario": launchScenario.rawValue])
        return store
    }

    /// `Library/Application Support/Logs/events.jsonl` in the app's container.
    static var eventLogURL: URL {
        URL.applicationSupportDirectory.appending(path: "Logs/events.jsonl")
    }

    /// `-eventlog-probe` on launch shows the event counts to UI tests.
    static var probeOn: Bool { ProcessInfo.processInfo.arguments.contains("-eventlog-probe") }

    /// `-scenario winter` on launch, used by UI tests and the Design check screen.
    static var launchScenario: Scenario {
        let args = ProcessInfo.processInfo.arguments
        if let i = args.firstIndex(of: "-scenario"), i + 1 < args.count,
           let s = Scenario(rawValue: args[i + 1]) {
            return s
        }
        return .normal
    }
}
