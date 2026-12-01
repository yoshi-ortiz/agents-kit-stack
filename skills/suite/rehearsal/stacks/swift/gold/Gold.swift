// Gold examples for the swift stack: the quality bar a new macOS surface is held beside.
// Each view uses only system components, fixed fixture content and the system's own spacing.
// Render them with gold.journey (see stacks/swift/gold.md) and compare your surface at the same size.
#if DEBUG || FLOW_STAGE
import SwiftUI

/// A settings pane: grouped form, one control per row, a footer that explains the one setting that
/// needs it, nothing else worded.
struct GoldSettings: View {
    @State private var launch = true
    @State private var sync = true
    @State private var interval = 15
    @State private var appearance = 0

    var body: some View {
        Form {
            Section {
                Toggle("Open at login", isOn: $launch)
                Picker("Appearance", selection: $appearance) {
                    Text("System").tag(0)
                    Text("Light").tag(1)
                    Text("Dark").tag(2)
                }
            }
            Section {
                Toggle("Sync library", isOn: $sync)
                Picker("Check every", selection: $interval) {
                    Text("5 minutes").tag(5)
                    Text("15 minutes").tag(15)
                    Text("Hour").tag(60)
                }
                .disabled(!sync)
            } footer: {
                Text("Syncing uses about 2 MB a day.")
                    .foregroundStyle(.secondary)
            }
        }
        .formStyle(.grouped)
    }
}

/// A list and detail: one selected row, secondary text only for the date, one detail pane.
/// It uses the window background, not a sidebar material: materials have nothing behind them
/// in a headless frame (stacks/swift/gold.md).
struct GoldList: View {
    @State private var item: Int? = 1
    let items = ["Quarterly review", "Design sync notes", "Travel receipts", "Offsite agenda"]

    var body: some View {
        HStack(spacing: 0) {
            List(selection: $item) {
                ForEach(items.indices, id: \.self) { i in
                    VStack(alignment: .leading, spacing: 2) {
                        Text(items[i]).font(.headline)
                        Text("Nov \(28 - i)").font(.subheadline).foregroundStyle(.secondary)
                    }
                    .padding(.vertical, 4)
                    .tag(i)
                }
            }
            .listStyle(.inset)
            .frame(width: 240)
            Divider()
            VStack(alignment: .leading, spacing: 8) {
                Text(items[item ?? 0]).font(.title2.bold())
                Text("Nov 27 · 3 attachments").foregroundStyle(.secondary)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
            .padding(20)
        }
        .background(Color(nsColor: .windowBackgroundColor))
    }
}

/// An empty state: the system's own component, one sentence of cause, one action.
struct GoldEmpty: View {
    var body: some View {
        ContentUnavailableView {
            Label("No Recordings", systemImage: "waveform")
        } description: {
            Text("Recordings you make appear here.")
        } actions: {
            Button("New Recording") {}
                .buttonStyle(.borderedProminent)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color(nsColor: .windowBackgroundColor))
    }
}

/// A menu bar panel: compact rows at a 320 pt width, status as a word not a color, one footer action.
struct GoldPanel: View {
    let rows = [("Wi-Fi", "wifi", "Home"), ("Bluetooth", "dot.radiowaves.left.and.right", "2 devices"), ("Battery", "battery.75percent", "76%")]

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Text("Status").font(.headline).padding(.horizontal, 14).padding(.top, 12).padding(.bottom, 6)
            ForEach(rows, id: \.0) { name, symbol, value in
                HStack(spacing: 10) {
                    Image(systemName: symbol).frame(width: 20).foregroundStyle(.secondary)
                    Text(name)
                    Spacer()
                    Text(value).foregroundStyle(.secondary)
                }
                .padding(.horizontal, 14)
                .frame(height: 30)
            }
            Divider().padding(.top, 6)
            Button("Open Settings…") {}
                .buttonStyle(.plain)
                .padding(.horizontal, 14)
                .frame(height: 34)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(Color(nsColor: .windowBackgroundColor))
    }
}

/// A destructive confirmation: the consequence in one sentence, Cancel as default, the destructive
/// action named by its verb.
struct GoldConfirm: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Image(systemName: "trash").font(.system(size: 28)).foregroundStyle(.red)
            Text("Delete 3 recordings?").font(.headline)
            Text("They are removed from this Mac and from iCloud. This can't be undone.")
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            HStack {
                Spacer()
                Button("Cancel", role: .cancel) {}.keyboardShortcut(.defaultAction)
                Button("Delete", role: .destructive) {}
            }
            .padding(.top, 4)
        }
        .padding(20)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(Color(nsColor: .windowBackgroundColor))
    }
}

enum GoldSurfaces {
    static func register() {
        FlowStage.surface("gold.settings") { _ in AnyView(GoldSettings()) }
        FlowStage.surface("gold.list") { _ in AnyView(GoldList()) }
        FlowStage.surface("gold.empty") { _ in AnyView(GoldEmpty()) }
        FlowStage.surface("gold.panel") { _ in AnyView(GoldPanel()) }
        FlowStage.surface("gold.confirm") { _ in AnyView(GoldConfirm()) }
    }
}
#endif
