import SwiftUI

// Made by Appling. Lets UI tests look at the app in light mode, dark mode and with the
// largest text size, without changing any settings on the Simulator:
//   -appling-appearance light|dark     -appling-text largest
// Launch arguments like these land in UserDefaults. In normal use none are set, so this
// changes nothing.
extension View {
    func applingDesignOverrides() -> some View {
        modifier(ApplingDesignOverrides())
    }
}

struct ApplingDesignOverrides: ViewModifier {
    private let defaults = UserDefaults.standard

    private var scheme: ColorScheme? {
        let value = defaults.string(forKey: "appling-appearance")
        if value == "dark" { return .dark }
        if value == "light" { return .light }
        return nil
    }

    private var largestText: Bool {
        defaults.string(forKey: "appling-text") == "largest"
    }

    func body(content: Content) -> some View {
        content
            .preferredColorScheme(scheme)
            .transformEnvironment(\.dynamicTypeSize) { size in
                if largestText { size = .accessibility5 }
            }
    }
}
