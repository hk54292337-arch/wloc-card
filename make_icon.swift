import AppKit
import CoreGraphics
import Foundation

let size = 1024
let cs = CGColorSpaceCreateDeviceRGB()
guard let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { exit(1) }

func color(_ hex: UInt32, _ a: CGFloat = 1.0) -> CGColor {
    return CGColor(red: CGFloat((hex >> 16) & 0xFF) / 255.0, green: CGFloat((hex >> 8) & 0xFF) / 255.0, blue: CGFloat(hex & 0xFF) / 255.0, alpha: a)
}

let bg = CGGradient(colorsSpace: cs, colors: [color(0xE9EEF8), color(0xD3DCEB)] as CFArray, locations: [0, 1])!
ctx.drawLinearGradient(bg, start: CGPoint(x: 0, y: 1024), end: CGPoint(x: 1024, y: 0), options: [])

let cardRect = CGRect(x: 120, y: 120, width: 784, height: 784)
let cardPath = CGPath(roundedRect: cardRect, cornerWidth: 190, cornerHeight: 190, transform: nil)
ctx.saveGState()
ctx.setShadow(offset: CGSize(width: 0, height: -10), blur: 35, color: color(0x8FA4C8, 0.25))
ctx.addPath(cardPath)
ctx.setFillColor(color(0xFFFFFF, 0.94))
ctx.fillPath()
ctx.restoreGState()

ctx.saveGState()
ctx.addPath(cardPath)
ctx.clip()
let cg = CGGradient(colorsSpace: cs, colors: [color(0xFFFFFF, 0.98), color(0xF3F8FF, 0.92)] as CFArray, locations: [0, 1])!
ctx.drawLinearGradient(cg, start: CGPoint(x: 512, y: 904), end: CGPoint(x: 512, y: 120), options: [])
ctx.restoreGState()
ctx.addPath(cardPath)
ctx.setStrokeColor(color(0xFFFFFF, 0.95))
ctx.setLineWidth(10)
ctx.strokePath()

let pin = CGMutablePath()
pin.move(to: CGPoint(x: 512, y: 240))
pin.addCurve(to: CGPoint(x: 327, y: 600), control1: CGPoint(x: 420, y: 360), control2: CGPoint(x: 327, y: 470))
pin.addArc(center: CGPoint(x: 512, y: 600), radius: 185, startAngle: .pi, endAngle: 0, clockwise: true)
pin.addCurve(to: CGPoint(x: 512, y: 240), control1: CGPoint(x: 697, y: 470), control2: CGPoint(x: 604, y: 360))
pin.closeSubpath()

let holeRect = CGRect(x: 512 - 62, y: 600 - 62, width: 124, height: 124)
let hole = CGPath(ellipseIn: holeRect, transform: nil)
let shape = CGMutablePath()
shape.addPath(pin)
shape.addPath(hole)

ctx.saveGState()
ctx.addPath(shape)
ctx.clip(using: .evenOdd)
let pg = CGGradient(colorsSpace: cs, colors: [color(0xD6F0FF, 0.96), color(0x7FC4F5, 0.92)] as CFArray, locations: [0, 1])!
ctx.drawLinearGradient(pg, start: CGPoint(x: 512, y: 790), end: CGPoint(x: 512, y: 240), options: [])
ctx.restoreGState()

ctx.addPath(shape)
ctx.setStrokeColor(color(0x8FC9F2, 0.8))
ctx.setLineWidth(8)
ctx.strokePath()

ctx.saveGState()
ctx.addPath(pin)
ctx.setStrokeColor(color(0xFFFFFF, 0.7))
ctx.setLineWidth(3)
ctx.strokePath()
ctx.restoreGState()

ctx.addPath(hole)
ctx.setStrokeColor(color(0x7FC4F5, 0.7))
ctx.setLineWidth(6)
ctx.strokePath()

let img = ctx.makeImage()!
let rep = NSBitmapImageRep(cgImage: img)
let data = rep.representation(using: .png, properties: [:])!
try! data.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
print("icon written")
