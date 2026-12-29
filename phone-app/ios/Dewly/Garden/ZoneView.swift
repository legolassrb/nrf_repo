import SwiftUI
import Charts
import DewlyCore

/// One zone: wetness over a week, limits, last water, and Water now.
struct ZoneView: View {
    @Environment(GardenStore.self) private var store
    var zoneID: Int
    @State private var showWaterNow = false

    /// Example week, falling to today's value, with one watering in the middle.
    /// The real hub sends the history.
    private func week(_ z: Zone) -> [(day: Int, value: Double)] {
        let now = Double(z.wetness)
        return (0..<12).map { i in
            (i, min(80, i < 6 ? now + 24 - Double(i) * 4 : now + 22 - Double(i - 6) * 4.4))
        }
    }

    var body: some View {
        if let g = store.garden, let z = g.zone(zoneID) {
            List {
                Section {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(z.name).font(.dewlyHeadline(34))
                        Text(z.status).foregroundStyle(Color.dewlyQuiet)
                    }
                    .listRowBackground(Color.clear)
                }
                Section {
                    HStack(alignment: .firstTextBaseline) {
                        Text("\(z.wetness) %").font(.dewlyHeadline(28)).monospacedDigit()
                        Text("soil wetness").foregroundStyle(Color.dewlyQuiet)
                        Spacer()
                        Text("waters below \(z.dryLimit) %").font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                    }
                    Chart {
                        ForEach(week(z), id: \.day) { p in
                            AreaMark(x: .value("Day", p.day), y: .value("Wetness", p.value))
                                .foregroundStyle(Color.dewlyWater.opacity(0.16))
                            LineMark(x: .value("Day", p.day), y: .value("Wetness", p.value))
                                .foregroundStyle(Color.dewlyWater)
                        }
                        RuleMark(y: .value("Limit", z.dryLimit))
                            .lineStyle(StrokeStyle(lineWidth: 1.5, dash: [4, 4]))
                            .foregroundStyle(Color.dewlyText)
                    }
                    .chartXAxis(.hidden)
                    .chartYScale(domain: 0...80)
                    .frame(height: 140)
                    .accessibilityLabel("Soil wetness over the week, now \(z.wetness) percent")
                }
                Section {
                    PrimaryButton(title: "Water now", systemImage: "drop.fill") {
                        store.log.tap(.zone, "water-now", fields: ["zone": "\(zoneID)"])
                        showWaterNow = true
                    }
                        .accessibilityIdentifier("water-now")
                        .listRowInsets(EdgeInsets())
                        .listRowBackground(Color.clear)
                }
                Section {
                    LabeledContent("Last watered", value: z.lastWater.map { Format.ago($0) + (z.lastWaterByHand ? ", by hand" : "") } ?? "Not yet")
                    LabeledContent("Today", value: "\(Format.litres(z.litresToday)) of \(Format.litres(z.dailyLimit))")
                    LabeledContent("Daily limit", value: Format.litres(z.dailyLimit))
                    LabeledContent("Node", value: "Cells good, signal strong")
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .logScreen(.zone, "zone", fields: ["zone": "\(zoneID)"])
            .sheet(isPresented: $showWaterNow) { WaterNowSheet(zoneID: z.id) }
        }
    }
}
