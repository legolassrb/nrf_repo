import SwiftUI
import Charts
import DewlyCore

/// Litres per day and per zone, and export.
struct HistoryView: View {
    @Environment(GardenStore.self) private var store
    @State private var period = "Week"
    @State private var csvURL: URL?

    var body: some View {
        List {
            Section {
                Picker("Period", selection: $period) {
                    ForEach(["Week", "Month", "Year"], id: \.self) { Text($0) }
                }
                .pickerStyle(.segmented)
                .listRowBackground(Color.clear)
                .listRowInsets(EdgeInsets())
            }
            if let h = store.history {
                Section {
                    HStack(alignment: .firstTextBaseline) {
                        Text(Format.litres(h.total)).font(.dewlyHeadline(28))
                        Spacer()
                        Text(h.period).foregroundStyle(Color.dewlyQuiet)
                    }
                    Chart(h.days) { d in
                        BarMark(x: .value("Day", d.label), y: .value("Litres", d.litres))
                            .foregroundStyle(Color.dewlyWater)
                            .annotation(position: .top) {
                                Text("\(Int(d.litres))").font(.caption2).foregroundStyle(Color.dewlyQuiet)
                            }
                    }
                    .chartYAxis(.hidden)
                    .frame(height: 150)
                    if period != "Week" {
                        HStack { Text("Month and year from the hub"); Spacer(); SoonLabel() }
                    }
                }
                Section("Litres by zone") {
                    ForEach(h.byZone, id: \.zone) { z in
                        LabeledContent(z.zone, value: Format.litres(z.litres))
                    }
                }
                Section("Export") {
                    if let csvURL {
                        ShareLink(item: csvURL) {
                            Label("Measurements, CSV table", systemImage: "tablecells")
                        }
                        .accessibilityIdentifier("export-csv")
                        .simultaneousGesture(TapGesture().onEnded { store.log.tap(.history, "export-csv") })
                    }
                    HStack { Label("Garden report, PDF", systemImage: "doc.richtext"); Spacer(); SoonLabel() }
                }
            }
        }
        .navigationTitle("History")
        .logScreen(.history, "history")
        .onAppear(perform: writeCSV)
        .onChange(of: store.history) { writeCSV() }
    }

    /// Writes the export into a temporary file so the share sheet can send it as a .csv file.
    private func writeCSV() {
        guard let g = store.garden, let h = store.history else { return }
        let text = CSVExport.zones(g) + "\n" + CSVExport.history(h)
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("dewly-measurements.csv")
        do {
            try text.write(to: url, atomically: true, encoding: .utf8)
            csvURL = url
        } catch {
            csvURL = nil
        }
    }
}
