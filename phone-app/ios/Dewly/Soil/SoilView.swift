import SwiftUI
import DewlyCore

/// Example soil checks. The real values come from the probe through the hub.
struct SoilBed: Identifiable {
    let id: Int
    let zone: String
    let when: String
    let summary: String
    let needsCare: Bool

    static let examples = [
        SoilBed(id: 1, zone: "Tomatoes", when: "9 May", summary: "Feed a little low", needsCare: true),
        SoilBed(id: 2, zone: "Lettuce", when: "9 May", summary: "All fine", needsCare: false),
        SoilBed(id: 3, zone: "Herbs", when: "2 May", summary: "All fine", needsCare: false),
        SoilBed(id: 4, zone: "Front lawn", when: "", summary: "Not measured yet", needsCare: false),
        SoilBed(id: 5, zone: "Greenhouse", when: "28 April", summary: "Too salty, rinse once", needsCare: true)
    ]
}

struct SoilView: View {
    var body: some View {
        List {
            Section {
                NavigationLink { MeasureView() } label: {
                    Label("Measure a bed", systemImage: "plus.circle.fill").font(.headline)
                }
                .accessibilityIdentifier("measure")
            }
            Section("Last measurements") {
                ForEach(SoilBed.examples) { bed in
                    NavigationLink { SoilResultView(zone: bed.zone) } label: {
                        HStack {
                            VStack(alignment: .leading) {
                                Text(bed.zone)
                                Text(bed.when.isEmpty ? bed.summary : "\(bed.when). \(bed.summary)")
                                    .font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                            }
                            Spacer()
                            if bed.needsCare {
                                Image(systemName: "leaf").foregroundStyle(Color.dewlyJob).accessibilityLabel("Needs care")
                            }
                        }
                    }
                }
            }
        }
        .navigationTitle("Soil")
        .logScreen(.soil, "soil")
    }
}

/// The three steps of a soil measurement (APP-2).
struct MeasureView: View {
    @Environment(GardenStore.self) private var store
    @State private var step = 1
    @State private var zone = "Tomatoes"

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Step \(step) of 3").font(.subheadline.weight(.semibold)).foregroundStyle(Color.dewlyQuiet)
            switch step {
            case 1:
                Text("Which bed do you measure?").font(.dewlyHeadline(30))
                Picker("Bed", selection: $zone) {
                    ForEach(SoilBed.examples.map(\.zone), id: \.self) { Text($0) }
                }
                .pickerStyle(.inline)
            case 2:
                Text("Push the probe in, up to the case.").font(.dewlyHeadline(30))
                Card {
                    Label("Between two plants, not next to a stem", systemImage: "leaf").padding(.vertical, 6)
                    Divider()
                    Label("Away from the sprinkler", systemImage: "drop").padding(.vertical, 6)
                    Divider()
                    Label("Last water here: 3 days ago", systemImage: "checkmark").padding(.vertical, 6)
                }
            default:
                Text("Measuring \(zone.lowercased())…").font(.dewlyHeadline(30))
                ProgressView().frame(maxWidth: .infinity)
                Text("Keep the probe still for 10 seconds.").foregroundStyle(Color.dewlyQuiet)
            }
            Spacer()
            if step < 3 {
                PrimaryButton(title: step == 1 ? "Next" : "Measure \(zone.lowercased())") {
                    store.log.tap(.soil, "measure-next", fields: ["step": "\(step)"])
                    step += 1
                }
                    .accessibilityIdentifier("measure-next")
            } else {
                NavigationLink { SoilResultView(zone: zone) } label: {
                    Text("Show the result").font(.headline).frame(maxWidth: .infinity, minHeight: 52)
                }
                .buttonStyle(.borderedProminent).buttonBorderShape(.capsule)
            }
        }
        .padding(16)
        .navigationBarTitleDisplayMode(.inline)
    }
}

/// Four values in plain words.
struct SoilResultView: View {
    var zone: String

    private let values: [(name: String, value: String, words: String, at: Double, from: Double, to: Double)] = [
        ("Salts (EC)", "0.7 mS/cm", "A little low. Feed lightly this week.", 0.20, 0.30, 0.65),
        ("pH", "6.4", "Right for this plant", 0.48, 0.35, 0.60),
        ("Moisture", "28 %", "Dry. Water comes at 04:10.", 0.28, 0.30, 0.68),
        ("Temperature", "17 °C", "Warm enough to grow", 0.55, 0.40, 0.80)
    ]

    var body: some View {
        List {
            Section {
                Text("\(zone) want a little feed.").font(.dewlyHeadline(28)).listRowBackground(Color.clear)
                Text("Example values from the design.").foregroundStyle(Color.dewlyQuiet).listRowBackground(Color.clear)
            }
            Section {
                ForEach(values, id: \.name) { v in
                    VStack(alignment: .leading, spacing: 8) {
                        LabeledContent(v.name) { Text(v.value).fontWeight(.semibold) }
                        GeometryReader { geo in
                            ZStack(alignment: .leading) {
                                Capsule().fill(Color.dewlyTrack)
                                Capsule().fill(Color(light: 0x7DBE5A, dark: 0x7DBE5A))
                                    .frame(width: geo.size.width * (v.to - v.from))
                                    .offset(x: geo.size.width * v.from)
                                Circle().fill(Color.dewlyText).frame(width: 16, height: 16)
                                    .offset(x: geo.size.width * v.at - 8)
                            }
                        }
                        .frame(height: 16)
                        .accessibilityHidden(true)
                        Text(v.words).font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                    }
                    .padding(.vertical, 4)
                }
            }
            Section {
                HStack { Label("Add plant, feed, note, photo", systemImage: "camera"); Spacer(); SoonLabel() }
            }
        }
        .navigationBarTitleDisplayMode(.inline)
    }
}
