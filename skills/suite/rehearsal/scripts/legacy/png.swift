// flow-png: stack-agnostic image checks for the flow loop.
//
//   flow-png blank <img>                         exit 1 and print `blank shot:` when one color fills it
//   flow-png diff <a> <b> [--out d.png] [--max 0.5] [--tolerance 8]
//                                                    percent of differing pixels; exit 1 past --max
//   flow-png sheet <out.png> <img>... [--cols 2] [--cell 900]
//                                                    labeled contact sheet, one image to read
import AppKit
import ImageIO
import UniformTypeIdentifiers

func fail(_ m: String, code: Int32 = 2) -> Never {
    FileHandle.standardError.write((m + "\n").data(using: .utf8)!)
    exit(code)
}

func load(_ path: String) -> CGImage {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil),
        let img = CGImageSourceCreateImageAtIndex(src, 0, nil)
    else { fail("✗ cannot read \(path)") }
    return img
}

func save(_ img: CGImage, _ path: String) {
    guard let dst = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.png.identifier as CFString, 1, nil)
    else { fail("✗ cannot write \(path)") }
    CGImageDestinationAddImage(dst, img, nil)
    CGImageDestinationFinalize(dst)
}

struct Pixels {
    let w: Int, h: Int
    var bytes: [UInt8]
    init(_ img: CGImage) {
        w = img.width
        h = img.height
        bytes = [UInt8](repeating: 0, count: w * h * 4)
        let ctx = CGContext(data: &bytes, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
            space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    }
    func near(_ i: Int, _ j: Int, _ other: Pixels, _ tol: Int) -> Bool {
        (0..<4).allSatisfy { abs(Int(bytes[i + $0]) - Int(other.bytes[j + $0])) <= tol }
    }
}

var args = Array(CommandLine.arguments.dropFirst())
func flag(_ name: String, _ fallback: String) -> String {
    guard let i = args.firstIndex(of: name), i + 1 < args.count else { return fallback }
    let v = args[i + 1]
    args.removeSubrange(i...(i + 1))
    return v
}

switch args.first {
case "blank":
    guard args.count == 2 else { fail("usage: flow-png blank <img>") }
    let p = Pixels(load(args[1]))
    var same = 0
    for i in stride(from: 0, to: p.bytes.count, by: 4) where p.near(i, 0, p, 6) { same += 1 }
    let share = Double(same) / Double(p.w * p.h)
    if share > 0.995 {
        print("blank shot: \(args[1]) is \(Int(share * 1000) / 10)% one color")
        exit(1)
    }
case "diff":
    let out = flag("--out", ""), maxPct = Double(flag("--max", "0.5"))!, tol = Int(flag("--tolerance", "8"))!
    guard args.count == 3 else { fail("usage: flow-png diff <a> <b> [--out d.png] [--max pct]") }
    let a = Pixels(load(args[1])), b = Pixels(load(args[2]))
    guard a.w == b.w, a.h == b.h else {
        print("diff: \(args[2]) is \(b.w)x\(b.h), golden is \(a.w)x\(a.h)")
        exit(1)
    }
    var mask = a.bytes, changed = 0
    for i in stride(from: 0, to: a.bytes.count, by: 4) {
        if a.near(i, i, b, tol) {
            for k in 0..<3 { mask[i + k] = UInt8(Int(a.bytes[i + k]) / 4 + 191) }
        } else {
            changed += 1
            mask[i] = 255; mask[i + 1] = 0; mask[i + 2] = 64; mask[i + 3] = 255
        }
    }
    let pct = Double(changed) / Double(a.w * a.h) * 100
    if !out.isEmpty {
        let ctx = CGContext(data: &mask, width: a.w, height: a.h, bitsPerComponent: 8, bytesPerRow: a.w * 4,
            space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
        save(ctx.makeImage()!, out)
    }
    let shown = (pct * 100).rounded() / 100
    if pct > maxPct {
        print("diff: \(args[2]) differs from golden by \(shown)% (\(changed) px)\(out.isEmpty ? "" : ", mask \(out)")")
        exit(1)
    }
    print("same: \(args[2]) within \(shown)%")
case "sheet":
    let cols = Int(flag("--cols", "2"))!, cell = CGFloat(Double(flag("--cell", "900"))!)
    guard args.count >= 3 else { fail("usage: flow-png sheet <out.png> <img>... [--cols n]") }
    let out = args[1], paths = Array(args[2...])
    let imgs = paths.map(load)
    let label: CGFloat = 34, pad: CGFloat = 16
    let scaled = imgs.map { img -> CGSize in
        let s = min(1, cell / CGFloat(img.width))
        return CGSize(width: CGFloat(img.width) * s, height: CGFloat(img.height) * s)
    }
    let rows = (imgs.count + cols - 1) / cols
    var rowHeights = [CGFloat](repeating: 0, count: rows)
    for (i, s) in scaled.enumerated() { rowHeights[i / cols] = max(rowHeights[i / cols], s.height + label) }
    let width = CGFloat(min(cols, imgs.count)) * (cell + pad) + pad
    let height = rowHeights.reduce(pad) { $0 + $1 + pad }
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(width), pixelsHigh: Int(height),
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
        bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    NSColor(white: 0.5, alpha: 1).setFill()
    NSRect(x: 0, y: 0, width: width, height: height).fill()
    var y = height - pad
    for r in 0..<rows {
        for c in 0..<cols {
            let i = r * cols + c
            guard i < imgs.count else { break }
            let x = pad + CGFloat(c) * (cell + pad)
            let name = URL(fileURLWithPath: paths[i]).lastPathComponent
            (name + "  \(imgs[i].width)x\(imgs[i].height)" as NSString).draw(
                at: NSPoint(x: x, y: y - 24),
                withAttributes: [.font: NSFont.monospacedSystemFont(ofSize: 15, weight: .medium), .foregroundColor: NSColor.white])
            let s = scaled[i]
            NSGraphicsContext.current!.cgContext.draw(imgs[i], in: CGRect(x: x, y: y - label - s.height, width: s.width, height: s.height))
        }
        y -= rowHeights[r] + pad
    }
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
    print("sheet: \(out)")
default:
    fail("usage: flow-png blank|diff|sheet …")
}
