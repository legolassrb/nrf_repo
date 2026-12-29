import SwiftUI
import DewlyCore

/// Four tabs, one word each. Tabs navigate, they never act.
struct RootView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        TabView {
            Tab("Garden", systemImage: "leaf") {
                NavigationStack { GardenView() }.runningBar()
            }
            Tab("Soil", systemImage: "square.3.layers.3d.down.right") {
                NavigationStack { SoilView() }.runningBar()
            }
            Tab("History", systemImage: "chart.bar") {
                NavigationStack { HistoryView() }.runningBar()
            }
            Tab("Settings", systemImage: "slider.horizontal.3") {
                NavigationStack { SettingsView() }.runningBar()
            }
        }
        .fullScreenCover(isPresented: urgentShown) { UrgentView().eventProbe() }
        .eventProbe()
    }

    private var urgentShown: Binding<Bool> {
        Binding(get: { store.garden?.urgent != nil }, set: { _ in })
    }
}

extension View {
    /// Logs a `screen` event each time this view appears.
    func logScreen(_ module: EventModule, _ name: String, fields: [String: String] = [:]) -> some View {
        modifier(LogScreen(module: module, name: name, fields: fields))
    }

    /// With `-eventlog-probe`, a 1-point element `event-counts` whose value is
    /// the event counts as JSON. Invisible; only UI tests read it.
    func eventProbe() -> some View {
        overlay(alignment: .topLeading) { EventProbe() }
    }

    /// Running water sits above the tab bar on every tab, with Stop.
    func runningBar() -> some View {
        safeAreaInset(edge: .bottom) { RunningBar() }
    }
}

private struct LogScreen: ViewModifier {
    @Environment(GardenStore.self) private var store
    let module: EventModule
    let name: String
    let fields: [String: String]

    func body(content: Content) -> some View {
        content.onAppear { store.log.screen(module, name, fields: fields) }
    }
}

private struct EventProbe: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        if DewlyApp.probeOn {
            Text("events")
                .font(.system(size: 1))
                .frame(width: 1, height: 1)
                .opacity(0.02)
                .allowsHitTesting(false)
                .accessibilityIdentifier("event-counts")
                .accessibilityValue(store.eventCounts)
        }
    }
}
