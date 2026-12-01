import AppKit
import SwiftUI

// A tiny app with one settings view. Run it to see the window.
let app = NSApplication.shared
let window = NSWindow(contentRect: NSRect(x: 200, y: 200, width: 420, height: 200), styleMask: [.titled, .closable], backing: .buffered, defer: false)
window.contentView = NSHostingView(rootView: SyncSettings(cellular: false, lastSync: nil, now: { Date() }))
window.title = "Settings"
window.makeKeyAndOrderFront(nil)
app.setActivationPolicy(.regular)
app.run()
