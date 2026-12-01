import AppKit

#if DEBUG || FLOW_STAGE
FlowStage.runIfRequested()
#endif

// The fixture has no ordinary UI: it exists to be rendered by Flow.
print("swift-min: set FLOW_JOURNEY and FLOW_OUT to render a journey")
