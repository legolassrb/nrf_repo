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
        .fullScreenCover(isPresented: urgentShown) { UrgentView() }
    }

    private var urgentShown: Binding<Bool> {
        Binding(get: { store.garden?.urgent != nil }, set: { _ in })
    }
}

extension View {
    /// Running water sits above the tab bar on every tab, with Stop.
    func runningBar() -> some View {
        safeAreaInset(edge: .bottom) { RunningBar() }
    }
}
