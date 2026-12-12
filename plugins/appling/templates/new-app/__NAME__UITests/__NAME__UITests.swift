import XCTest

final class __NAME__UITests: XCTestCase {
    override func setUpWithError() throws {
        continueAfterFailure = false
    }

    /// The app starts and shows its first screen. Appling's setup check runs this test.
    @MainActor
    func testAppLaunches() throws {
        let app = XCUIApplication()
        // Lets app code tell it's under a UI test, e.g. to load sample data instead of the camera.
        app.launchArguments += ["-appling-uitest"]
        // Hands Appling's local backend addresses to the app (appling-try --with-backend).
        app.launchEnvironment.merge(ProcessInfo.processInfo.environment.filter { $0.key.hasPrefix("APPLING_") }) { _, new in new }
        app.launch()
        XCTAssertTrue(app.staticTexts["appTitle"].waitForExistence(timeout: 10))

        let shot = XCTAttachment(screenshot: app.screenshot())
        shot.name = "launch"
        shot.lifetime = .keepAlways
        add(shot)
    }

    /// The first screen passes Apple's accessibility audit, and looks right in light mode,
    /// dark mode and with the largest text size (see ApplingDesign.swift).
    @MainActor
    func testFirstScreenDesign() throws {
        let app = XCUIApplication()
        app.launchArguments += ["-appling-uitest"]
        app.launch()
        XCTAssertTrue(app.staticTexts["appTitle"].waitForExistence(timeout: 10))
        try applingAudit(app)
        applingDesignShots("first-screen") { app in
            _ = app.staticTexts["appTitle"].waitForExistence(timeout: 10)
        }
    }
}
