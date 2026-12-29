import SwiftUI
import DewlyCore

/// Ways to reach the hub, and what works on each.
struct ConnectionView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        let link = store.garden?.link ?? .wifi
        List {
            Section {
                Text(link == .bluetooth ? "Wi-Fi is down. Bluetooth took over." : "Connected over your home Wi-Fi.")
                    .font(.dewlyHeadline(28))
                    .listRowBackground(Color.clear)
                Text(link == .bluetooth ? "Watering goes on as planned. Stay within a few metres of the hub to use the app." : "Straight to the hub, no cloud.")
                    .foregroundStyle(Color.dewlyQuiet)
                    .listRowBackground(Color.clear)
            }
            Section("Ways to reach the hub") {
                row("wifi", "Home Wi-Fi", link == .wifi ? "Straight to the hub" : "Not found", link == .wifi)
                row("dot.radiowaves.left.and.right", "Bluetooth", "Next to the hub, one phone at a time", link == .bluetooth)
                row("globe", "Away from home", "Through your Home Assistant", link == .homeAssistant)
            }
            Section {
                HStack { Text("Change the hub's Wi-Fi"); Spacer(); SoonLabel() }
            }
        }
        .navigationTitle("Connection")
        .logScreen(.garden, "connection")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func row(_ symbol: String, _ title: String, _ detail: String, _ inUse: Bool) -> some View {
        HStack(spacing: 13) {
            Image(systemName: symbol).foregroundStyle(Color.dewlyAction).frame(width: 28)
            VStack(alignment: .leading) {
                Text(title)
                Text(detail).font(.subheadline).foregroundStyle(Color.dewlyQuiet)
            }
            Spacer()
            if inUse { Label("In use", systemImage: "checkmark").font(.subheadline.weight(.semibold)).foregroundStyle(Color.dewlyAction) }
        }
    }
}
