"""The three test lines of the scorecard (PLAN §5), kept here so the live path does not import the old engine's
scorecard / judge (stage 0, 2026-11-10). Same text and notes as archive/scorecard.LINES with its default (SC_FRESH=c1)."""
import lyrics as LY

ROW_TEXT = 'Row row row your boat gent-ly down the stream'
ROW_NOTES = [(48, 1.08), (48, 0.90), (48, 0.55), (50, 0.35), (52, 0.90), (52, 0.50), (50, 0.45), (52, 0.60), (53, 0.35), (55, 1.20)]
LINES = {
    'row': (ROW_TEXT, ROW_NOTES),
    'sells': ('She sells sweet wine to you', LY.default_notes('She sells sweet wine to you')),
    'moon': ('Give me the moon and the cold night', LY.default_notes('Give me the moon and the cold night')),
}
