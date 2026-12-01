#if DEBUG || FLOW_STAGE
import SwiftUI

enum FlowSurfaces {
    static func register() {
        FlowStage.surface("prefs") { _ in AnyView(Prefs()) }
    }
}
#endif
