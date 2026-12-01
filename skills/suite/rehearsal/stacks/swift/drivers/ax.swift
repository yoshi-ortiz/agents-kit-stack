// flow-ax: read and drive a running macOS app through the Accessibility API.
//
//   flow-ax windows <pid>                      CG windows of the process as JSON
//   flow-ax window <pid> [title]               id of the largest on-screen window
//   flow-ax bounds <pid> [title]               its screen rect as x,y,w,h
//   flow-ax dump <pid>                         AX tree (windows + menu bar extras) as JSON
//   flow-ax press <pid> <query>                AXPress the first element matching query
//   flow-ax find <pid> <query>                 exit 0 when an element matches
//   flow-ax key <pid> <combo>                  key combo posted to the process, no focus change
//   flow-ax type <pid> <text>                  text posted to the process, no focus change
//   flow-ax click <pid> <x,y> [window-query]   synthesized click, window-relative points (moves the pointer)
//   flow-ax gate <tree.json> [--expect q]... [--min-target n] [--inset n]
//
// Query: `id:foo`, `title:Save`, `label:Close`, `role:AXButton`, `extra` (first menu bar extra),
// or bare text matched case-insensitively against title, label, identifier and value.
// Needs Accessibility (and Screen Recording for window titles) granted to the terminal.
import AppKit
import ApplicationServices

struct Node: Codable {
    var role: String
    var subrole: String?
    var title: String?
    var label: String?
    var help: String?
    var identifier: String?
    var value: String?
    var enabled: Bool?
    var frame: [Double]?
    var children: [Node]
}

func fail(_ message: String, code: Int32 = 2) -> Never {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
    exit(code)
}

func attr(_ e: AXUIElement, _ name: String) -> CFTypeRef? {
    var v: CFTypeRef?
    return AXUIElementCopyAttributeValue(e, name as CFString, &v) == .success ? v : nil
}

func text(_ e: AXUIElement, _ name: String) -> String? {
    guard let v = attr(e, name) else { return nil }
    if let s = v as? String { return s.isEmpty ? nil : String(s.prefix(120)) }
    if let n = v as? NSNumber { return n.stringValue }
    return nil
}

func frame(_ e: AXUIElement) -> CGRect? {
    guard let p = attr(e, kAXPositionAttribute), let s = attr(e, kAXSizeAttribute) else { return nil }
    var point = CGPoint.zero, size = CGSize.zero
    AXValueGetValue(p as! AXValue, .cgPoint, &point)
    AXValueGetValue(s as! AXValue, .cgSize, &size)
    return CGRect(origin: point, size: size)
}

func kids(_ e: AXUIElement, _ name: String = kAXChildrenAttribute) -> [AXUIElement] {
    (attr(e, name) as? [AXUIElement]) ?? []
}

var budget = 6000

func node(_ e: AXUIElement, depth: Int) -> Node {
    budget -= 1
    let f = frame(e)
    let children = depth > 48 || budget <= 0 ? [] : kids(e).map { node($0, depth: depth + 1) }
    return Node(
        role: text(e, kAXRoleAttribute) ?? "?",
        subrole: text(e, kAXSubroleAttribute),
        title: text(e, kAXTitleAttribute),
        label: text(e, kAXDescriptionAttribute),
        help: text(e, kAXHelpAttribute),
        identifier: text(e, kAXIdentifierAttribute),
        value: text(e, kAXValueAttribute),
        enabled: attr(e, kAXEnabledAttribute) as? Bool,
        frame: f.map { r in [r.origin.x, r.origin.y, r.width, r.height].map { (Double($0) * 10).rounded() / 10 } },
        children: children)
}

func app(_ pidArg: String) -> AXUIElement {
    guard AXIsProcessTrusted() else {
        fail("✗ Accessibility is not granted to this terminal. Open: x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility")
    }
    guard let pid = pid_t(pidArg) else { fail("✗ bad pid \(pidArg)") }
    let a = AXUIElementCreateApplication(pid)
    AXUIElementSetMessagingTimeout(a, 3)
    return a
}

// Roots: every window plus the menu bar extras (status items and their popovers).
func roots(_ a: AXUIElement) -> [AXUIElement] {
    var r = kids(a, kAXWindowsAttribute)
    if let extras = attr(a, "AXExtrasMenuBar") { r.append(extras as! AXUIElement) }
    return r
}

