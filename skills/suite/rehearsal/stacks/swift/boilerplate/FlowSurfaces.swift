// FlowSurfaces: the one place the app tells Flow what it can stage. Fill in the TODOs.
#if DEBUG || FLOW_STAGE
import SwiftUI

enum FlowSurfaces {
    static func register() {
        // A surface a journey can `stage` by name. `state` holds every `set key=value` so far;
        // build the view from fixtures and that state, never from live data, the network or Date().
        // TODO: one line per surface the journeys use.
        // FlowStage.surface("settings") { state in
        //     AnyView(SettingsView(model: .fixture(syncing: state["syncing"] == "true")))
        // }

        // App-level state hooks, for state a surface does not take as input.
        // FlowStage.onSet("plan") { value in Store.shared.plan = Plan(rawValue: value) ?? .free }

        // The help articles, so `flow.py check` can hold them against the spec and the frames.
        // FlowStage.help = { HelpArticleCatalog.all.map { $0.flowArticle } }
    }
}
#endif
