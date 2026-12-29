import SwiftUI
import DewlyCore

/// Water one zone by hand: litres, with the time shown.
/// Warns first when the zone got water in the last 2 h.
struct WaterNowSheet: View {
    @Environment(GardenStore.self) private var store
    @Environment(\.dismiss) private var dismiss
    var zoneID: Int
    @State private var litres: Double = 24

    var body: some View {
        NavigationStack {
            if let g = store.garden, let z = g.zone(zoneID) {
                let left = HandWatering.litresLeft(z)
                let blocked = HandWatering.blockReason(z, in: g)
                ScrollView {
                    VStack(spacing: 18) {
                        if HandWatering.gotWaterRecently(z), let last = z.lastWater {
                            Label {
                                VStack(alignment: .leading, spacing: 2) {
                                    Text("\(z.name) got water \(Format.ago(last)).").fontWeight(.semibold)
                                    Text("More now can soak the roots. You can still go on.")
                                }
                            } icon: { Image(systemName: "exclamationmark.triangle") }
                            .foregroundStyle(Color.dewlyJob)
                            .padding(14)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(Color.dewlyJobFill, in: RoundedRectangle(cornerRadius: 22))
                            .accessibilityIdentifier("recent-warning")
                        }
                        HStack {
                            stepButton("minus", "Less water") {
                                store.log.tap(.waterNow, "less", fields: ["zone": "\(zoneID)"])
                                litres = max(2, litres - 2)
                            }
                            Spacer()
                            VStack(spacing: 6) {
                                Text(Format.litres(litres)).font(.dewlyHeadline(60)).monospacedDigit()
                                Text("about \(HandWatering.minutes(for: litres)) min").foregroundStyle(Color.dewlyQuiet)
                            }
                            Spacer()
                            stepButton("plus", "More water") {
                                store.log.tap(.waterNow, "more", fields: ["zone": "\(zoneID)"])
                                litres = min(max(2, left), litres + 2)
                            }
                        }
                        Slider(value: $litres, in: 2...max(4, left), step: 2) { Text("Litres for this zone") }
                        Card {
                            LabeledContent("Today, with this", value: "\(Format.litres(z.litresToday + litres)) of \(Format.litres(z.dailyLimit))")
                                .padding(.vertical, 6)
                            Divider()
                            LabeledContent("Frost lock", value: g.mode == .winter && z.isOutdoor ? "On" : "Off")
                                .padding(.vertical, 6)
                            Divider()
                            VStack(alignment: .leading, spacing: 2) {
                                Text("After this")
                                Text("Automatic waits 24 h for this zone").font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                            }
                            .padding(.vertical, 6)
                        }
                        if let blocked {
                            Text(blocked).foregroundStyle(Color.dewlyQuiet)
                        }
                        PrimaryButton(title: (HandWatering.gotWaterRecently(z) ? "Water anyway, " : "Water ") + Format.litres(litres)) {
                            store.log.tap(.waterNow, "start-watering",
                                          fields: ["zone": "\(z.id)", "litres": "\(Int(litres))",
                                                   "recent": HandWatering.gotWaterRecently(z) ? "yes" : "no"])
                            Task {
                                await store.water(zone: z.id, litres: litres)
                                dismiss()
                            }
                        }
                        .disabled(blocked != nil)
                        .accessibilityIdentifier("start-watering")
                    }
                    .padding(16)
                }
                .navigationTitle("Water \(z.name.lowercased())")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .cancellationAction) {
                        Button("Close") { store.log.tap(.waterNow, "close"); dismiss() }
                            .accessibilityIdentifier("water-close")
                    }
                }
                .onAppear { litres = min(24, max(2, left)) }
                .logScreen(.waterNow, "water-now", fields: ["zone": "\(zoneID)"])
            }
        }
        .presentationDetents([.large])
    }

    private func stepButton(_ symbol: String, _ label: String, _ action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Image(systemName: symbol).font(.title2.weight(.semibold)).frame(width: 56, height: 56)
        }
        .buttonStyle(.bordered)
        .buttonBorderShape(.circle)
        .accessibilityLabel(label)
    }
}
