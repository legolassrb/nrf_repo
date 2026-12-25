// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "DewlyCore",
    platforms: [.iOS(.v17), .macOS(.v14)],
    products: [
        .library(name: "DewlyCore", targets: ["DewlyCore"])
    ],
    targets: [
        .target(name: "DewlyCore"),
        .testTarget(name: "DewlyCoreTests", dependencies: ["DewlyCore"])
    ]
)
