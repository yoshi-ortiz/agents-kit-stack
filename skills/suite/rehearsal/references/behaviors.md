# Interaction behaviors

Observable behaviors every interactive surface is checked for, on every stack. The list follows the behavior catalog of Vercel's UI SDK (`createPopup`, `createFocusRecovery`, `createTypeahead`, roving focus, selection), restated as what a person sees. Assert them in journeys (`press`, `expect`) or check them live.

| Behavior | A person sees | Journey check |
|---|---|---|
| Dismissal | A popover, menu or sheet closes on Escape and on a click outside, and nothing behind it reacts to that click | `press part:<trigger>`, live `key esc`, `expect` the trigger again |
| Focus recovery | After a dismissal or a deleted item, focus lands on something sensible (the trigger, the next item), never nowhere | live: the focused element after the step |
| Typeahead | Typing in a list or menu moves to the first match | live `type`, then `expect` the selection |
| Roving focus | Arrow keys move within a group; Tab leaves the group | live `key down`, `key tab` |
| Selection | One clear selected state per list, kept after a re-render | `shot` after `set`, compare |
| Disabled state | A disabled control looks disabled and ignores presses | `press`, then `expect` nothing changed |
| Loading to content | A placeholder holds the content's own geometry; content replaces it without a jump | `shot` before and after `set loaded=true`, then `diff` |

On the web stack, UI SDK part names are Flow part names. On native stacks these are expectations of the platform's own controls; a custom control must meet them too.
