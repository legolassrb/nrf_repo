import SwiftUI
import DewlyCore

/// Automatic, Pause, Holiday, Winter.
struct ModeSheet: View {
    @Environment(GardenStore.self) private var store
    @Environment(\.dismiss) private var dismiss
    @State private var pick = 0
    @State private var days = 2

    private let modes: [(title: String, symbol: String, detail: String)] = [
        ("Automatic", "arrow.triangle.2.circlepath", "Soil decides, inside the allowed hours"),
        ("Pause", "pause", "No watering for 1 to 7 days"),
        ("Holiday", "suitcase", "Automatic goes on, family gets a daily report"),
        ("Winter", "snowflake", "Outdoor pipes empty, greenhouse runs. Also starts by itself before frost.")
    ]

    var body: some View {
        NavigationStack {
            List {
                Section {
                    ForEach(modes.indices, id: \.self) { i in
                        Button { store.log.tap(.modes, "mode-\(modes[i].title)"); pick = i } label: {
                            HStack(spacing: 14) {
                                Image(systemName: modes[i].symbol).font(.title3).foregroundStyle(Color.dewlyAction).frame(width: 28)
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(modes[i].title).fontWeight(.semibold).foregroundStyle(Color.dewlyText)
                                    Text(modes[i].detail).font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                                }
                                Spacer()
                                if pick == i { Image(systemName: "checkmark").fontWeight(.semibold).foregroundStyle(Color.dewlyAction) }
                            }
                            .padding(.vertical, 6)
                        }
                        .accessibilityAddTraits(pick == i ? .isSelected : [])
                        .accessibilityIdentifier("mode-\(modes[i].title)")
                    }
                }
                if pick == 1 {
                    Section { Stepper("Pause for \(days) \(days == 1 ? "day" : "days")", value: $days, in: 1...7) }
                }
                if pick == 2 {
                    Section { HStack { Text("Daily report to family"); Spacer(); SoonLabel() } }
                }
                Section {
                    PrimaryButton(title: action) {
                        store.log.tap(.modes, "mode-apply", fields: ["mode": chosen.title.lowercased()])
                        Task {
                            await store.setMode(chosen)
                            dismiss()
                        }
                    }
                    .accessibilityIdentifier("mode-apply")
                    .listRowInsets(EdgeInsets())
                    .listRowBackground(Color.clear)
                }
            }
            .navigationTitle("Garden mode")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { store.log.tap(.modes, "close"); dismiss() }
                        .accessibilityIdentifier("mode-close")
                }
            }
            .logScreen(.modes, "modes")
            .onAppear {
                switch store.garden?.mode ?? .automatic {
                case .pause(let d): pick = 1; days = d
                case .holiday: pick = 2
                case .winter: pick = 3
                default: pick = 0
                }
            }
        }
    }

    private var chosen: GardenMode {
        [GardenMode.automatic, .pause(days: days), .holiday, .winter][pick]
    }

    private var action: String {
        ["Keep automatic", "Pause for \(days) \(days == 1 ? "day" : "days")", "Start holiday", "Empty pipes and lock"][pick]
    }
}
