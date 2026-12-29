import SwiftUI
import DewlyCore

/// Urgent fault: what to do now, step by step.
struct UrgentView: View {
    @Environment(GardenStore.self) private var store

    var body: some View {
        if let fault = store.garden?.urgent {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    Image(systemName: "exclamationmark.triangle").font(.system(size: 44)).foregroundStyle(Color.dewlyStop)
                        .accessibilityHidden(true)
                    Text(fault.title).font(.dewlyHeadline(38))
                    Text(fault.detail).foregroundStyle(Color.dewlyQuiet)
                    Card {
                        ForEach(Array(fault.steps.enumerated()), id: \.offset) { i, step in
                            HStack(spacing: 12) {
                                Text("\(i + 1)").font(.headline).foregroundStyle(Color.white)
                                    .frame(width: 30, height: 30).background(Color.dewlyAction, in: Circle())
                                Text(step)
                            }
                            .padding(.vertical, 8)
                            if i < fault.steps.count - 1 { Divider() }
                        }
                    }
                }
                .padding(16)
            }
            .safeAreaInset(edge: .bottom) {
                PrimaryButton(title: "I have shut it") {
                    store.log.tap(.urgent, "urgent-done")
                    store.confirmUrgentHandled()
                }
                    .padding(16)
                    .accessibilityIdentifier("urgent-done")
            }
            .background(Color.dewlyBackground)
            .logScreen(.urgent, "urgent")
        }
    }
}
