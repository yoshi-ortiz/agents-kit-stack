#if DEBUG || FLOW_STAGE
/// The fixture's help article. Criterion ids are internal and never shown to users.
enum HelpCatalog {
    static let all = [
        FlowHelpArticle(
            story: "S-901",
            title: "Sync settings",
            steps: [
                FlowHelpStep("Open Settings to find Sync over cellular. It starts off.", criterion: "S-901.1"),
                FlowHelpStep("Click Pause sync to stop syncing until you resume it.", criterion: "S-901.3"),
            ],
            gifPath: "Resources/Help/S-901-sync.gif"),
    ]
}
#endif
