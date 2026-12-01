kind: fix

The standard overlap test previously started /Applications/Google Chrome.app
and failed before returning its DOM. Existing macOS crash reports identify
Python/ChatGPT and RegisterApplication SIGABRT. The test now selects only a
dedicated headless shell, creates a temporary profile for each invocation and
asserts startup/DOM output explicitly. The same layout assertions pass using
the installed headless shell outside the restricted sandbox. No GUI browser,
user profile, settings or windows were changed. red.txt records the old failure;
green.txt records the passing targeted test.
