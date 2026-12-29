import SwiftUI
import DewlyCore

/// Home page: one sentence, health of garden and system, all zones, tonight's plan.
struct GardenView: View {
    @Environment(GardenStore.self) private var store
    @State private var showModes = false

    var body: some View {
        ScrollView {
            if let g = store.garden {
                VStack(alignment: .leading, spacing: 14) {
                    VStack(alignment: .leading, spacing: 6) {
                        Text(g.headline).font(.dewlyHeadline(31)).foregroundStyle(Color.dewlyText)
                            .accessibilityAddTraits(.isHeader)
                        Text(subline(g)).foregroundStyle(Color.dewlyQuiet)
                    }
                    if g.mode == .winter { WinterCard() }
                    HStack(spacing: 8) {
                        HealthTile(title: "Garden", symbol: "leaf", level: g.health,
                                   reason: g.mode == .winter ? "Asleep, it is \(Int(g.outsideTemperature)) °C" : gardenReason(g))
                        HealthTile(title: "System", symbol: "house", level: g.health,
                                   reason: g.mode == .winter ? "All devices answer" : systemReason(g))
                    }
                    Text("Zones").font(.subheadline.weight(.semibold)).foregroundStyle(Color.dewlyQuiet)
                        .padding(.leading, 16)
                    ZoneGrid(garden: g)
                    if !g.tonight.isEmpty { TonightCard(garden: g) }
                    if let m = store.message {
                        Text(m).font(.footnote).foregroundStyle(Color.dewlyQuiet)
                    }
                }
                .padding(.horizontal, 16)
                .padding(.bottom, 24)
            } else {
                ProgressView("Asking the hub").padding(.top, 120)
            }
        }
        .background(Color.dewlyBackground)
        .logScreen(.garden, "garden")
        .toolbar {
            ToolbarItem(placement: .topBarLeading) {
                NavigationLink { ConnectionView() } label: {
                    Label(store.garden?.link.rawValue ?? "", systemImage: linkSymbol)
                        .labelStyle(.titleAndIcon)
                }
                .accessibilityLabel("Connection: \(store.garden?.link.rawValue ?? "")")
            }
            ToolbarItem(placement: .topBarTrailing) {
                Button { store.log.tap(.garden, "mode"); showModes = true } label: {
                    Label(store.garden?.mode.title ?? "", systemImage: "arrow.triangle.2.circlepath")
                        .labelStyle(.titleAndIcon)
                }
                .accessibilityIdentifier("mode")
                .accessibilityLabel("Garden mode: \(store.garden?.mode.title ?? "")")
            }
        }
        .sheet(isPresented: $showModes) { ModeSheet() }
    }

    private var linkSymbol: String {
        switch store.garden?.link ?? .wifi {
        case .bluetooth: return "dot.radiowaves.left.and.right"
        case .homeAssistant: return "globe"
        default: return "wifi"
        }
    }

    private func subline(_ g: Garden) -> String {
        if let r = g.running { return "\(Format.litres(r.done.rounded())) of \(Format.litres(r.litres)). The valve closes by itself." }
        if g.mode == .winter { return "The greenhouse keeps running." }
        let next = g.tonight.first.flatMap { p in g.zone(p.zoneID).map { "\($0.name) gets water at \(Format.clock(p.startMinute))." } } ?? ""
        switch g.health {
        case .smallJobs(let n): return "\(n) small jobs, none urgent. \(next)"
        default: return next
        }
    }

    private func gardenReason(_ g: Garden) -> String {
        let care = g.checks.filter { $0.area == .garden && !$0.isGood }.count
        return care == 0 ? "All beds are fine" : "\(g.jobs.filter { $0.kind != .cells }.count) beds need care"
    }

    private func systemReason(_ g: Garden) -> String {
        g.jobs.contains { $0.kind == .cells } ? "1 pair of cells low" : "Everything answers"
    }
}

struct HealthTile: View {
    var title: String
    var symbol: String
    var level: HealthLevel
    var reason: String

    var body: some View {
        NavigationLink { HealthReportView() } label: {
            VStack(alignment: .leading, spacing: 5) {
                HStack {
                    Image(systemName: symbol).foregroundStyle(Color.dewlyAction)
                    Text(title).foregroundStyle(Color.dewlyQuiet)
                    Spacer()
                    Image(systemName: "chevron.right").font(.footnote).foregroundStyle(Color.dewlyQuiet)
                }
                .font(.subheadline.weight(.semibold))
                Label(level.title, systemImage: level == .actNow ? "exclamationmark.triangle.fill" : "checkmark")
                    .font(.dewlyHeadline(21))
                    .foregroundStyle(level == .actNow ? Color.dewlyStop : Color.dewlyText)
                Text(reason).font(.subheadline).foregroundStyle(Color.dewlyQuiet).lineLimit(2)
            }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color.dewlyCard, in: RoundedRectangle(cornerRadius: 24, style: .continuous))
        }
        .buttonStyle(.plain)
        .accessibilityIdentifier("health-\(title.lowercased())")
    }
}

