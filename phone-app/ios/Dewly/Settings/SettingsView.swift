import SwiftUI
import DewlyCore

struct SettingsView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        List {
            Section {
                NavigationLink { ConnectionView() } label: {
                    LabeledContent { Text(store.garden?.link.rawValue ?? "") } label: { Label("Hub and connection", systemImage: "wifi") }
                }
                LabeledContent { Text("\(store.garden?.zones.count ?? 0) zones") } label: { Label("Zones and devices", systemImage: "leaf") }
                NavigationLink { FamilyView() } label: {
                    LabeledContent { Text("2") } label: { Label("Family", systemImage: "person.2") }
                }
                LabeledContent { Text("Linked") } label: { Label("Home Assistant", systemImage: "house") }
            }
            Section("Watering") {
                LabeledContent { Text("\(String(format: "%02d", store.garden?.allowedStart ?? 4)):00 to \(String(format: "%02d", store.garden?.allowedEnd ?? 8)):00") } label: {
                    Label("Allowed hours", systemImage: "clock")
                }
                LabeledContent { Text(Format.litres(store.garden?.gardenLimitPerDay ?? 0)) } label: { Label("Garden limit a day", systemImage: "drop") }
                LabeledContent { Text("Below 3 °C") } label: { Label("Frost", systemImage: "snowflake") }
            }
            Section("App") {
                LabeledContent { Text("Home Assistant app") } label: { Label("Alerts", systemImage: "bell") }
                LabeledContent { Text("English") } label: { Label("Language", systemImage: "globe") }
            }
            Section {
                NavigationLink { DesignCheckView() } label: {
                    Label("Design check", systemImage: "rectangle.on.rectangle")
                }
                .accessibilityIdentifier("design-check")
            } footer: {
                Text("Dewly \(Bundle.main.appVersion). Runs on a simulated hub with the example garden.")
            }
        }
        .navigationTitle("Settings")
        .logScreen(.settings, "settings")
    }
}

/// Who may do what. Only the owner role works in Phase A.
struct FamilyView: View {
    private let rights: [(String, Bool, Bool)] = [
        ("See everything", true, true), ("Stop all water", true, true), ("Water one zone", true, true),
        ("Modes and pause", true, false), ("Measure soil, add notes", true, false), ("Limits, hours, devices", true, false)
    ]

    var body: some View {
        List {
            Section {
                LabeledContent("You, this iPhone", value: "Owner")
                HStack { Text("Family member"); Spacer(); Text("Family").foregroundStyle(Color.dewlyQuiet); SoonLabel() }
            }
            Section("Who may do what") {
                HStack {
                    Spacer()
                    Text("Owner").frame(width: 62)
                    Text("Family").frame(width: 62)
                }
                .font(.caption.weight(.semibold)).foregroundStyle(Color.dewlyQuiet)
                ForEach(rights, id: \.0) { r in
                    HStack {
                        Text(r.0)
                        Spacer()
                        mark(r.1).frame(width: 62)
                        mark(r.2).frame(width: 62)
                    }
                }
            }
            Section { HStack { Text("Invite with a QR code"); Spacer(); SoonLabel() } }
        }
        .navigationTitle("Family")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func mark(_ yes: Bool) -> some View {
        Image(systemName: yes ? "checkmark" : "minus")
            .foregroundStyle(yes ? Color.dewlyAction : Color.dewlyQuiet)
            .accessibilityLabel(yes ? "Yes" : "No")
    }
}

/// Switches the simulated hub between the example situations of the renders.
struct DesignCheckView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        List {
            Section {
                ForEach(Scenario.allCases, id: \.self) { s in
                    Button {
                        store.log.tap(.designCheck, "scenario-\(s.rawValue)")
                        Task { await store.use(s) }
                    } label: {
                        HStack {
                            Text(s.title).foregroundStyle(Color.dewlyText)
                            Spacer()
                            if store.scenario == s { Image(systemName: "checkmark").foregroundStyle(Color.dewlyAction) }
                        }
                    }
                    .accessibilityIdentifier("scenario-\(s.rawValue)")
                }
            } footer: {
                Text("Compare each screen with phone-app/design/renders. Dark mode and text size come from the Simulator: Features › Toggle Appearance, and Settings › Accessibility › Display & Text Size.")
            }
        }
        .navigationTitle("Design check")
        .logScreen(.designCheck, "design-check")
        .navigationBarTitleDisplayMode(.inline)
    }
}

extension Bundle {
    var appVersion: String {
        let v = infoDictionary?["CFBundleShortVersionString"] as? String ?? "?"
        let b = infoDictionary?["CFBundleVersion"] as? String ?? "?"
        return "\(v) (\(b))"
    }
}
