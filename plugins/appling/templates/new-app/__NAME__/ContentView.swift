import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack(spacing: 12) {
            Image(systemName: "sparkles")
                .font(.largeTitle)
                .imageScale(.large)
                .accessibilityHidden(true)
                .foregroundStyle(.tint)
            Text("__NAME__")
                .font(.largeTitle.bold())
                .accessibilityIdentifier("appTitle")
            // Primary, not .secondary: Apple's contrast audit flags light grey text on white.
            Text("Describe the first feature with /appling:feature")
                .font(.body)
                .multilineTextAlignment(.center)
        }
        .padding()
    }
}

#Preview {
    ContentView()
}
