import AppKit
import CoreGraphics
import Foundation

let size = 1024
let cs = CGColorSpaceCreateDeviceRGB()
guard let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { exit(1) }
func color(_ hex: UInt32, _ a: CGFloat = 1.0) -> CGColor {
    return CGColor(red: CGFloat((hex >> 16) & 0xFF) / 255.0, green: CGFloat((hex >> 8) & 0xFF) / 255.0, blue: CGFloat(hex & 0xFF) / 255.0, alpha: a)
}

let bg = CGGradient(colorsSpace: cs, colors: [color(0xF2F8FF), color(0xB9D9F7)] as CFArray, locations: [0, 1])!
ctx.drawLinearGradient(bg, start: CGPoint(x: 120, y: 1024), end: CGPoint(x: 904, y: 0), options: [])
let glow = CGGradient(colorsSpace: cs, colors: [color(0xFFFFFF, 0.85), color(0xFFFFFF, 0.0)] as CFArray, locations: [0, 1])!
ctx.drawRadialGradient(glow, startCenter: CGPoint(x: 380, y: 760), startRadius: 0, endCenter: CGPoint(x: 380, y: 760), endRadius: 620, options: [])

let pin = CGMutablePath()
pin.move(to: CGPoint(x: 512, y: 205))
pin.addCurve(to: CGPoint(x: 305, y: 590), control1: CGPoint(x: 410, y: 330), control2: CGPoint(x: 305, y: 450))
pin.addArc(center: CGPoint(x: 512, y: 590), radius: 207, startAngle: .pi, endAngle: 0, clockwise: true)
pin.addCurve(to: CGPoint(x: 512, y: 205), control1: CGPoint(x: 719, y: 450), control2: CGPoint(x: 614, y: 330))
pin.closeSubpath()
let holeRect = CGRect(x: 512 - 68, y: 590 - 68, width: 136, height: 136)
let hole = CGPath(ellipseIn: holeRect, transform: nil)
let shape = CGMutablePath()
shape.addPath(pin)
shape.addPath(hole)

ctx.saveGState()
ctx.setShadow(offset: CGSize(width: 0, height: -12), blur: 30, color: color(0x4F95D6, 0.28))
ctx.addPath(shape)
ctx.setFillColor(color(0x9FD5FB, 0.9))
ctx.fillPath(using: .evenOdd)
ctx.restoreGState()

ctx.saveGState()
ctx.addPath(shape)
ctx.clip(using: .evenOdd)
let pg = CGGradient(colorsSpace: cs, colors: [color(0xEFFAFF, 0.98), color(0x8ACBF5, 0.95), color(0x62B2EC, 0.95)] as CFArray, locations: [0, 0.55, 1])!
ctx.drawLinearGradient(pg, start: CGPoint(x: 512, y: 790), end: CGPoint(x: 512, y: 205), options: [])
ctx.restoreGState()

ctx.addPath(shape)
ctx.setStrokeColor(color(0xFFFFFF, 0.9))
ctx.setLineWidth(10)
ctx.strokePath()
ctx.addPath(hole)
ctx.setStrokeColor(color(0xFFFFFF, 0.85))
ctx.setLineWidth(8)
ctx.strokePath()

ctx.saveGState()
ctx.addPath(pin)
ctx.setStrokeColor(color(0x6BB4EA, 0.55))
ctx.setLineWidth(4)
ctx.strokePath()
ctx.restoreGState()

let img = ctx.makeImage()!
let rep = NSBitmapImageRep(cgImage: img)
let data = rep.representation(using: .png, properties: [:])!
try! data.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
print("icon written")
