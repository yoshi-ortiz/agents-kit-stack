#if DEBUG || FLOW_STAGE
import SwiftUI

enum FlowSurfaces {
    static func register() {
        FlowStage.surface("settings") { state in
            AnyView(SyncSettings(cellular: state["cellular"] == "true", lastSync: nil, now: { FlowStage.now }))
        }
        FlowStage.help = { HelpCatalog.all }
    }
}
#endif