func matches(_ e: AXUIElement, _ q: String) -> Bool {
    let parts = q.split(separator: ":", maxSplits: 1).map(String.init)
    if parts.count == 2, ["id", "title", "label", "role"].contains(parts[0]) {
        let key = [
            "id": kAXIdentifierAttribute, "title": kAXTitleAttribute,
            "label": kAXDescriptionAttribute, "role": kAXRoleAttribute,
        ][parts[0]]!
        return text(e, key) == parts[1]
    }
    let needle = q.lowercased()
    return [kAXTitleAttribute, kAXDescriptionAttribute, kAXIdentifierAttribute, kAXValueAttribute]
        .compactMap { text(e, $0)?.lowercased() }.contains(needle)
}

func search(_ a: AXUIElement, _ q: String) -> AXUIElement? {
    if q == "extra" {
        guard let bar = attr(a, "AXExtrasMenuBar") else { return nil }
        return kids(bar as! AXUIElement).first
    }
    var queue = roots(a), seen = 0
    while !queue.isEmpty, seen < 8000 {
        let e = queue.removeFirst()
        seen += 1
        if matches(e, q) { return e }
        queue += kids(e)
    }
    return nil
}

func cgWindows(_ pid: pid_t) -> [[String: Any]] {
    let all = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID)
        as? [[String: Any]] ?? []
    return all.filter { ($0[kCGWindowOwnerPID as String] as? pid_t) == pid }.map { w in
        let b = w[kCGWindowBounds as String] as? [String: Double] ?? [:]
        return [
            "id": w[kCGWindowNumber as String] ?? 0,
            "title": w[kCGWindowName as String] ?? "",
            "layer": w[kCGWindowLayer as String] ?? 0,
            "alpha": w[kCGWindowAlpha as String] ?? 1,
            "bounds": [b["X"] ?? 0, b["Y"] ?? 0, b["Width"] ?? 0, b["Height"] ?? 0],
        ]
    }
}

// The largest on-screen window at least 40pt square, optionally filtered by a title substring.
// Status items are smaller than that, so a menu bar app's popover or panel wins. Windows the
// window server keeps ordered in at alpha 0 after closing are skipped.
func largestWindow(_ pid: pid_t, title: String) -> [String: Any]? {
    cgWindows(pid).filter { w in
        let b = w["bounds"] as! [Double]
        return b[2] >= 40 && b[3] >= 40 && (w["alpha"] as? Double ?? 1) > 0.01
            && (title.isEmpty || (w["title"] as? String ?? "").contains(title))
    }.max { a, b in
        let x = a["bounds"] as! [Double], y = b["bounds"] as! [Double]
        return x[2] * x[3] < y[2] * y[3]
    }
}

// Keys posted to one process (CGEventPostToPid): the app need not be frontmost and the
// user's focus does not move. US-layout virtual key codes.
let keyCodes: [String: CGKeyCode] = [
    "a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9, "b": 11, "q": 12,
    "w": 13, "e": 14, "r": 15, "y": 16, "t": 17, "1": 18, "2": 19, "3": 20, "4": 21, "6": 22, "5": 23,
    "=": 24, "9": 25, "7": 26, "-": 27, "8": 28, "0": 29, "]": 30, "o": 31, "u": 32, "[": 33, "i": 34,
    "p": 35, "l": 37, "j": 38, "'": 39, "k": 40, ";": 41, "\\": 42, ",": 43, "/": 44, "n": 45, "m": 46,
    ".": 47, "`": 50, "esc": 53, "escape": 53, "return": 36, "enter": 76, "tab": 48, "space": 49,
    "delete": 51, "left": 123, "right": 124, "down": 125, "up": 126,
]

func postKey(_ pid: pid_t, _ combo: String) -> Bool {
    let parts = combo.lowercased().split(separator: "+").map(String.init)
    guard let key = parts.last, let code = keyCodes[key] else { return false }
    var flags: CGEventFlags = []
    for m in parts.dropLast() {
        switch m {
        case "cmd": flags.insert(.maskCommand)
        case "ctrl": flags.insert(.maskControl)
        case "opt", "alt": flags.insert(.maskAlternate)
        case "shift": flags.insert(.maskShift)
        default: return false
        }
    }
    let src = CGEventSource(stateID: .privateState)
    for down in [true, false] {
        guard let e = CGEvent(keyboardEventSource: src, virtualKey: code, keyDown: down) else { return false }
        e.flags = flags
        e.postToPid(pid)
        usleep(20_000)
    }
    return true
}

