// Vision-OCR a directory of page PNGs into per-page .txt files.
// Usage: swift scripts/ocr_vision.swift <pngDir> <outDir> [langs]
// Built for the Egypt lane: 2025/26 MOE books are raster scans (no text layer);
// macOS Vision reads the Arabic reliably where tesseract isn't installed.
import Foundation
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else {
    FileHandle.standardError.write("usage: ocr_vision.swift <pngDir> <outDir> [langs,comma-sep]\n".data(using: .utf8)!)
    exit(2)
}
let pngDir = args[1], outDir = args[2]
let langs = args.count > 3 ? args[3].split(separator: ",").map(String.init) : ["ar-SA"]
let fm = FileManager.default
try? fm.createDirectory(atPath: outDir, withIntermediateDirectories: true)

let pages = try fm.contentsOfDirectory(atPath: pngDir)
    .filter { $0.hasSuffix(".png") }
    .sorted()
var done = 0
for name in pages {
    let base = String(name.dropLast(4))
    let outPath = (outDir as NSString).appendingPathComponent(base + ".txt")
    if fm.fileExists(atPath: outPath) { done += 1; continue }   // resumable
    let url = URL(fileURLWithPath: (pngDir as NSString).appendingPathComponent(name))
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = langs
    req.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(url: url, options: [:])
    do {
        try handler.perform([req])
        let obs = req.results ?? []
        // Vision's origin is bottom-left: sort lines top of page -> bottom
        let lines = obs
            .sorted { $0.boundingBox.midY > $1.boundingBox.midY }
            .compactMap { $0.topCandidates(1).first?.string }
        try lines.joined(separator: "\n").write(toFile: outPath, atomically: true, encoding: .utf8)
    } catch {
        FileHandle.standardError.write("FAIL \(name): \(error)\n".data(using: .utf8)!)
        try? "".write(toFile: outPath, atomically: true, encoding: .utf8)
    }
    done += 1
    if done % 25 == 0 { print("\(done)/\(pages.count)") }
}
print("done \(done)/\(pages.count)")
