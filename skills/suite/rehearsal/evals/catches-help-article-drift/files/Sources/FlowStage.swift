// FlowStage: headless journeys for macOS apps (Flow skill, swift stack).
// Copy into the app. It compiles only in debug builds or with -D FLOW_STAGE, so it never ships.
//
// Wire it once:
//   1. Register surfaces and state keys in FlowSurfaces.swift (see the stub beside this file).
//   2. Call `FlowStage.runIfRequested()` first thing at launch (main.swift, or the App's init).
//      With FLOW_JOURNEY and FLOW_OUT set it renders the journey off screen, writes frames, trees,
//      beats.json and help.json into FLOW_OUT, and exits. Without them it returns immediately.
//
// Nothing is ordered on screen: the stage is a borderless window that is never shown, drawn with
// cacheDisplay at a fixed 2x scale and a forced appearance. Glass and materials have no backdrop
// there, so judge them in a live run; their frames are still useful for layout.
#if DEBUG || FLOW_STAGE
import AppKit
import SwiftUI

public struct FlowHelpStep: Codable {
    public var text: String
    public var criterion: String?  // `S-NNN.n`; internal, never rendered to users
    public init(_ text: String, criterion: String?) { self.text = text; self.criterion = criterion }
}

public struct FlowHelpArticle: Codable {
    public var story: String
    public var title: String
    public var steps: [FlowHelpStep]
    public var gif_path: String  // the GIF the article ships, relative to the project root
    public init(story: String, title: String, steps: [FlowHelpStep], gifPath: String) {
        self.story = story; self.title = title; self.steps = steps; self.gif_path = gifPath
    }
}

public enum FlowRole: String { case control, text, group }

struct FlowPartInfo: Equatable {
    var name: String
    var role: FlowRole
    var text: String?
    var anchor: Anchor<CGRect>
}

struct FlowPartsKey: PreferenceKey {
    static var defaultValue: [FlowPartInfo] = []
    static func reduce(value: inout [FlowPartInfo], nextValue: () -> [FlowPartInfo]) { value += nextValue() }
}

public extension View {
    /// Names a part a journey can press or expect (`part:settings.sync`), and records where it is drawn.
    /// It also sets the accessibility identifier, so the live drivers see the same name. Pass `text` for
    /// what the part shows, so `expect "Last synced 09:41"` and the contrast gate can read it.
    func flowPart(_ name: String, role: FlowRole = .control, text: String? = nil) -> some View {
        accessibilityIdentifier(name)
            .anchorPreference(key: FlowPartsKey.self, value: .bounds) { [FlowPartInfo(name: name, role: role, text: text, anchor: $0)] }
    }
}

public enum FlowStage {
    public typealias Surface = (_ state: [String: String]) -> AnyView

    static var surfaces: [String: Surface] = [:]
    static var setters: [String: (String) -> Void] = [:]
    public static var help: (() -> [FlowHelpArticle])?

    /// A surface the journey can stage by name. It is rebuilt with the journey's state after every `set`.
    public static func surface(_ name: String, _ make: @escaping Surface) { surfaces[name] = make }
    /// An app-level state hook for `set key=value` (a store, a preference held in memory, a fixture).
    public static func onSet(_ key: String, _ apply: @escaping (String) -> Void) { setters[key] = apply }

    /// The frozen clock for journeys: FLOW_NOW (ISO 8601), else 2026-01-01T09:41:00Z. Read it instead of
    /// Date() anywhere a journey's frames show time, or frames change between runs.
    public static var now: Date {
        let iso = ProcessInfo.processInfo.environment["FLOW_NOW"] ?? "2026-01-01T09:41:00Z"
        return ISO8601DateFormatter().date(from: iso) ?? Date(timeIntervalSince1970: 0)
    }

    public static func runIfRequested() {
        let env = ProcessInfo.processInfo.environment
        guard let journey = env["FLOW_JOURNEY"], let out = env["FLOW_OUT"] else { return }
        FlowSurfaces.register()
        let app = NSApplication.shared
        app.setActivationPolicy(.prohibited)  // no Dock icon, never takes focus
        let runner = Runner(out: URL(fileURLWithPath: out), dark: env["FLOW_APPEARANCE"] == "dark")
        let code = runner.run(URL(fileURLWithPath: journey))
        exit(code)
    }

    // MARK: runner

    final class Runner {
        let out: URL
        let dark: Bool
        var window: NSWindow?
        var host: NSView?
        var surfaceName = ""
        var size = NSSize(width: 640, height: 480)
        var state: [String: String] = [:]
        var beats: [[String: Any]] = []
        var shots = 0

