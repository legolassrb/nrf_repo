import SwiftUI
import DewlyCore

@main
struct DewlyApp: App {
    @State private var store = GardenStore(scenario: DewlyApp.launchScenario)

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(store)
                .tint(.dewlyAction)
                .task { await store.load() }
        }
    }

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
