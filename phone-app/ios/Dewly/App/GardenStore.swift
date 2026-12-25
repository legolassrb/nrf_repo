import SwiftUI
import DewlyCore

/// Holds what the screens show and sends every wish to the hub.
/// The hub decides; the store only shows what it answered.
@MainActor
@Observable
final class GardenStore {
    private(set) var garden: Garden?
    private(set) var history: History?
    private(set) var scenario: Scenario
    var message: String?

    private var hub: HubClient
    private var ticker: Task<Void, Never>?

    init(scenario: Scenario = .normal) {
        self.scenario = scenario
        self.hub = MockHub(scenario: scenario)
    }

    func load() async {
        do {
            garden = try await hub.garden()
            history = try await hub.history()
            startTickerIfRunning()
        } catch {
            message = "The hub did not answer."
        }
    }

    /// Switches the simulated hub to another example, for checking screens.
    func use(_ scenario: Scenario) async {
        ticker?.cancel()
        self.scenario = scenario
        hub = MockHub(scenario: scenario)
        await load()
    }

    func water(zone: Int, litres: Double) async {
        await send { try await $0.water(zone: zone, litres: litres) }
    }

    func stopAll() async {
        await send { try await $0.stopAll() }
    }

    func setMode(_ mode: GardenMode) async {
        await send { try await $0.setMode(mode) }
    }

    func confirmUrgentHandled() {
        // The real hub clears the fault once the flow is zero. The demo goes back to a normal day.
        Task { await use(.normal) }
    }

    private func send(_ call: (HubClient) async throws -> Garden) async {
        do {
            garden = try await call(hub)
            message = nil
            startTickerIfRunning()
        } catch HubError.refused(let reason) {
            message = reason
        } catch {
            message = "The hub did not answer."
        }
    }

    private func startTickerIfRunning() {
        guard garden?.running != nil else { return }
        ticker?.cancel()
        let hub = self.hub
        ticker = Task { [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(for: .seconds(1))
                let g = await hub.advance(seconds: 1)
                guard let self, !Task.isCancelled else { return }
                self.garden = g
                if g.running == nil { return }
            }
        }
    }
}