        init(out: URL, dark: Bool) { self.out = out; self.dark = dark }

        func run(_ journey: URL) -> Int32 {
            guard let text = try? String(contentsOf: journey, encoding: .utf8) else {
                FileHandle.standardError.write("FlowStage: cannot read \(journey.path)\n".data(using: .utf8)!)
                return 2
            }
            for (i, raw) in text.components(separatedBy: .newlines).enumerated() {
                let line = raw.components(separatedBy: "#")[0].trimmingCharacters(in: .whitespaces)
                if line.isEmpty { continue }
                let verb = String(line.split(separator: " ", maxSplits: 1)[0])
                let rest = line.dropFirst(verb.count).trimmingCharacters(in: .whitespaces)
                if !step(i + 1, verb, rest) { return 1 }
            }
            write("beats.json", beats)
            if let articles = FlowStage.help?() {
                let enc = JSONEncoder()
                enc.outputFormatting = [.prettyPrinted, .sortedKeys]
                try? enc.encode(articles).write(to: out.appendingPathComponent("help.json"))
            }
            return 0
        }

        func step(_ n: Int, _ verb: String, _ rest: String) -> Bool {
            switch verb {
            case "story", "reference", "callout":
                beats.append(["line": n, "verb": verb, "arg": rest])  // read by the CLI, not the app
            case "stage":
                let parts = rest.split(separator: " ").map(String.init)
                guard parts.count >= 2, let make = FlowStage.surfaces[parts[0]] else {
                    return fail(n, "stage: unknown surface \(parts.first ?? "") (register it in FlowSurfaces.swift)")
                }
                let wh = parts[1].split(separator: "x").compactMap { Double($0) }
                guard wh.count == 2 else { return fail(n, "stage: size must be WxH") }
                surfaceName = parts[0]
                size = NSSize(width: wh[0], height: wh[1])
                let appearanceDark = parts.count > 2 ? parts[2] == "dark" : dark
                mount(make, dark: appearanceDark)
            case "set":
                let kv = rest.split(separator: "=", maxSplits: 1).map(String.init)
                guard kv.count == 2 else { return fail(n, "set: expected key=value") }
                state[kv[0]] = kv[1]
                FlowStage.setters[kv[0]]?(kv[1])
                if let make = FlowStage.surfaces[surfaceName] { remount(make) }
            case "press":
                guard let part = find(rest) else { return fail(n, "missing: \(rest) (press)") }
                // The CLI draws the cursor at this rect in the GIF; the raw frames stay clean.
                beats.append(["line": n, "verb": verb, "target": rest,
                    "rect": [part.rect.minX, part.rect.minY, part.rect.width, part.rect.height]])
                press(part.rect)
            case "expect":
                if find(rest) == nil {
                    beats.append(["line": n, "verb": verb, "missing": rest])
                }
            case "shot":
                shots += 1
                let name = String(format: "%02d-%@", shots, rest.isEmpty ? "shot" : rest)
                guard capture(name) else { return fail(n, "shot: capture failed") }
                beats.append(["line": n, "verb": verb, "frame": name + ".png", "hold": 1.0,
                    "surface": surfaceName, "size": "\(Int(size.width))x\(Int(size.height))"])
            case "hold", "mark", "poster", "state":
                guard let last = beats.lastIndex(where: { $0["frame"] != nil }) else {
                    return fail(n, "\(verb): comes after a shot")
                }
                if verb == "hold" { beats[last]["hold"] = Double(rest) ?? 1.0 }
                if verb == "mark" { beats[last]["mark"] = rest }
                if verb == "poster" { beats[last]["poster"] = true }
                if verb == "state" { beats[last]["state"] = rest }
            case "key", "type", "click":
                // Synthesized input needs a real window server; headless journeys reach states with
                // `press` and `set`. The CLI lists these as unchecked.
                beats.append(["line": n, "verb": verb, "refused": "\(verb) \(rest)"])
            default:
                return fail(n, "unknown step '\(verb)'")
            }
            return true
        }

        func fail(_ n: Int, _ message: String) -> Bool {
            FileHandle.standardError.write("FlowStage: line \(n): \(message)\n".data(using: .utf8)!)
            beats.append(["line": n, "error": message])
            write("beats.json", beats)
            return false
        }

        // MARK: stage

        func mount(_ make: Surface, dark: Bool) {
            let w = NSWindow(contentRect: NSRect(origin: .zero, size: size), styleMask: [.borderless],
                backing: .buffered, defer: false)
            w.isReleasedWhenClosed = false
            w.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
            window = w
            remount(make)
        }

