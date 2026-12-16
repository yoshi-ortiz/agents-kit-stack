import { Code, Popover, Stage, States, Text, Window, type Act } from '../../kit'
import './runbooks.css'

// The runbooks flow editor: open a gate, fix it in the code editor, save,
// and watch the block stop being faded once the runbook says the same thing.

type S = {
  open: boolean
  typed: string
  /** idle: nothing edited. pending: logged, the runbook lacks it. match: written into the runbook. */
  phase: 'idle' | 'pending' | 'match'
}

const initial: S = { open: false, typed: '', phase: 'idle' }
const FIX = 'ask("name the source")'
const POSTER: S = { open: true, typed: FIX, phase: 'idle' }

const STATUS = {
  idle: 'Drag a block, edit a section or add a method',
  pending: 'Saved to .harness/runbooks.flow.csv, 1 row',
  match: 'Every edit is in the runbooks',
}

async function script(a: Act<S>) {
  await a.wait(700)
  await a.move('sec-recipe')
  await a.wait(300)
  await a.click()
  await a.set({ open: true })
  await a.wait(600)
  await a.type('typed', FIX)
  await a.wait(500)
  const save = a.rect('save')
  await a.move({ x: save.x + save.width - 6, y: save.y + save.height - 5 }) // the button's corner, off its label
  await a.wait(300)
  await a.click()
  await a.set({ open: false, phase: 'pending' })
  await a.move('rest')
  await a.wait(1100)
  await a.set({ phase: 'match' })
  await a.wait(2200)
  await a.set({ ...initial })
  await a.wait(400)
}

// What the real editor shows on each section row: its content in a few words, or `empty`.
const SECTIONS: [string, string][] = [['nouls', 'Trigger: every turn'], ['text', '9 lines'], ['recipe', ''], ['prompt', 'empty'], ['flow', 'empty']]

export function RunbooksEditor() {
  return (
    <Stage width={720} height={340} compact={{ below: 600, width: 358, height: 330 }} initial={initial} poster={POSTER} script={script} cursor={{ at: { x: 330, y: 250 } }} className="rbe">
      {(s) => (
        <>
          <Window url="localhost:8766" className="rbe-win">
            <div className="rbe-page">
              <div className="rbe-head">
                <Text className="rbe-h">Flow</Text>
                <span className="rbe-tool" data-on={s.phase !== 'idle'}>Undo</span>
                <span className="rbe-tool">Redo</span>
                <States className="rbe-status" data-phase={s.phase} align="end" value={s.phase} states={{ idle: <span>{STATUS.idle}</span>, pending: <span>{STATUS.pending}</span>, match: <span>{STATUS.match}</span> }} />
              </div>
              <div className="rbe-canvas">
                <div className="rbe-runbook">
                  <span className="rbe-title">Babysitter</span>
                  <div className="rbe-method" data-faded={s.phase === 'pending'}>
                    <span className="rbe-title">Lap gate</span>
                    <div className="rbe-secs">
                      {SECTIONS.map(([k, sum]) => (
                        <div key={k} className="rbe-sec" data-target={`sec-${k}`} data-cursor="pointer" data-hot={k === 'recipe'}>
                          <span>{k}</span>
                          {k === 'recipe' ? <States className="rbe-sum" align="end" value={s.phase === 'idle' ? 'two' : 'three'} states={{ two: <span>2 lines</span>, three: <span>3 lines</span> }} /> : <span className="rbe-sum">{sum}</span>}
                        </div>
                      ))}
                      <div className="rbe-handoff">hands off to Waste</div>
                    </div>
                  </div>
                  <div className="rbe-method rbe-method--rest">
                    <span className="rbe-title">Waste</span>
                  </div>
                </div>
                <div className="rbe-runbook rbe-runbook--side">
                  <span className="rbe-title">Ora</span>
                  <div className="rbe-method rbe-method--rest">
                    <span className="rbe-title">Steps</span>
                  </div>
                </div>
              </div>
            </div>
          </Window>

          <Popover show={s.open} origin="top left" className="rbe-dlg">
            <div className="rbe-dlg-head">recipe: Lap gate</div>
            <Code
              className="rbe-code" highlight={false}
              lines={['if not evidence:', '    stop("ask for evidence")', `    ${s.typed || ' '}`]}
            />
            <div className="rbe-dlg-actions">
              <span className="rbe-btn">Cancel</span>
              <span className="rbe-btn rbe-btn--primary" data-target="save" data-cursor="pointer">Save</span>
            </div>
          </Popover>
          <span data-target="rest" className="rbe-rest" />
        </>
      )}
    </Stage>
  )
}
