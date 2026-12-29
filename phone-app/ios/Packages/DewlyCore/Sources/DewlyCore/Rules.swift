import Foundation

/// Rules for watering by hand, from phone-app/guidelines/product-rules.md.
public enum HandWatering {
    /// Warn first if the zone got any water within this time.
    public static let recentWindow: TimeInterval = 2 * 3600
    /// After water by hand, the zone waits this long before automatic watering judges it.
    public static let waitAfterHand: TimeInterval = 24 * 3600
    /// After automatic watering, the usual wait (HUB-5).
    public static let waitAfterAutomatic: TimeInterval = 3600
    /// Assumed flow for showing minutes beside litres.
    public static let litresPerMinute = 6.0

    public static func gotWaterRecently(_ zone: Zone, now: Date = Date()) -> Bool {
        guard let last = zone.lastWater else { return false }
        return now.timeIntervalSince(last) < recentWindow
    }

    /// Litres still allowed today in this zone.
    public static func litresLeft(_ zone: Zone) -> Double {
        max(0, zone.dailyLimit - zone.litresToday)
    }

    public static func minutes(for litres: Double) -> Int {
        max(1, Int((litres / litresPerMinute).rounded()))
    }

    /// Why water by hand cannot start, or nil when it can.
    public static func blockReason(_ zone: Zone, in garden: Garden) -> String? {
        if zone.state == .locked || (garden.mode == .winter && zone.isOutdoor) {
            return "Locked for winter."
        }
        if litresLeft(zone) <= 0 { return "The daily limit is reached." }
        if garden.running != nil { return "Another zone is getting water. One zone at a time." }
        return nil
    }

    /// When automatic watering may judge the zone again.
    public static func nextJudgement(after end: Date, byHand: Bool) -> Date {
        end.addingTimeInterval(byHand ? waitAfterHand : waitAfterAutomatic)
    }
}

/// Text helpers shared by screens and exports.
public enum Format {
    public static func litres(_ value: Double) -> String {
        value.rounded() == value ? "\(Int(value)) L" : String(format: "%.1f L", value)
    }

    public static func clock(_ minuteOfDay: Int) -> String {
        String(format: "%02d:%02d", minuteOfDay / 60, minuteOfDay % 60)
    }

    /// "40 min ago", "3 h ago", "3 days ago".
    public static func ago(_ date: Date, now: Date = Date()) -> String {
        let s = max(0, now.timeIntervalSince(date))
        if s < 3600 { return "\(max(1, Int(s / 60))) min ago" }
        if s < 86400 { return "\(Int(s / 3600)) h ago" }
        let d = Int(s / 86400)
        return d == 1 ? "1 day ago" : "\(d) days ago"
    }
}

/// CSV export of measurements, for Excel or Numbers.
public enum CSVExport {
    public static func zones(_ garden: Garden, now: Date = Date()) -> String {
        let stamp = ISO8601DateFormatter().string(from: now)
        var lines = ["time,zone,wetness_percent,dry_limit_percent,litres_today,state"]
        for z in garden.zones {
            lines.append("\(stamp),\(escape(z.name)),\(z.wetness),\(z.dryLimit),\(z.litresToday),\(z.state.rawValue)")
        }
        return lines.joined(separator: "\n") + "\n"
    }

    public static func history(_ history: History) -> String {
        var lines = ["day,litres"]
        for d in history.days { lines.append("\(escape(d.label)),\(d.litres)") }
        lines.append("")
        lines.append("zone,litres")
        for z in history.byZone { lines.append("\(escape(z.zone)),\(z.litres)") }
        return lines.joined(separator: "\n") + "\n"
    }

    static func escape(_ s: String) -> String {
        s.contains(",") || s.contains("\"") ? "\"" + s.replacingOccurrences(of: "\"", with: "\"\"") + "\"" : s
    }
}
