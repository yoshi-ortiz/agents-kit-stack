import SwiftUI

/// The fixture's one surface: sync settings with a switch, a button and a status line.
struct SyncSettings: View {
    @State var cellular: Bool
    @State var lastSync: Date?
    var now: () -> Date

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Sync").font(.title2.bold())
            Toggle("Sync over cellular", isOn: $cellular)
                .flowPart("settings.cellular", text: "Sync over cellular")
            HStack {
                Button("Sync now") { lastSync = now() }
                    .flowPart("settings.sync", text: "Sync now")
                Text(status)
                    .foregroundStyle(.secondary)
                    .flowPart("settings.status", role: .text, text: status)
            }
            Spacer(minLength: 0)
        }
        .padding(20)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(Color(nsColor: .windowBackgroundColor))
    }

    var status: String {
        guard let lastSync else { return "Not synced yet" }
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.timeZone = TimeZone(identifier: "UTC")
        f.dateFormat = "HH:mm"
        return "Last synced \(f.string(from: lastSync))"
    }
}
