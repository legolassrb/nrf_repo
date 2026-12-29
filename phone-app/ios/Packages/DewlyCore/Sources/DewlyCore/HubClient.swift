import Foundation

public enum HubError: Error, Equatable {
    case refused(String)
}

/// The one seam between screens and the hub. Screens never know whether the
/// answer came over Wi-Fi, Bluetooth or Home Assistant.
public protocol HubClient: Sendable {
    func garden() async throws -> Garden
    func history() async throws -> History
    func water(zone: Int, litres: Double) async throws -> Garden
    func stopAll() async throws -> Garden
    func setMode(_ mode: GardenMode) async throws -> Garden
    /// Moves simulated time on. A real hub ignores it.
    func advance(seconds: Double) async -> Garden
}

/// Example situations for checking screens against the renders.
public enum Scenario: String, CaseIterable, Sendable {
    case normal
    case watering
    case winter
    case urgent
    case wifiDown

    public var title: String {
        switch self {
        case .normal: return "Normal day"
        case .watering: return "Water running"
        case .winter: return "Winter"
        case .urgent: return "Urgent fault"
        case .wifiDown: return "Wi-Fi down"
        }
    }
}
