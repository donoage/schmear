// swift-tools-version: 6.4
import PackageDescription

let package = Package(
    name: "Schmear",
    platforms: [.macOS(.v27)],
    targets: [
        .target(name: "SchmearKit"),
        .executableTarget(name: "SchmearBar", dependencies: ["SchmearKit"]),
        .testTarget(
            name: "SchmearKitTests",
            dependencies: ["SchmearKit"],
            resources: [.copy("Fixtures")]
        ),
    ]
)