func postText(_ pid: pid_t, _ s: String) {
    let src = CGEventSource(stateID: .privateState)
    for ch in s.utf16 {
        for down in [true, false] {
            let e = CGEvent(keyboardEventSource: src, virtualKey: 0, keyDown: down)!
            var c = ch
            e.keyboardSetUnicodeString(stringLength: 1, unicodeString: &c)
            e.postToPid(pid)
        }
        usleep(8_000)
    }
}

func click(at p: CGPoint) {
    let src = CGEventSource(stateID: .hidSystemState)
    for type in [CGEventType.leftMouseDown, .leftMouseUp] {
        CGEvent(mouseEventSource: src, mouseType: type, mouseCursorPosition: p, mouseButton: .left)?
            .post(tap: .cghidEventTap)
        usleep(60_000)
    }
}

// MARK: gate (legacy: the shared gate lives in scripts/flow.py; kept for the live scene runner)

let interactive: Set<String> = [
    "AXButton", "AXCheckBox", "AXRadioButton", "AXPopUpButton", "AXMenuButton", "AXTextField",
    "AXSlider", "AXLink", "AXComboBox", "AXDisclosureTriangle", "AXIncrementor", "AXColorWell",
]
let windowButtons: Set<String> = ["AXCloseButton", "AXMinimizeButton", "AXZoomButton", "AXFullScreenButton"]

func rect(_ f: [Double]?) -> CGRect? {
    guard let f, f.count == 4, f[2] > 0, f[3] > 0 else { return nil }
    return CGRect(x: f[0], y: f[1], width: f[2], height: f[3])
}

func name(_ n: Node) -> String {
    let what = n.identifier.map { "id:\($0)" } ?? n.title ?? n.label ?? n.value ?? "(no label)"
    return "\(n.role) \"\(what)\""
}

func hasText(_ n: Node) -> Bool {
    if n.title != nil || n.label != nil || n.help != nil { return true }
    if n.role == "AXStaticText", n.value != nil { return true }
    return n.children.contains(where: hasText)
}

func gate(_ path: String, expect: [String], minTarget: Double, inset: Double) -> [String] {
    guard let data = FileManager.default.contents(atPath: path),
        let tree = try? JSONDecoder().decode([Node].self, from: data)
    else { fail("✗ cannot read tree \(path)") }
    var lines: [String] = []
    var all: [Node] = []

    func walk(_ n: Node, window: CGRect?, clipped: Bool) {
        all.append(n)
        let r = rect(n.frame)
        if let r, let w = window, !clipped, n.role != "AXWindow",
            !w.insetBy(dx: -1, dy: -1).contains(r)
        {
            lines.append("cut by the window: \(name(n)) at \(n.frame!) outside \(w)")
        }
        // Zero-size controls are not drawn; only what a person can see or hit is judged.
        if interactive.contains(n.role), !windowButtons.contains(n.subrole ?? ""), r != nil {
            if !hasText(n) && n.identifier == nil {
                lines.append("unlabeled control: \(name(n)) in \(window.map { "\(Int($0.width))x\(Int($0.height)) window" } ?? "menu bar")")
            }
            if let r, r.width < minTarget || r.height < minTarget {
                lines.append("tiny target: \(name(n)) is \(Int(r.width))x\(Int(r.height)), under \(Int(minTarget))pt")
            }
        }
        if n.role == "AXStaticText", let r, let w = window, !clipped, w.contains(r),
            min(r.minX - w.minX, w.maxX - r.maxX) < inset
        {
            lines.append("tight inset: \(name(n)) \(Int(min(r.minX - w.minX, w.maxX - r.maxX)))pt from the window edge")
        }
        let controls = n.children.filter {
            interactive.contains($0.role) && !windowButtons.contains($0.subrole ?? "") && rect($0.frame) != nil
        }
        for (i, a) in controls.enumerated() {
            for b in controls[(i + 1)...] {
                let x = rect(a.frame)!.intersection(rect(b.frame)!)
                if !x.isNull, x.width > 2, x.height > 2 { lines.append("overlap: \(name(a)) and \(name(b))") }
            }
        }
        let isWindow = n.role == "AXWindow" || n.role == "AXPopover"
        let nextWindow = isWindow ? r ?? window : window
        let nextClipped = (clipped && !isWindow) || ["AXScrollArea", "AXMenuBar", "AXMenu"].contains(n.role)
        for c in n.children { walk(c, window: nextWindow, clipped: nextClipped) }
    }
    for root in tree { walk(root, window: nil, clipped: false) }

    for q in expect {
        let found = all.contains { n in
            let parts = q.split(separator: ":", maxSplits: 1).map(String.init)
            if parts.count == 2 {
                switch parts[0] {
                case "id": return n.identifier == parts[1]
                case "title": return n.title == parts[1]
                case "label": return n.label == parts[1]
                case "role": return n.role == parts[1]
                default: break
                }
            }
            return [n.title, n.label, n.identifier, n.value].compactMap { $0?.lowercased() }.contains(q.lowercased())
        }
        if !found { lines.append("missing: \(q)") }
    }
    return Array(NSOrderedSet(array: lines)) as! [String]
}

