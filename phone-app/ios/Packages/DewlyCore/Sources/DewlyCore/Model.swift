import Foundation

/// What a zone is doing right now, as the hub reports it.
public enum ZoneState: String, Equatable, Sendable {
    case fine
    case dry
    case watering
    case locked
}

/// One bed, lawn part or greenhouse, with its own node and valve.
public struct Zone: Identifiable, Equatable, Sendable {
    public let id: Int
    public var name: String
    /// Soil wetness in percent.
    public var wetness: Int
    /// The zone gets water below this wetness, in percent.
    public var dryLimit: Int
    /// Most litres this zone may get in one day.
    public var dailyLimit: Double
    public var litresToday: Double
    public var lastWater: Date?
    public var lastWaterByHand: Bool
    /// Outdoor zones lock in winter; the greenhouse keeps running.
    public var isOutdoor: Bool
    public var state: ZoneState
    /// Short line under the name, such as "Dry, 04:10".
    public var status: String

    public init(id: Int, name: String, wetness: Int, dryLimit: Int, dailyLimit: Double = 40,
                litresToday: Double = 0, lastWater: Date? = nil, lastWaterByHand: Bool = false,
                isOutdoor: Bool = true, state: ZoneState = .fine, status: String = "Fine") {
        self.id = id
        self.name = name
        self.wetness = wetness
        self.dryLimit = dryLimit
        self.dailyLimit = dailyLimit
        self.litresToday = litresToday
        self.lastWater = lastWater
        self.lastWaterByHand = lastWaterByHand
        self.isOutdoor = isOutdoor
        self.state = state
        self.status = status
    }
}

public enum GardenMode: Equatable, Sendable {
    case automatic
    case pause(days: Int)
    case holiday
    case winter

    public var title: String {
        switch self {
        case .automatic: return "Automatic"
        case .pause: return "Pause"
        case .holiday: return "Holiday"
        case .winter: return "Winter"
        }
    }
}

/// How the app reaches the hub at this moment.
public enum HubLink: String, Equatable, Sendable {
    case wifi = "At home"
    case bluetooth = "Bluetooth"
    case homeAssistant = "Away"
}

public enum HealthLevel: Equatable, Sendable {
    case healthy
    case smallJobs(Int)
    case actNow

    public var title: String {
        switch self {
        case .healthy, .smallJobs: return "Healthy"
        case .actNow: return "Act now"
        }
    }
}

/// A small job for the user, shown first in the health report.
public struct Job: Identifiable, Equatable, Sendable {
    public enum Kind: String, Sendable { case feed, rinse, cells }
    public let id: Int
    public var kind: Kind
    public var title: String
    public var detail: String

    public init(id: Int, kind: Kind, title: String, detail: String) {
        self.id = id
        self.kind = kind
        self.title = title
        self.detail = detail
    }
}

/// One line of the health report.
public struct Check: Identifiable, Equatable, Sendable {
    public enum Area: String, Sendable { case garden, system }
    public let id: Int
    public var area: Area
    public var name: String
    public var value: String
    public var isGood: Bool

    public init(id: Int, area: Area, name: String, value: String, isGood: Bool = true) {
        self.id = id
        self.area = area
        self.name = name
        self.value = value
        self.isGood = isGood
    }
}

/// A fault that must interrupt the user.
public struct UrgentFault: Equatable, Sendable {
    public var title: String
    public var detail: String
    public var steps: [String]

    public init(title: String, detail: String, steps: [String]) {
        self.title = title
        self.detail = detail
        self.steps = steps
    }
}

/// An order the hub is carrying out now.
public struct RunningOrder: Equatable, Sendable {
    public var zoneID: Int
    public var litres: Double
    public var done: Double
    public var byHand: Bool

    public init(zoneID: Int, litres: Double, done: Double = 0, byHand: Bool) {
        self.zoneID = zoneID
        self.litres = litres
        self.done = done
        self.byHand = byHand
    }

    public var fraction: Double { litres > 0 ? min(1, done / litres) : 1 }
}

/// Watering the hub plans inside tonight's allowed hours.
public struct PlannedWatering: Equatable, Sendable {
    public var zoneID: Int
    public var litres: Double
    /// Minutes after midnight.
    public var startMinute: Int

    public init(zoneID: Int, litres: Double, startMinute: Int) {
        self.zoneID = zoneID
        self.litres = litres
        self.startMinute = startMinute
    }
}

/// Everything the app shows about one garden.
public struct Garden: Equatable, Sendable {
    public var zones: [Zone]
    public var mode: GardenMode
    public var link: HubLink
    /// Allowed watering hours, as hours after midnight.
    public var allowedStart: Int
    public var allowedEnd: Int
    public var gardenLimitPerDay: Double
    public var outsideTemperature: Double
    public var tonight: [PlannedWatering]
    public var jobs: [Job]
    public var checks: [Check]
    public var running: RunningOrder?
    public var urgent: UrgentFault?
    /// When the hub last answered.
    public var updated: Date

    public init(zones: [Zone], mode: GardenMode = .automatic, link: HubLink = .wifi,
                allowedStart: Int = 4, allowedEnd: Int = 8, gardenLimitPerDay: Double = 600,
                outsideTemperature: Double = 12, tonight: [PlannedWatering] = [], jobs: [Job] = [],
                checks: [Check] = [], running: RunningOrder? = nil, urgent: UrgentFault? = nil,
                updated: Date = Date()) {
        self.zones = zones
        self.mode = mode
        self.link = link
        self.allowedStart = allowedStart
        self.allowedEnd = allowedEnd
        self.gardenLimitPerDay = gardenLimitPerDay
        self.outsideTemperature = outsideTemperature
        self.tonight = tonight
        self.jobs = jobs
        self.checks = checks
        self.running = running
        self.urgent = urgent
        self.updated = updated
    }

    public func zone(_ id: Int) -> Zone? { zones.first { $0.id == id } }

    /// Health is a word with reasons, never a score.
    public var health: HealthLevel {
        if urgent != nil { return .actNow }
        return jobs.isEmpty ? .healthy : .smallJobs(jobs.count)
    }

    /// The one sentence at the top of the Garden screen.
    public var headline: String {
        if let urgent { return urgent.title }
        if let running, let z = zone(running.zoneID) { return "\(z.name) is getting water." }
        if mode == .winter { return "Pipes are empty. See you in spring." }
        return "Your garden is healthy."
    }
}

/// Litres per day and per zone, as the hub keeps them.
public struct History: Equatable, Sendable {
    public struct Day: Identifiable, Equatable, Sendable {
        public var id: String { label }
        public var label: String
        public var litres: Double
        public init(label: String, litres: Double) {
            self.label = label
            self.litres = litres
        }
    }

    public var period: String
    public var days: [Day]
    public var byZone: [(zone: String, litres: Double)]

    public init(period: String, days: [Day], byZone: [(zone: String, litres: Double)]) {
        self.period = period
        self.days = days
        self.byZone = byZone
    }

    public var total: Double { days.reduce(0) { $0 + $1.litres } }

    public static func == (a: History, b: History) -> Bool {
        a.period == b.period && a.days == b.days
            && a.byZone.map(\.zone) == b.byZone.map(\.zone)
            && a.byZone.map(\.litres) == b.byZone.map(\.litres)
    }
}
