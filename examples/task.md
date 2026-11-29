# Add Websites Review tabs and category editing

## Description

Administrators need to separate websites still awaiting automation from parked websites that require a human decision. The current All view can omit uncited websites and does not provide a consistent manual-review flow.

Add All, Pending, and Review tabs with counts, shared filters, and inline category assignment. Use the existing bulk dialog for assigning or clearing categories. Keep All's existing population and enforce administrator authorization and attributable history.

This is the parent Feature. Focused implementation tasks can follow the [Implementation Plan (IP)](implementation_plan.md); a [User Story (US)](user_story.md) captures the single-website review journey.

## Expected outcome

An administrator can find every active website requiring review, understand its reason, save a category, and see the updated queue state. Ongoing automated work remains separate in Pending. Bulk changes report confirmed and unresolved progress accurately.

## Acceptance criteria

- WEB-01–WEB-04: Classification, active populations, filters, counts, selection, and pagination follow the [Spec Driven Development document (SDD)](spec_driven_development.md). Measured by tests T01–T20, which cover each of these rules and pass.
- WEB-05–WEB-08: Only administrators can change categories; inline assignment, attribution, and clearing have the specified outcomes. Measured by tests T01–T20, which cover each of these rules and pass.
- WEB-09–WEB-10: Each request carries at most 500 IDs. After the first request that fails or returns no response, no further batches are sent, and the administrator sees separate counts of confirmed, unresolved and unattempted rows. Before any retry is offered, the page reads the saved state of the unresolved rows; the administrator decides whether to retry. Confirmed rows and counts refresh. Measured by tests T01–T20, which cover each of these rules and pass.
- WEB-11–WEB-12: Controls, compatible callers, and measured database limits pass the defined checks. Measured by tests T01–T20, which cover each of these rules and pass.
- T01–T20 pass on the final candidate, with results recorded in the completion report. Measured by the completion report, which lists each of T01–T20 with its result.

## Relevant files

- `src/pages/admin/websites/AdminWebsitesPage.tsx`
- `src/components/admin/dialogs/BulkChangeWebsiteCategoryDialog.tsx`
- Proposed `src/components/admin/websites/WebsiteCategoryCell.tsx`
- Proposed database changes M1–M5 in the implementation plan

## Additional context

Provider rules, backfills, restarting parked work, and a new Reason filter are outside scope. The parked-state helper is a prerequisite. Consult the [High Level Document (HLD)](high_level_document.md) before implementation.