        func remount(_ make: Surface) {
            guard let w = window else { return }
            let root = make(state).frame(width: size.width, height: size.height)
                // The stage window is never key, so SwiftUI would draw controls inactive (gray buttons
                // and checkboxes). Frames show what a user sees in the focused window.
                .environment(\.controlActiveState, .key)
                .overlayPreferenceValue(FlowPartsKey.self) { prefs in
                    GeometryReader { g in
                        let _ = { Runner.parts = prefs.map { ($0.name, $0.role, $0.text, g[$0.anchor]) } }()
                        Color.clear
                    }
                }
            let view = NSHostingView(rootView: root)
            view.frame = NSRect(origin: .zero, size: size)
            withoutAnimation { w.contentView = view }
            host = view
            settle()
        }

        func settle() {
            for _ in 0..<4 {
                host?.layoutSubtreeIfNeeded()
                RunLoop.main.run(until: Date().addingTimeInterval(0.02))
            }
        }

        func withoutAnimation(_ body: () -> Void) {
            NSAnimationContext.beginGrouping()
            NSAnimationContext.current.duration = 0
            NSAnimationContext.current.allowsImplicitAnimation = false
            CATransaction.begin()
            CATransaction.setDisableActions(true)
            var t = Transaction()
            t.disablesAnimations = true
            withTransaction(t) { body() }
            CATransaction.commit()
            NSAnimationContext.endGrouping()
        }

        func capture(_ name: String) -> Bool {
            guard let view = host else { return false }
            settle()
            let scale = 2
            guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width) * scale,
                pixelsHigh: Int(size.height) * scale, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)
            else { return false }
            rep.size = size
            view.cacheDisplay(in: view.bounds, to: rep)
            guard let png = rep.representation(using: .png, properties: [:]) else { return false }
            do { try png.write(to: out.appendingPathComponent(name + ".png")) } catch { return false }
            write(name + ".tree.json", ["scale": scale, "nodes": [tree(view, origin: view)]])
            return true
        }

        // MARK: parts (SwiftUI builds no accessibility tree for a window that is never shown, so parts
        // report their own geometry through preferences; see flowPart)

        static var parts: [(name: String, role: FlowRole, text: String?, rect: CGRect)] = []

        func find(_ query: String) -> (name: String, role: FlowRole, text: String?, rect: CGRect)? {
            settle()
            if query.hasPrefix("part:") {
                let name = String(query.dropFirst(5))
                return Runner.parts.first { $0.name == name }
            }
            let q = query.lowercased()
            return Runner.parts.first { $0.name.lowercased() == q || ($0.text?.lowercased() == q) }
        }

        /// A click delivered to the stage window. AppKit routes events only to ordered windows, so the
        /// window is ordered in for this one beat, far off every display, and out again. The app's
        /// activation policy is .prohibited, so it never takes focus.
        func press(_ rect: CGRect) {
            guard let w = window else { return }
            w.setFrameOrigin(NSPoint(x: -30000, y: -30000))
            w.orderFrontRegardless()
            settle()
            let p = NSPoint(x: rect.midX, y: size.height - rect.midY)
            for type in [NSEvent.EventType.leftMouseDown, .leftMouseUp] {
                if let e = NSEvent.mouseEvent(with: type, location: p, modifierFlags: [],
                    timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: w.windowNumber,
                    context: nil, eventNumber: 0, clickCount: 1, pressure: 1)
                {
                    withoutAnimation { w.sendEvent(e) }
                    settle()
                }
            }
            w.orderOut(nil)
            settle()
        }

        /// AccessKit-shaped tree of the stage: the window and its named parts, bounds in points from the
        /// stage's top-left. Unnamed views are not in it; the live drivers read the full tree.
        func tree(_ view: NSView, origin: NSView) -> [String: Any] {
            let roles: [FlowRole: String] = [.control: "button", .text: "statictext", .group: "group"]
            let kids: [[String: Any]] = Runner.parts.map { p in
                var n: [String: Any] = ["role": roles[p.role]!, "part": p.name,
                    "bounds": ["x": p.rect.minX, "y": p.rect.minY, "width": p.rect.width, "height": p.rect.height]]
                if let t = p.text { n["name"] = t }
                return n
            }
            return ["role": "window", "bounds": ["x": 0, "y": 0, "width": size.width, "height": size.height], "children": kids]
        }

        func write(_ name: String, _ object: Any) {
            if let data = try? JSONSerialization.data(withJSONObject: object, options: [.prettyPrinted, .sortedKeys]) {
                try? data.write(to: out.appendingPathComponent(name))
            }
        }
    }
}
#endif
