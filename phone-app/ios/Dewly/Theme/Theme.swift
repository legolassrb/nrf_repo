import SwiftUI

/// Colours from phone-app/guidelines/look.md, light and dark.
extension Color {
    static let dewlyBackground = Color(light: 0xF3F8F5, dark: 0x0A1B1D)
    static let dewlyCard = Color(light: 0xFFFFFF, dark: 0x15312F)
    static let dewlyText = Color(light: 0x10292B, dark: 0xEFF7F4)
    static let dewlyQuiet = Color(light: 0x4C6361, dark: 0xA9C3BD)
    static let dewlyAction = Color(light: 0x2C7A4B, dark: 0x8CCB69)
    static let dewlyFill = Color(light: 0xE6F0EB, dark: 0x1F3F3C)
    static let dewlyWater = Color(light: 0x2E9BC0, dark: 0x4DB5D8)
    static let dewlyTrack = Color(light: 0xDDEBE6, dark: 0x2A4A48)
    static let dewlyJob = Color(light: 0x7A4300, dark: 0xFFC582)
    static let dewlyJobFill = Color(light: 0xFFE9CC, dark: 0x4A3414)
    static let dewlyStop = Color(light: 0xB3261E, dark: 0xFF8A7E)

    init(light: UInt32, dark: UInt32) {
        self.init(uiColor: UIColor { traits in
            let v = traits.userInterfaceStyle == .dark ? dark : light
            return UIColor(red: CGFloat((v >> 16) & 0xFF) / 255,
                           green: CGFloat((v >> 8) & 0xFF) / 255,
                           blue: CGFloat(v & 0xFF) / 255, alpha: 1)
        })
    }
}

extension Font {
    /// Headlines. Gabarito is not bundled yet (engineering rules, WP A2); rounded system type stands in.
    static func dewlyHeadline(_ size: CGFloat = 30) -> Font {
        .system(size: size, weight: .bold, design: .rounded)
    }
}
