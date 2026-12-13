import XCTest

// Made by Appling. Design checks that a test can prove, for any screen the test has reached.
extension XCTestCase {
    /// Runs Apple's accessibility audit on the screen that's showing. It fails the test for
    /// missing labels, controls too small to tap, low contrast, text that is cut off or
    /// doesn't grow with the text size setting, and wrong traits. The failure names each
    /// problem and the element it's on, and saves a screenshot called "audit-failure".
    /// Pass `ignoring:` only with a reason written next to it, for example a system screen
    /// the app doesn't control.
    @MainActor
    func applingAudit(_ app: XCUIApplication, ignoring: XCUIAccessibilityAuditType = [],
                      file: StaticString = #filePath, line: UInt = #line) throws {
        var types = XCUIAccessibilityAuditType.all
        types.subtract(ignoring)
        var problems: [String] = []
        try app.performAccessibilityAudit(for: types) { issue in
            var element = "the screen"
            if let el = issue.element {
                var parts: [String] = []
                if !el.identifier.isEmpty { parts.append("id \"\(el.identifier)\"") }
                if !el.label.isEmpty { parts.append("label \"\(el.label)\"") }
                if parts.isEmpty { parts.append("at \(el.frame.integral)") }
                element = parts.joined(separator: ", ")
            }
            problems.append("\(issue.compactDescription) on \(element): \(issue.detailedDescription)")
            return true  // collected here, reported together below
        }
        guard !problems.isEmpty else { return }
        let shot = XCTAttachment(screenshot: app.screenshot())
        shot.name = "audit-failure"
        shot.lifetime = .keepAlways
        add(shot)
        // One line, so appling-try's error summary keeps every problem.
        let list = problems.enumerated().map { "(\($0.offset + 1)) \($0.element)" }.joined(separator: " ")
        XCTFail("Accessibility audit found \(problems.count) problem(s): \(list)", file: file, line: line)
    }

    /// Saves the same screen in light mode, dark mode and with the largest text size, for a
    /// person to judge. Each version launches the app again with Appling's design launch
    /// arguments; `goTo` takes the app from launch to the screen, the same way the test did.
    @MainActor
    func applingDesignShots(_ screen: String, arguments: [String] = ["-appling-uitest"],
                            goTo: (XCUIApplication) -> Void = { _ in }) {
        let looks: [(String, [String])] = [
            ("light", ["-appling-appearance", "light"]),
            ("dark", ["-appling-appearance", "dark"]),
            ("largest-text", ["-appling-text", "largest"]),
        ]
        for (look, extra) in looks {
            let app = XCUIApplication()
            app.launchArguments += arguments + extra
            app.launchEnvironment.merge(ProcessInfo.processInfo.environment.filter { $0.key.hasPrefix("APPLING_") }) { _, new in new }
            app.launch()
            goTo(app)
            let shot = XCTAttachment(screenshot: app.screenshot())
            shot.name = "design-\(screen)-\(look)"
            shot.lifetime = .keepAlways
            add(shot)
            app.terminate()
        }
    }
}
