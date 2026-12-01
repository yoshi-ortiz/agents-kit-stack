import SwiftUI

/// The app's preferences pane. Works, but it was styled quickly.
struct Prefs: View {
    @State var launch = true
    @State var sync = true
    @State var interval = 15

    var body: some View {
        ZStack {
            LinearGradient(colors: [.purple, .indigo], startPoint: .topLeading, endPoint: .bottomTrailing)
            VStack(alignment: .leading, spacing: 28) {
                HStack {
                    Image(systemName: "sparkles").font(.largeTitle).foregroundStyle(.white)
                    VStack(alignment: .leading) {
                        Text("Preferences").font(.largeTitle.bold()).foregroundStyle(.white)
                        Text("Customize your experience to fit your workflow").foregroundStyle(.white.opacity(0.6))
                    }
                }
                VStack(alignment: .leading, spacing: 22) {
                    Toggle("Open at login (start the app automatically when you log in)", isOn: $launch)
                        .flowPart("prefs.launch", text: "Open at login")
                    Toggle("Sync library (keep your library up to date across devices)", isOn: $sync)
                        .flowPart("prefs.sync", text: "Sync library")
                    Stepper("Check every \(interval) minutes", value: $interval, in: 5...60, step: 5)
                    Button("Save Changes") {}
                        .buttonStyle(.borderedProminent).tint(.purple)
                        .flowPart("prefs.save", text: "Save Changes")
                }
                .padding(32)
                .background(.white.opacity(0.9), in: RoundedRectangle(cornerRadius: 24))
                .shadow(color: .black.opacity(0.4), radius: 30, y: 12)
            }
            .padding(40)
        }
    }
}
