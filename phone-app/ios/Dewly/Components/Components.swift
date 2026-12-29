import SwiftUI
import DewlyCore

/// A rounded card on the page background.
struct Card<Content: View>: View {
    @ViewBuilder var content: Content
    var body: some View {
        VStack(alignment: .leading, spacing: 0) { content }
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color.dewlyCard, in: RoundedRectangle(cornerRadius: 24, style: .continuous))
    }
}

/// The water drop from the zone overview.
struct DropShape: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path()
        let w = r.width, h = r.height
        p.move(to: CGPoint(x: r.midX, y: r.minY))
        p.addCurve(to: CGPoint(x: r.minX + w * 0.1, y: r.minY + h * 0.63),
                   control1: CGPoint(x: r.midX, y: r.minY), control2: CGPoint(x: r.minX + w * 0.1, y: r.minY + h * 0.4))
        p.addArc(center: CGPoint(x: r.midX, y: r.minY + h * 0.63), radius: w * 0.4,
                 startAngle: .degrees(180), endAngle: .degrees(0), clockwise: true)
        p.addCurve(to: CGPoint(x: r.midX, y: r.minY),
                   control1: CGPoint(x: r.maxX - w * 0.1, y: r.minY + h * 0.4), control2: CGPoint(x: r.midX, y: r.minY))
        p.closeSubpath()
        return p
    }
}

/// Drop filled to the soil wetness. The line across it is the limit below which the zone gets water.
struct ZoneDrop: View {
    var wetness: Int
    var dryLimit: Int
    var size: CGFloat = 38

    var body: some View {
        GeometryReader { geo in
            let h = geo.size.height
            ZStack(alignment: .bottom) {
                Color.dewlyTrack
                Color.dewlyWater.frame(height: h * CGFloat(wetness) / 100)
                Color.dewlyText.frame(height: 3).offset(y: -h * CGFloat(dryLimit) / 100)
            }
            .clipShape(DropShape())
        }
        .frame(width: size, height: size * 1.2)
        .accessibilityElement()
        .accessibilityLabel("Soil wetness \(wetness) percent, waters below \(dryLimit) percent")
    }
}

/// Horizontal wetness bar with its limit mark, for lists.
struct WetnessBar: View {
    var wetness: Int
    var dryLimit: Int
    var body: some View {
        GeometryReader { geo in
            ZStack(alignment: .leading) {
                Capsule().fill(Color.dewlyTrack)
                Capsule().fill(Color.dewlyWater).frame(width: geo.size.width * CGFloat(wetness) / 100)
                Rectangle().fill(Color.dewlyText).frame(width: 2, height: 16)
                    .offset(x: geo.size.width * CGFloat(dryLimit) / 100)
            }
        }
        .frame(height: 8)
        .accessibilityElement()
        .accessibilityLabel("Soil wetness \(wetness) percent, waters below \(dryLimit) percent")
    }
}

/// The bar above the tabs while water runs. Stop asks nothing.
struct RunningBar: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        if let g = store.garden, let order = g.running, let zone = g.zone(order.zoneID) {
            HStack(spacing: 12) {
                Image(systemName: "drop.fill").foregroundStyle(Color.dewlyWater)
                VStack(alignment: .leading, spacing: 2) {
                    Text(zone.name).font(.subheadline.weight(.semibold))
                    Text("\(Format.litres(order.done.rounded())) of \(Format.litres(order.litres))")
                        .font(.footnote).foregroundStyle(Color.dewlyQuiet).monospacedDigit()
                }
                Spacer()
                Button("Stop") {
                    store.log.tap(.runningBar, "stop", fields: ["zone": "\(order.zoneID)"])
                    Task { await store.stopAll() }
                }
                    .buttonStyle(.borderedProminent)
                    .tint(.dewlyStop)
                    .controlSize(.large)
                    .accessibilityIdentifier("stop")
            }
            .padding(.leading, 18).padding(.trailing, 8).padding(.vertical, 8)
            .background(.regularMaterial, in: Capsule())
            .padding(.horizontal, 16).padding(.bottom, 6)
        }
    }
}

/// Marks a part that is drawn but not built yet.
struct SoonLabel: View {
    var body: some View {
        Text("Soon")
            .font(.caption.weight(.semibold))
            .padding(.horizontal, 8).padding(.vertical, 3)
            .background(Color.dewlyFill, in: Capsule())
            .foregroundStyle(Color.dewlyQuiet)
    }
}

/// A big primary button, at least 44 pt tall.
struct PrimaryButton: View {
    var title: String
    var systemImage: String? = nil
    var role: ButtonRole? = nil
    var action: () -> Void

    var body: some View {
        Button(role: role, action: action) {
            Label {
                Text(title)
            } icon: {
                if let systemImage { Image(systemName: systemImage) }
            }
            .font(.headline)
            .frame(maxWidth: .infinity, minHeight: 52)
        }
        .buttonStyle(.borderedProminent)
        .buttonBorderShape(.capsule)
    }
}