// MARK: main

let args = Array(CommandLine.arguments.dropFirst())
guard let cmd = args.first else { fail("usage: flow-ax windows|window|bounds|dump|press|find|key|type|click|gate …") }

switch cmd {
case "windows":
    guard args.count == 2, let pid = pid_t(args[1]) else { fail("usage: flow-ax windows <pid>") }
    let data = try! JSONSerialization.data(withJSONObject: cgWindows(pid), options: [.prettyPrinted])
    print(String(data: data, encoding: .utf8)!)
case "window":
    guard args.count >= 2, let pid = pid_t(args[1]) else { fail("usage: flow-ax window <pid> [title]") }
    guard let w = largestWindow(pid, title: args.count > 2 ? args[2] : "") else { fail("✗ no on-screen window", code: 1) }
    print(w["id"]!)
case "bounds":
    guard args.count >= 2, let pid = pid_t(args[1]) else { fail("usage: flow-ax bounds <pid> [title]") }
    guard let w = largestWindow(pid, title: args.count > 2 ? args[2] : "") else { fail("✗ no on-screen window", code: 1) }
    print((w["bounds"] as! [Double]).map { String(Int($0)) }.joined(separator: ","))
case "dump":
    guard args.count == 2 else { fail("usage: flow-ax dump <pid>") }
    let enc = JSONEncoder()
    enc.outputFormatting = [.prettyPrinted, .sortedKeys]
    print(String(data: try! enc.encode(roots(app(args[1])).map { node($0, depth: 0) }), encoding: .utf8)!)
case "press", "find":
    guard args.count == 3 else { fail("usage: flow-ax \(cmd) <pid> <query>") }
    guard let e = search(app(args[1]), args[2]) else { fail("✗ no element matches \(args[2])", code: 1) }
    if cmd == "press" {
        let r = AXUIElementPerformAction(e, kAXPressAction as CFString)
        if r != .success { fail("✗ AXPress on \(args[2]) failed (\(r.rawValue))", code: 1) }
    }
case "key":
    guard args.count == 3, let pid = pid_t(args[1]) else { fail("usage: flow-ax key <pid> <combo>") }
    if !postKey(pid, args[2]) { fail("✗ unknown key combo \(args[2])") }
case "type":
    guard args.count == 3, let pid = pid_t(args[1]) else { fail("usage: flow-ax type <pid> <text>") }
    postText(pid, args[2])
case "click":
    guard args.count >= 3, let pid = pid_t(args[1]) else { fail("usage: flow-ax click <pid> <x,y> [window]") }
    let xy = args[2].split(separator: ",").compactMap { Double($0) }
    guard xy.count == 2 else { fail("✗ bad point \(args[2])") }
    guard let w = largestWindow(pid, title: args.count > 3 ? args[3] : "") else { fail("✗ no on-screen window", code: 1) }
    let b = w["bounds"] as! [Double]
    click(at: CGPoint(x: b[0] + xy[0], y: b[1] + xy[1]))
case "gate":
    guard args.count >= 2 else { fail("usage: flow-ax gate <tree.json> [--expect q]…") }
    var expect: [String] = [], minTarget = 16.0, inset = 8.0, i = 2
    while i < args.count {
        let v = i + 1 < args.count ? args[i + 1] : ""
        switch args[i] {
        case "--expect": expect.append(v)
        case "--min-target": minTarget = Double(v) ?? minTarget
        case "--inset": inset = Double(v) ?? inset
        default: fail("✗ unknown flag \(args[i])")
        }
        i += 2
    }
    let lines = gate(args[1], expect: expect, minTarget: minTarget, inset: inset)
    lines.forEach { print($0) }
    exit(lines.isEmpty ? 0 : 1)
default:
    fail("✗ unknown command \(cmd)")
}