struct ZoneGrid: View {
    var garden: Garden
    private let columns = Array(repeating: GridItem(.flexible(), spacing: 8), count: 3)

    var body: some View {
        LazyVGrid(columns: columns, spacing: 8) {
            ForEach(garden.zones) { z in
                NavigationLink { ZoneView(zoneID: z.id) } label: { ZoneTile(zone: z) }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier("zone-\(z.name)")
            }
            Button {} label: {
                VStack(spacing: 6) {
                    Image(systemName: "plus").font(.title2)
                    Text("Add zone").font(.subheadline.weight(.semibold))
                    SoonLabel()
                }
                .frame(maxWidth: .infinity, minHeight: 112)
                .overlay(RoundedRectangle(cornerRadius: 22).strokeBorder(Color.dewlyQuiet, style: StrokeStyle(lineWidth: 1.5, dash: [5, 4])))
            }
            .disabled(true)
        }
    }
}

struct ZoneTile: View {
    var zone: Zone
    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            HStack(alignment: .top) {
                ZoneDrop(wetness: zone.wetness, dryLimit: zone.dryLimit)
                Spacer()
                Text("\(zone.wetness) %").font(.subheadline.weight(.semibold)).monospacedDigit()
            }
            Text(zone.name).font(.subheadline.weight(.semibold)).lineLimit(1).minimumScaleFactor(0.8)
            HStack(spacing: 3) {
                if zone.state == .locked { Image(systemName: "lock") }
                Text(zone.status)
            }
            .font(.footnote.weight(zone.state == .dry || zone.state == .watering ? .semibold : .regular))
            .foregroundStyle(zone.state == .dry || zone.state == .watering ? Color.dewlyText : Color.dewlyQuiet)
            .lineLimit(1)
        }
        .padding(12)
        .frame(maxWidth: .infinity, minHeight: 112, alignment: .leading)
        .background(Color.dewlyCard, in: RoundedRectangle(cornerRadius: 22, style: .continuous))
        .foregroundStyle(Color.dewlyText)
    }
}

/// Allowed hours in green, planned watering in white.
struct TonightCard: View {
    var garden: Garden
    var body: some View {
        let total = garden.tonight.reduce(0) { $0 + $1.litres }
        Card {
            HStack {
                Text("Tonight").font(.subheadline.weight(.semibold))
                Spacer()
                Text("\(Format.litres(total)), about \(HandWatering.minutes(for: total)) min")
                    .font(.subheadline).foregroundStyle(Color.dewlyQuiet)
            }
            .padding(.bottom, 8)
            GeometryReader { geo in
                let w: CGFloat = geo.size.width
                let day: CGFloat = 12.0 * 60.0
                ZStack(alignment: .leading) {
                    Capsule().fill(Color.dewlyTrack)
                    Capsule().fill(Color.dewlyAction)
                        .frame(width: w * CGFloat(garden.allowedEnd - garden.allowedStart) * 60.0 / day)
                        .offset(x: w * CGFloat(garden.allowedStart) * 60.0 / day)
                    ForEach(garden.tonight, id: \.zoneID) { p in
                        Capsule().fill(Color.white)
                            .frame(width: max(8, w * CGFloat(HandWatering.minutes(for: p.litres)) / day), height: 14)
                            .offset(x: w * CGFloat(p.startMinute) / day)
                    }
                }
            }
            .frame(height: 28)
            .accessibilityLabel("Allowed from \(garden.allowedStart):00 to \(garden.allowedEnd):00")
            HStack {
                ForEach(["00:00", "04:00", "08:00", "12:00"], id: \.self) { t in
                    Text(t)
                    if t != "12:00" { Spacer() }
                }
            }
            .font(.caption).foregroundStyle(Color.dewlyQuiet).padding(.top, 6)
        }
    }
}

struct WinterCard: View {
    @Environment(GardenStore.self) private var store
    var body: some View {
        Card {
            HStack(spacing: 12) {
                Image(systemName: "lock").foregroundStyle(Color.dewlyAction).font(.title3)
                VStack(alignment: .leading) {
                    Text("Outdoor water locked")
                    Text("Opens after 24 h above 5 °C").font(.subheadline).foregroundStyle(Color.dewlyQuiet)
                }
                Spacer()
                Button("Refill") { Task { await store.setMode(.automatic) } }
                    .buttonStyle(.bordered).buttonBorderShape(.capsule)
            }
        }
    }
}
