import Foundation

/// A simulated hub with the example garden of the renders in phone-app/design.
/// It follows the same rules a real hub must follow.
public actor MockHub: HubClient {
    private var state: Garden
    private let now: () -> Date
    /// Litres per simulated second, so a demo watering takes seconds, not minutes.
    public let demoLitresPerSecond: Double

    public init(scenario: Scenario = .normal, demoLitresPerSecond: Double = 1, now: @escaping @Sendable () -> Date = { Date() }) {
        self.now = now
        self.demoLitresPerSecond = demoLitresPerSecond
        self.state = MockHub.example(scenario, now: now())
    }

    public func garden() async throws -> Garden { state }

    public func history() async throws -> History { MockHub.exampleHistory }

    public func water(zone id: Int, litres: Double) async throws -> Garden {
        guard let zone = state.zone(id) else { throw HubError.refused("No such zone.") }
        if let reason = HandWatering.blockReason(zone, in: state) { throw HubError.refused(reason) }
        let allowed = min(litres, HandWatering.litresLeft(zone))
        state.running = RunningOrder(zoneID: id, litres: allowed, byHand: true)
        update(id) { $0.state = .watering; $0.status = "Watering" }
        state.updated = now()
        return state
    }

    public func stopAll() async throws -> Garden {
        if let order = state.running { finish(order) }
        state.updated = now()
        return state
    }

    public func setMode(_ mode: GardenMode) async throws -> Garden {
        state.mode = mode
        // Stop a running outdoor order first: finishing it marks the zone fine,
        // which must not undo the winter lock below.
        if mode == .winter, let order = state.running, state.zone(order.zoneID)?.isOutdoor == true {
            finish(order)
        }
        for i in state.zones.indices where state.zones[i].isOutdoor {
            if mode == .winter {
                state.zones[i].state = .locked
                state.zones[i].status = "Locked"
            } else if state.zones[i].state == .locked {
                state.zones[i].state = .fine
                state.zones[i].status = "Fine"
            }
        }
        state.updated = now()
        return state
    }

    public func advance(seconds: Double) async -> Garden {
        guard var order = state.running else { return state }
        order.done = min(order.litres, order.done + seconds * demoLitresPerSecond)
        state.running = order
        if order.done >= order.litres { finish(order) }
        return state
    }

    private func finish(_ order: RunningOrder) {
        update(order.zoneID) { z in
            z.litresToday += order.done
            z.lastWater = now()
            z.lastWaterByHand = order.byHand
            z.wetness = min(70, z.wetness + Int(order.done / 2))
            z.state = .fine
            z.status = "Fine"
        }
        state.running = nil
    }

    private func update(_ id: Int, _ change: (inout Zone) -> Void) {
        guard let i = state.zones.firstIndex(where: { $0.id == id }) else { return }
        change(&state.zones[i])
    }

    // MARK: Example data, the same values as the renders

    static func example(_ scenario: Scenario, now: Date) -> Garden {
        var zones = [
            Zone(id: 1, name: "Tomatoes", wetness: 28, dryLimit: 30, lastWater: now.addingTimeInterval(-3 * 86400),
                 state: .dry, status: "Dry, 04:10"),
            Zone(id: 2, name: "Lettuce", wetness: 46, dryLimit: 35, lastWater: now.addingTimeInterval(-86400)),
            Zone(id: 3, name: "Herbs", wetness: 39, dryLimit: 25, litresToday: 6,
                 lastWater: now.addingTimeInterval(-40 * 60), lastWaterByHand: true),
            Zone(id: 4, name: "Front lawn", wetness: 41, dryLimit: 30, dailyLimit: 240,
                 lastWater: now.addingTimeInterval(-2 * 86400)),
            Zone(id: 5, name: "Greenhouse", wetness: 52, dryLimit: 35, lastWater: now.addingTimeInterval(-86400),
                 isOutdoor: false)
        ]
        let jobs = [
            Job(id: 1, kind: .feed, title: "Feed the tomatoes lightly", detail: "Salts are a little low"),
            Job(id: 2, kind: .rinse, title: "Rinse the greenhouse once", detail: "Soil is too salty"),
            Job(id: 3, kind: .cells, title: "Change the cells at lettuce", detail: "Two AA, within a month")
        ]
        let checks = [
            Check(id: 1, area: .garden, name: "Wetness", value: "4 fine, 1 dry until 04:10"),
            Check(id: 2, area: .garden, name: "Soil", value: "2 of 5 need care", isGood: false),
            Check(id: 3, area: .garden, name: "Leaks", value: "None"),
            Check(id: 4, area: .garden, name: "Frost", value: "None expected"),
            Check(id: 5, area: .system, name: "Hub", value: "Online, on mains power"),
            Check(id: 6, area: .system, name: "Valves", value: "All closed"),
            Check(id: 7, area: .system, name: "Nodes, main valves", value: "7 of 7 answer"),
            Check(id: 8, area: .system, name: "Cells", value: "1 of 8 pairs low", isGood: false),
            Check(id: 9, area: .system, name: "Rain forecast", value: "From Home Assistant")
        ]
        var garden = Garden(zones: zones, tonight: [PlannedWatering(zoneID: 1, litres: 24, startMinute: 250)],
                            jobs: jobs, checks: checks, updated: now)
        switch scenario {
        case .normal:
            break
        case .watering:
            garden.running = RunningOrder(zoneID: 1, litres: 24, done: 12, byHand: false)
            zones[0].state = .watering
            zones[0].status = "Watering"
            zones[0].wetness = 31
            garden.zones = zones
        case .winter:
            garden.mode = .winter
            garden.outsideTemperature = -1
            garden.tonight = []
            for i in garden.zones.indices where garden.zones[i].isOutdoor {
                garden.zones[i].state = .locked
                garden.zones[i].status = "Locked"
            }
        case .urgent:
            garden.outsideTemperature = 2
            garden.urgent = UrgentFault(
                title: "Shut the hand tap.",
                detail: "Frost is expected at 02:00 and the outdoor main valve did not confirm that it closed.",
                steps: ["Go to the cellar", "Turn the hand tap until it stops", "Come back here"])
        case .wifiDown:
            garden.link = .bluetooth
        }
        return garden
    }

    static let exampleHistory = History(
        period: "11 to 17 May",
        days: [("Mon", 30.0), ("Tue", 132), ("Wed", 48), ("Thu", 18), ("Fri", 24), ("Sat", 156), ("Sun", 12)]
            .map { History.Day(label: $0.0, litres: $0.1) },
        byZone: [("Front lawn", 240), ("Greenhouse", 84), ("Tomatoes", 48), ("Lettuce", 36), ("Herbs", 12)])
}
