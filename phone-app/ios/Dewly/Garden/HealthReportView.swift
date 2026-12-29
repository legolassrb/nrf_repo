import SwiftUI
import DewlyCore

/// Small jobs first, then every check of garden and system.
struct HealthReportView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        List {
            if let g = store.garden {
                Section {
                    Text(g.jobs.isEmpty ? "All healthy." : "All healthy, \(g.jobs.count) small jobs.")
                        .font(.dewlyHeadline(28))
                        .listRowBackground(Color.clear)
                    Text("Checked by the hub \(Format.ago(g.updated)).").foregroundStyle(Color.dewlyQuiet)
                        .listRowBackground(Color.clear)
                }
                if !g.jobs.isEmpty {
                    Section("Small jobs") {
                        ForEach(g.jobs) { job in
                            Label {
                                VStack(alignment: .leading) {
                                    Text(job.title)
                                    Text(job.detail).font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                                }
                            } icon: {
                                Image(systemName: symbol(job.kind)).foregroundStyle(Color.dewlyJob)
                            }
                        }
                    }
                }
                Section("Garden") { checks(g, .garden) }
                Section("System") { checks(g, .system) }
            }
        }
        .navigationTitle("Health")
        .logScreen(.garden, "health-report")
        .navigationBarTitleDisplayMode(.inline)
    }

    @ViewBuilder private func checks(_ g: Garden, _ area: Check.Area) -> some View {
        ForEach(g.checks.filter { $0.area == area }) { c in
            LabeledContent {
                Text(c.value)
            } label: {
                Label(c.name, systemImage: c.isGood ? "checkmark" : "exclamationmark.triangle")
                    .foregroundStyle(c.isGood ? Color.dewlyText : Color.dewlyJob)
            }
        }
    }

    private func symbol(_ kind: Job.Kind) -> String {
        switch kind {
        case .feed: return "leaf"
        case .rinse: return "drop"
        case .cells: return "battery.25"
        }
    }
}
